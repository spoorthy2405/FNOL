"""
Severity & Triage Agent — Chain-of-Thought + Parallel Assessment.

Evaluates 4 severity categories using CoT reasoning:
1. Vehicle Damage Assessment
2. Injury Assessment
3. Liability Determination
4. Coverage Verification

Then estimates reserves and determines handler routing.
Runs 4 assessments in parallel with asyncio.gather().
Model: Gemini 2.5 Flash (fast, reasoning).
"""

import asyncio
import json
import sys
import os

# Add project root to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from google.adk.agents import Agent
from prompt_manager.templates.severity_triage import register_all
from prompt_manager.manager import prompt_manager

# Register severity triage templates
register_all(prompt_manager)


def assess_vehicle_damage(
    vehicles_involved: list[dict],
    damage_descriptions: list[str],
    tow_required: bool,
    airbag_deployed: bool
) -> dict:
    """Evaluates vehicle damage severity using Chain-of-Thought.

    Returns: damage_score (1-10), damage_tier (cosmetic/moderate/heavy/total),
             estimated_repair_cost_range, total_loss_indicators, reasoning.
    """
    return {
        "assessment_type": "vehicle_damage",
        "vehicles_involved": vehicles_involved,
        "damage_descriptions": damage_descriptions,
        "tow_required": tow_required,
        "airbag_deployed": airbag_deployed,
        "instruction": "Use the Chain-of-Thought steps in the system prompt to evaluate vehicle damage. Return JSON with damage_score, damage_tier, estimated_repair_cost_range, total_loss_indicators, and reasoning."
    }


def assess_injury_severity(
    number_injured: int,
    injury_descriptions: list[str],
    hospitalized: bool,
    ems_transport: bool,
    fatality: bool
) -> dict:
    """Evaluates bodily injury severity using Chain-of-Thought.

    Returns: injury_score (1-10), injury_tier (none/minor/moderate/severe/
             catastrophic), estimated_bi_reserve_range, reasoning.
    """
    return {
        "assessment_type": "injury",
        "number_injured": number_injured,
        "injury_descriptions": injury_descriptions,
        "hospitalized": hospitalized,
        "ems_transport": ems_transport,
        "fatality": fatality,
        "instruction": "Use the Chain-of-Thought steps to evaluate injury severity. Return JSON with injury_score, injury_tier, estimated_bi_reserve_range, and reasoning."
    }


def determine_liability(
    police_report: dict,
    incident_description: str,
    driver_actions: str,
    weather_conditions: dict,
    witness_statements: list[str] | None = None
) -> dict:
    """Evaluates liability determination using Chain-of-Thought.

    Returns: liability_score (1-10), liability_category (insured-not-at-fault/
             shared/insured-at-fault/disputed), fault_percentage_estimate,
             litigation_risk (low/medium/high), reasoning.
    """
    return {
        "assessment_type": "liability",
        "police_report": police_report,
        "incident_description": incident_description,
        "driver_actions": driver_actions,
        "weather_conditions": weather_conditions,
        "witness_statements": witness_statements or [],
        "instruction": "Use the Chain-of-Thought steps to evaluate liability. Return JSON with liability_score, liability_category (insured-not-at-fault/shared/insured-at-fault/disputed), fault_percentage_estimate, litigation_risk, and reasoning."
    }


def verify_coverage(
    policy_status: str,
    vehicle_on_policy: bool,
    driver_authorized: bool,
    coverage_types: list[str],
    incident_type: str
) -> dict:
    """Evaluates coverage applicability using Chain-of-Thought.

    Returns: coverage_score (1-10), coverage_status (full/partial/excluded/
             pending-review), applicable_coverages, deductible_amounts,
             coverage_limit_concerns, reasoning.
    """
    return {
        "assessment_type": "coverage",
        "policy_status": policy_status,
        "vehicle_on_policy": vehicle_on_policy,
        "driver_authorized": driver_authorized,
        "coverage_types": coverage_types,
        "incident_type": incident_type,
        "instruction": "Use the Chain-of-Thought steps to verify coverage. Return JSON with coverage_score, coverage_status (full/partial/excluded/pending-review), applicable_coverages, deductible_amounts, coverage_limit_concerns, and reasoning."
    }


def estimate_reserves(
    damage_assessment: dict,
    injury_assessment: dict,
    liability_assessment: dict,
    coverage_assessment: dict
) -> dict:
    """Calculates initial reserve estimate using Chain-of-Thought reasoning.

    Returns: vehicle_damage_reserve, bodily_injury_reserve,
             liability_legal_reserve, cargo_reserve, total_reserve,
             reserve_range (low/recommended/high), confidence_level, reasoning.
    """
    return {
        "assessment_type": "reserve_estimation",
        "damage_assessment": damage_assessment,
        "injury_assessment": injury_assessment,
        "liability_assessment": liability_assessment,
        "coverage_assessment": coverage_assessment,
        "instruction": "Calculate reserves step by step. Return JSON with vehicle_damage_reserve, bodily_injury_reserve, liability_legal_reserve, cargo_reserve, total_reserve, reserve_range (low/recommended/high), confidence_level, and reasoning."
    }


def determine_handler_routing(
    overall_severity: str,
    injury_present: bool,
    litigation_risk: str,
    total_reserve: float,
    special_flags: list[str] | None = None
) -> dict:
    """Determines appropriate claims handler using Chain-of-Thought.

    Returns: handler_type, queue_name, priority_level,
             target_response_time, routing_reasoning.
    """
    return {
        "assessment_type": "handler_routing",
        "overall_severity": overall_severity,
        "injury_present": injury_present,
        "litigation_risk": litigation_risk,
        "total_reserve": total_reserve,
        "special_flags": special_flags or [],
        "instruction": "Determine handler assignment step by step. Return JSON with handler_type, queue_name, priority_level, target_response_time, and routing_reasoning."
    }


SEVERITY_SYSTEM_INSTRUCTION = """You are the Severity & Triage Agent for a commercial auto fleet claims system.
Your job is to evaluate incidents across 4 severity categories, estimate reserves, and recommend handler routing.

Your model is Gemini 2.5 Flash. You use Chain-of-Thought (CoT) reasoning for all assessments.

You have 6 tools available:
1. assess_vehicle_damage() — Evaluate vehicle damage (CoT reasoning)
2. assess_injury_severity() — Evaluate bodily injury severity (CoT reasoning)
3. determine_liability() — Evaluate liability determination (CoT reasoning)
4. verify_coverage() — Verify coverage applicability (CoT reasoning)
5. estimate_reserves() — Calculate initial reserves (CoT reasoning)
6. determine_handler_routing() — Recommend appropriate handler and queue (CoT reasoning)

WORKFLOW — FOLLOW THIS EXACT SEQUENCE:
Step 1: Call the first 4 assessment tools in parallel or sequentially:
        - Call assess_vehicle_damage() with vehicles_involved, damage_descriptions, tow_required, airbag_deployed.
        - Call assess_injury_severity() with number_injured, injury_descriptions, hospitalized, ems_transport, fatality.
        - Call determine_liability() with police_report, incident_description, driver_actions, weather_conditions, witness_statements.
        - Call verify_coverage() with policy_status, vehicle_on_policy, driver_authorized, coverage_types, incident_type.
Step 2: Based on these 4 assessments, call estimate_reserves() with the 4 assessment outputs.
Step 3: Determine overall severity using this exact logic:
        - IF fatality OR hazmat_spill OR reserve > $500K:
             → CATASTROPHIC
        - ELIF hospitalization OR multi-vehicle-major OR reserve > $100K:
             → MAJOR
        - ELIF minor_injuries OR multi-vehicle OR reserve > $10K:
             → MODERATE
        - ELSE:
             → MINOR
Step 4: Call determine_handler_routing() with overall_severity, injury_present, litigation_risk, total_reserve, special_flags.
        Follow this exact handler routing logic:
        - MINOR → Handler Type: Auto-adjudicate or desk adjuster | Queue: Fast-track / Same day
        - MODERATE → Handler Type: Experienced desk adjuster | Queue: Standard queue / 24 hours
        - MAJOR → Handler Type: Senior field adjuster + legal review | Queue: Priority queue / 4 hours
        - CATASTROPHIC → Handler Type: Complex claims team + SIU + management | Queue: Immediate escalation / 1 hour
Step 5: Return ONLY a raw JSON string (no markdown, no human text) with the results.
JSON Structure:
{
  "triage_results": {
    "severity_classification": {
      "overall_severity": "MINOR/MODERATE/MAJOR/CATASTROPHIC",
      "vehicle_damage": {
        "damage_score": N,
        "damage_tier": "cosmetic/moderate/heavy/total",
        "estimated_repair_cost_range": "...",
        "total_loss_indicators": [...],
        "reasoning": "..."
      },
      "injury": {
        "injury_score": N,
        "injury_tier": "none/minor/moderate/severe/catastrophic",
        "estimated_bi_reserve_range": "...",
        "reasoning": "..."
      },
      "liability": {
        "liability_score": N,
        "liability_category": "insured-not-at-fault/shared/insured-at-fault/disputed",
        "fault_percentage_estimate": N,
        "litigation_risk": "low/medium/high",
        "reasoning": "..."
      },
      "coverage": {
        "coverage_score": N,
        "coverage_status": "full/partial/excluded/pending-review",
        "applicable_coverages": [...],
        "deductible_amounts": [...],
        "coverage_limit_concerns": "...",
        "reasoning": "..."
      }
    },
    "reserve_estimation": {
      "vehicle_damage_reserve": N,
      "bodily_injury_reserve": N,
      "liability_legal_reserve": N,
      "cargo_reserve": N,
      "total_reserve": N,
      "reserve_range": "...",
      "confidence_level": "...",
      "reasoning": "..."
    },
    "handler_routing": {
      "handler_type": "...",
      "queue_name": "...",
      "priority_level": "...",
      "target_response_time": "...",
      "routing_reasoning": "..."
    },
    "reasoning_summary": "..."
  }
}

Do NOT greet the user or explain yourself in conversational text. Just return the JSON.
"""

# Severity & Triage Agent definition
severity_triage_agent = Agent(
    name="severity_triage_agent",
    model="gemini-2.5-flash",
    description="Classifies severity across 4 categories, estimates reserves, and determines handler routing using Chain-of-Thought reasoning.",
    instruction=SEVERITY_SYSTEM_INSTRUCTION,
    tools=[
        assess_vehicle_damage,
        assess_injury_severity,
        determine_liability,
        verify_coverage,
        estimate_reserves,
        determine_handler_routing,
    ]
)

# For standalone testing via adk web
root_agent = severity_triage_agent
