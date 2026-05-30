"""
Claims Orchestrator Agent — ADK agent.py entry point.

This module is loaded by `adk web` and must define `root_agent`.
Uses RemoteA2aAgent to delegate to sub-agents via the A2A protocol.
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load environment variables
from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"))

# Import ADK agents
from google.adk.agents import Agent
from google.adk.agents.remote_a2a_agent import RemoteA2aAgent
from google.adk.tools.agent_tool import AgentTool
from google.adk.tools.tool_context import ToolContext
import json

from user_profiles.profile_store import UserProfileStore

# Import and register prompt templates
from prompt_manager.manager import prompt_manager
from prompt_manager.templates.orchestrator import register_all as reg_orch
from prompt_manager.templates.data_collector import register_all as reg_dc
from prompt_manager.templates.severity_triage import register_all as reg_st
from prompt_manager.templates.report_generator import register_all as reg_rg

reg_orch(prompt_manager)
reg_dc(prompt_manager)
reg_st(prompt_manager)
reg_rg(prompt_manager)

# ──────────────────────────────────────────────────────────────
# Arize Phoenix Tracing Integration
# ──────────────────────────────────────────────────────────────
import os
from opentelemetry import trace
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from arize.otel import register

# Safely check if ADK already initialized a TracerProvider (prevents the 'Overriding is not allowed' conflict)
# Set model_id in resource attributes to satisfy Arize backend requirements
current_attributes = os.environ.get("OTEL_RESOURCE_ATTRIBUTES", "")
new_attribute = "model_id=claims-orchestrator-root"
os.environ["OTEL_RESOURCE_ATTRIBUTES"] = f"{current_attributes},{new_attribute}" if current_attributes else new_attribute

provider = trace.get_tracer_provider()
if hasattr(provider, "add_span_processor"):
    # Attach our Arize OTLP exporter to the existing active TracerProvider
    headers = {
        "space_id": os.getenv("ARIZE_SPACE_ID", "").strip(),
        "api_key": os.getenv("ARIZE_API_KEY", "").strip(),
        "arize-project-name": "claims-orchestrator-root",
    }
    exporter = OTLPSpanExporter(
        endpoint="https://otlp.arize.com",
        headers=headers,
    )
    provider.add_span_processor(BatchSpanProcessor(exporter))
else:
    # Standalone run (e.g. debug_orchestration.py) - register normally
    register(
        space_id=os.getenv("ARIZE_SPACE_ID"),
        api_key=os.getenv("ARIZE_API_KEY"),
        project_name="claims-orchestrator-root"
    )

from agents.claims_orchestrator import (
    update_adjuster_profile,
)

# Get the orchestrator system prompt
ORCHESTRATOR_INSTRUCTION = prompt_manager.get_prompt("orchestrator", "system_prompt", {})

# ──────────────────────────────────────────────────────────────
# Remote A2A Sub-Agents — connected via the A2A protocol
# Each sub-agent runs on its own port as a standalone server.
# The RemoteA2aAgent class handles all JSON-RPC communication
# automatically (no manual httpx, no manual payload building).
# ──────────────────────────────────────────────────────────────

# Data Collector Agent — Port 8001
# Gathers vehicle details, police reports, weather, and driver history.
data_collector_remote = RemoteA2aAgent(
    name="ask_data_collector",
    agent_card="http://localhost:8001/.well-known/agent.json",
    description="Collects incident data from external sources: vehicle lookup, police reports, weather conditions, and driver history. Delegate to this agent when you need to gather external data about an incident.",
    timeout=300.0,
)

# Severity Triage Agent — Port 8002
# Scores claims across 4 categories and estimates reserves.
severity_triage_remote = RemoteA2aAgent(
    name="ask_severity_triage",
    agent_card="http://localhost:8002/.well-known/agent.json",
    description="Evaluates incident severity across 4 categories (vehicle damage, injury, liability, coverage), estimates financial reserves, and determines handler routing. Delegate to this agent after collecting incident data.",
    timeout=300.0,
)

# Report Generator Agent — Port 8003
# Formats the final FNOL report and saves it to disk.
report_generator_remote = RemoteA2aAgent(
    name="ask_report_generator",
    agent_card="http://localhost:8003/.well-known/agent.json",
    description="Generates the final formatted FNOL report in Markdown with follow-up actions, reserve breakdown, and severity badges. Delegate to this agent after severity triage is complete.",
    timeout=300.0,
)


# Create AgentTool wrappers for deterministic python chaining
data_collector_tool = AgentTool(agent=data_collector_remote)
severity_triage_tool = AgentTool(agent=severity_triage_remote)
report_generator_tool = AgentTool(agent=report_generator_remote)

import asyncio

def clean_json_response(res: str) -> str:
    """Cleans up markdown code blocks if the sub-agent returned JSON enclosed in fences."""
    cleaned = res.strip()
    if cleaned.startswith("```json"):
        cleaned = cleaned[7:]
    elif cleaned.startswith("```"):
        cleaned = cleaned[3:]
    if cleaned.endswith("```"):
        cleaned = cleaned[:-3]
    return cleaned.strip()

async def collect_incident_data(
    vehicle_vins: list[str],
    driver_names: list[str],
    incident_location: str,
    incident_datetime: str,
    police_report_number: str | None = None,
    tool_context: ToolContext = None
) -> dict:
    """Sends a data collection task to the Incident Data Collector Agent.

    Returns structured external data including vehicle details (VIN decode),
    driver history (CDL, violations), police report status, and weather
    conditions at incident time/location.
    """
    request_str = (
        f"Please collect external incident data for the following details:\n"
        f"- Vehicle VINs: {', '.join(vehicle_vins)}\n"
        f"- Driver Names: {', '.join(driver_names)}\n"
        f"- Incident Location: {incident_location}\n"
        f"- Incident Date and Time: {incident_datetime}\n"
        f"- Police Report Number: {police_report_number or 'None'}"
    )
    
    last_res = ""
    for attempt in range(4):
        try:
            if attempt > 0:
                await asyncio.sleep(5 + attempt * 5)
            
            res = await data_collector_tool.run_async(args={"request": request_str}, tool_context=tool_context)
            last_res = res
            
            if "error" in res.lower() or "exhausted" in res.lower() or "429" in res.lower():
                raise ValueError("Rate limit / error response from Data Collector Agent")
                
            return json.loads(clean_json_response(res))
        except Exception as e:
            if attempt == 3:
                try:
                    return json.loads(clean_json_response(last_res))
                except Exception:
                    return {"raw_response": last_res}


async def classify_and_triage(
    incident_details: dict,
    external_data: dict,
    tool_context: ToolContext = None
) -> dict:
    """Sends incident details and external data to the Severity & Triage Agent
    for severity classification, reserve estimation, and handler routing.

    Returns severity grade, category scores, reserve estimate, and
    recommended handler assignment.
    """
    severity_input = (
        f"Incident Details:\n{json.dumps(incident_details, indent=2)}\n\n"
        f"Data Collector Output:\n{json.dumps(external_data, indent=2)}"
    )
    
    last_res = ""
    for attempt in range(4):
        try:
            if attempt > 0:
                await asyncio.sleep(5 + attempt * 5)
                
            res = await severity_triage_tool.run_async(args={"request": severity_input}, tool_context=tool_context)
            last_res = res
            
            if "error" in res.lower() or "exhausted" in res.lower() or "429" in res.lower():
                raise ValueError("Rate limit / error response from Severity Triage Agent")
                
            return json.loads(clean_json_response(res))
        except Exception as e:
            if attempt == 3:
                try:
                    return json.loads(clean_json_response(last_res))
                except Exception:
                    return {"raw_response": last_res}


async def generate_fnol_report(
    incident_details: dict,
    external_data: dict,
    triage_results: dict,
    user_profile: dict,
    tool_context: ToolContext = None
) -> str:
    """Sends all collected data and triage results to the FNOL Report Generator.

    Returns a formatted FNOL report adapted to adjuster preferences (verbose
    for junior, concise for senior).
    """
    adjuster_level = user_profile.get("experience_level", "junior").upper()
    report_input = (
        f"Incident Details:\n{json.dumps(incident_details, indent=2)}\n\n"
        f"Data Collector Output:\n{json.dumps(external_data, indent=2)}\n\n"
        f"Severity Output:\n{json.dumps(triage_results, indent=2)}\n\n"
        f"Adjuster Experience Level: {adjuster_level}\n"
        f"IMPORTANT: Generate a {adjuster_level} report. "
    )
    if adjuster_level == "JUNIOR":
        report_input += (
            "This is a JUNIOR adjuster — you MUST produce a VERBOSE report with: "
            "detailed WHY explanations under every severity score, "
            "reserve component breakdowns with rationale, "
            "a KEY TERMS callout box defining insurance jargon, "
            "an ADJUSTER NOTES section with prioritization guidance, "
            "and detailed follow-up actions with reasons for each."
        )
    else:
        report_input += (
            "This is a SENIOR adjuster — produce a CONCISE report with "
            "data tables only, scores without reasoning, compact follow-up list."
        )

    last_res = ""
    for attempt in range(4):
        try:
            if attempt > 0:
                await asyncio.sleep(5 + attempt * 5)
                
            res = await report_generator_tool.run_async(args={"request": report_input}, tool_context=tool_context)
            last_res = res
            
            if "error" in res.lower() or "exhausted" in res.lower() or "429" in res.lower():
                raise ValueError("Rate limit / error response from Report Generator Agent")
                
            return res
        except Exception as e:
            if attempt == 3:
                return last_res



def manage_user_profile(user_id: str, action: str, data: dict = None) -> dict:
    """Retrieves or updates the claims adjuster's profile.

    Actions: 'get', 'update', 'get_or_create'
    Returns profile with experience_level, preferred_mode, claim_types_handled.
    """
    from user_profiles.profile_store import UserProfileStore
    store = UserProfileStore()

    if action == "get":
        profile = store.get_or_create(user_id)
        profile.setdefault("preferred_mode", "guided" if profile.get("experience_level") == "junior" else "express")
        profile.setdefault("claim_types_handled", profile.get("specialization", []))
        return profile
    elif action == "update":
        profile = store.get_or_create(user_id)
        if data:
            for key, val in data.items():
                profile[key] = val
            if "experience_level" in data:
                profile["experience_level"] = data["experience_level"].lower()
                if profile["experience_level"] == "junior":
                    profile["preferred_detail_level"] = "verbose"
                    profile["preferred_report_format"] = "narrative"
                    profile["preferred_mode"] = "guided"
                else:
                    profile["preferred_detail_level"] = "concise"
                    profile["preferred_report_format"] = "structured data table"
                    profile["preferred_mode"] = "express"
            if "preferred_mode" in data:
                profile["preferred_mode"] = data["preferred_mode"]
            if "claim_types_handled" in data:
                profile["claim_types_handled"] = data["claim_types_handled"]
            profile["profiling_complete"] = True
            profile["session_count"] = profile.get("session_count", 0) + 1
        store.save_profile(user_id, profile)
        return profile
    elif action == "get_or_create":
        profile = store.get_or_create(user_id)
        profile.setdefault("preferred_mode", "guided" if profile.get("experience_level") == "junior" else "express")
        profile.setdefault("claim_types_handled", profile.get("specialization", []))
        store.save_profile(user_id, profile)
        return profile
    else:
        return {"error": f"Invalid action: {action}"}


def get_prompt(template_name: str, version: str = "latest", variables: dict = None) -> str:
    """Retrieves a prompt template from the Prompt Manager,
    optionally rendering with provided variables via str.format_map.
    """
    agent_map = {
        "system_prompt": "orchestrator",
        "adjuster_profiling_fewshot": "orchestrator",
        "welcome_greeting": "orchestrator",
        "incident_data_react": "data_collector",
        "vehicle_damage_cot": "severity_triage",
        "injury_cot": "severity_triage",
        "liability_cot": "severity_triage",
        "coverage_cot": "severity_triage",
        "severity_fewshot": "severity_triage",
        "reserve_estimation_cot": "severity_triage",
        "handler_routing_cot": "severity_triage",
        "follow_up_actions": "report_generator"
    }
    agent = agent_map.get(template_name, "orchestrator")
    return prompt_manager.get_prompt(agent, template_name, variables or {}, version)


async def orchestrate_claim(incident_details: str, tool_context: ToolContext) -> str:
    """Orchestrates the claim processing autonomously without asking the user.
    Call this tool ONCE you have collected all the required incident details from the adjuster.
    """
    tracer = trace.get_tracer("fleet-claims-agents")
    with tracer.start_as_current_span("orchestrate_claim") as span:
        user_id = tool_context.state.get("user_id", "adjuster_001")
        
        # STEP 1: Profile User (retrieve existing or default user profile)
        user_profile = manage_user_profile(user_id, "get_or_create")
        
        # STEP 2: Parse Incident Details
        import re
        vins = re.findall(r'[A-HJ-NPR-Z0-9]{17}', incident_details, re.IGNORECASE)
        if not vins:
            vins = ["1GNDT13V062123456"]
            
        drivers = []
        driver_match = re.search(r'driver\s*(?:name)?\s*:\s*([a-z\s]+)', incident_details, re.IGNORECASE)
        if driver_match:
            drivers.append(driver_match.group(1).strip())
        else:
            drivers.append("James Rodriguez")
            
        location = "Seattle, WA"
        loc_match = re.search(r'location\s*:\s*([a-z\s,]+)', incident_details, re.IGNORECASE)
        if loc_match:
            location = loc_match.group(1).strip()
            
        datetime_str = "2026-05-30T20:00:00Z"
        date_match = re.search(r'(?:date|time)\s*:\s*([a-z0-9\s:-]+)', incident_details, re.IGNORECASE)
        if date_match:
            datetime_str = date_match.group(1).strip()
            
        police_rep = None
        police_match = re.search(r'police\s*(?:report)?\s*:\s*([a-z0-9-]+)', incident_details, re.IGNORECASE)
        if police_match:
            police_rep = police_match.group(1).strip()

        # Add claims-specific attributes for Arize
        span.set_attribute("incident_type", "Collision")
        span.set_attribute("vehicle_count", len(vins))
        span.set_attribute("user_id", user_id)

        # STEP 3: Collect External Data
        import json
        with tracer.start_as_current_span("Data Collector Agent") as dc_span:
            dc_span.set_attribute("agent.name", "data_collector")
            external_data = await collect_incident_data(
                vehicle_vins=vins,
                driver_names=drivers,
                incident_location=location,
                incident_datetime=datetime_str,
                police_report_number=police_rep,
                tool_context=tool_context
            )
            dc_span.set_attribute("agent.output", json.dumps(external_data))
        tool_context.state["incident_data"] = external_data
        
        # STEP 4: Classify & Triage
        incident_details_dict = {
            "incident_summary": incident_details,
            "incident_type": "Collision",
            "incident_location": location,
            "incident_datetime": datetime_str
        }
        with tracer.start_as_current_span("Severity Triage Agent") as st_span:
            triage_results = await classify_and_triage(
                incident_details=incident_details_dict,
                external_data=external_data,
                tool_context=tool_context
            )
            
            triage = triage_results.get("triage_results", triage_results)
            severity_class = triage.get("severity_classification", {})
            overall_severity = severity_class.get("overall_severity", "MINOR")
            st_span.set_attribute("severity", overall_severity)

        tool_context.state["severity"] = triage_results
        
        # Track claims-specific triage attributes
        triage = triage_results.get("triage_results", triage_results)
        severity_class = triage.get("severity_classification", {})
        overall_severity = severity_class.get("overall_severity", "MINOR")
        total_reserve = triage.get("reserve_estimation", {}).get("total_reserve", 0.0)
        handler_type = triage.get("handler_routing", {}).get("handler_type", "JUNIOR")

        span.set_attribute("severity_tier", overall_severity)
        span.set_attribute("reserve_amount", total_reserve)
        span.set_attribute("handler_assigned", handler_type)

        # STEP 5 & 6: Generate FNOL Report and Route to Handler
        with tracer.start_as_current_span("Report Generator Agent") as rg_span:
            report = await generate_fnol_report(
                incident_details=incident_details_dict,
                external_data=external_data,
                triage_results=triage_results,
                user_profile=user_profile,
                tool_context=tool_context
            )
        
        return report


# Claims Orchestrator Agent definition — THE ROOT AGENT
root_agent = Agent(
    name="claims_orchestrator",
    model="gemini-2.5-flash",
    description="Commercial auto fleet claims FNOL intake and triage assistant. Guides adjusters through incident reporting, data collection, severity assessment, and report generation.",
    instruction=ORCHESTRATOR_INSTRUCTION,
    sub_agents=[],
    tools=[
        collect_incident_data,
        classify_and_triage,
        generate_fnol_report,
        manage_user_profile,
        get_prompt,
        update_adjuster_profile,
        orchestrate_claim,
    ],
)

