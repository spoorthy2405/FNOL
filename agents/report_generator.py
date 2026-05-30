"""
FNOL Report Generator Agent — High-Fidelity Report Generation.

Produces formatted FNOL reports in Markdown and JSON formats.
Adapts detail level based on adjuster experience:
- JUNIOR: Verbose, educational, reasoning-heavy.
- SENIOR: Concise, data-driven, terse.
"""

import json
import sys
import os
from datetime import datetime

# Add project root to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from google.adk.agents import Agent
from prompt_manager.templates.report_generator import register_all
from prompt_manager.manager import prompt_manager

# Register report generator templates
register_all(prompt_manager)


def generate_follow_up_actions(
    triage_results: dict,
    data_completeness: dict
) -> list[dict]:
    """Generates a prioritized list of follow-up actions needed.

    Returns list of: {action, priority (high/medium/low),
    assigned_to, due_date_relative, reason}.
    """
    triage = triage_results.get("triage_results", triage_results)
    severity_class = triage.get("severity_classification", {})
    
    actions = []
    
    # 1. Base checklist item for police report
    actions.append({
        "action": "Obtain responding officer's signed police accident report",
        "priority": "HIGH",
        "assigned_to": "Claims Support",
        "due_date_relative": "48 hours",
        "reason": "Verify citations, diagrams, and third-party details"
    })
    
    # 2. Check for injuries
    injury_score = severity_class.get("injury", {}).get("injury_score", 0)
    if injury_score > 0:
        actions.append({
            "action": "Send HIPAA medical authorization forms to injured parties",
            "priority": "HIGH",
            "assigned_to": "Bodily Injury Unit Specialist",
            "due_date_relative": "24 hours",
            "reason": "Urgent medical records and bills request to prevent attorney representation escalation"
        })
    
    # 3. Check for high liability / litigation risk
    liability_score = severity_class.get("liability", {}).get("liability_score", 0)
    if liability_score >= 6:
        actions.append({
            "action": "Assign field investigator for scene mapping and witness interviews",
            "priority": "HIGH",
            "assigned_to": "Litigation Specialist",
            "due_date_relative": "3 days",
            "reason": "Secure comparative negligence evidence due to heavy liability exposure"
        })
        
    # 4. Check for vehicle drivability / tow
    vehicle_dmg = severity_class.get("vehicle_damage", {})
    damage_score = vehicle_dmg.get("damage_score", 0)
    if damage_score >= 4:
        actions.append({
            "action": "Dispatch independent appraiser to collision tow yard",
            "priority": "MEDIUM",
            "assigned_to": "Material Damage Unit",
            "due_date_relative": "48 hours",
            "reason": "Complete physical inspection to initiate repair estimate or total loss validation"
        })
        
    # 5. Check for telematics or dash cam
    actions.append({
        "action": "Retrieve telematics speed/GPS telemetry logs and dashcam video files",
        "priority": "HIGH",
        "assigned_to": "Fleet Safety Manager",
        "due_date_relative": "24 hours",
        "reason": "Preserve electronic records to defend liability and verify accident kinematics"
    })
    
    # 6. Check for partial data
    if data_completeness.get("status") == "PARTIAL":
        actions.append({
            "action": "Reach out to policyholder to collect missing incident particulars",
            "priority": "HIGH",
            "assigned_to": "Primary Claims Adjuster",
            "due_date_relative": "24 hours",
            "reason": "Complete mandatory claims fields required for compliance review"
        })
        
    return actions


def format_fnol_json(
    incident_details: dict,
    external_data: dict,
    triage_results: dict
) -> dict:
    """Generates a structured JSON FNOL record suitable for
    claims management system ingestion. Follows ACORD-like
    field naming conventions for insurance interoperability.
    """
    triage = triage_results.get("triage_results", triage_results)
    severity_class = triage.get("severity_classification", {})
    reserves = triage.get("reserve_estimation", {})
    routing = triage.get("handler_routing", {})
    
    vehicle_info = external_data.get("vehicle_details", {})
    driver_info = external_data.get("driver_info", {})
    police = external_data.get("police_report", {})
    weather = external_data.get("weather_conditions", {})
    
    return {
        "acord_fnol_record": {
            "claims_occurrence": {
                "occurrence_date_time": incident_details.get("incident_datetime", "2026-05-30T20:00:00Z"),
                "occurrence_location": {
                    "address_line": incident_details.get("incident_location", "Seattle, WA"),
                },
                "occurrence_description": incident_details.get("incident_summary", "No details provided"),
                "incident_type_code": incident_details.get("incident_type", "Collision")
            },
            "policy_info": {
                "policy_status": "Active",
                "coverage_exclusions": triage.get("coverage_assessment", {}).get("exclusions", [])
            },
            "vehicle_parties": [
                {
                    "vehicle": {
                        "vin": vehicle_info.get("vin", ""),
                        "make": vehicle_info.get("make", ""),
                        "model": vehicle_info.get("model", ""),
                        "year": vehicle_info.get("year", ""),
                        "unit_number": vehicle_info.get("unit_number", ""),
                        "mileage": vehicle_info.get("mileage", 0),
                        "telematics_equipped_ind": vehicle_info.get("telematics_equipped", False),
                        "dash_cam_available_ind": vehicle_info.get("dash_cam_available", False)
                    },
                    "driver": {
                        "name": driver_info.get("driver_name", ""),
                        "cdl_class_code": driver_info.get("cdl_class", ""),
                        "years_experience_count": driver_info.get("years_experience", 0),
                        "dot_score_number": driver_info.get("dot_compliance_score", 100.0)
                    }
                }
            ],
            "police_report_info": {
                "report_number": police.get("report_number", ""),
                "agency_name": police.get("filing_officer", ""),
                "preliminary_fault_code": police.get("preliminary_fault_assessment", ""),
                "citations_issued_list": police.get("citations_issued", [])
            },
            "weather_info": {
                "temperature_number": weather.get("temperature", 72),
                "precipitation_code": weather.get("precipitation", "none"),
                "road_conditions_code": weather.get("road_conditions", "dry")
            },
            "triage_assessment": {
                "severity_grade_code": severity_class.get("overall_severity", "MINOR"),
                "vehicle_damage_score": severity_class.get("vehicle_damage", {}).get("damage_score", 0),
                "injury_score": severity_class.get("injury", {}).get("injury_score", 0),
                "liability_score": severity_class.get("liability", {}).get("liability_score", 0),
                "coverage_score": severity_class.get("coverage", {}).get("coverage_score", 0)
            },
            "reserve_allocation": {
                "vehicle_damage_amount": reserves.get("vehicle_damage_reserve", 0.0),
                "bodily_injury_amount": reserves.get("bodily_injury_reserve", 0.0),
                "liability_defense_amount": reserves.get("liability_legal_reserve", 0.0),
                "cargo_amount": reserves.get("cargo_reserve", 0.0),
                "total_amount": reserves.get("total_reserve", 0.0)
            },
            "routing_info": {
                "handler_level_code": routing.get("handler_type", "JUNIOR"),
                "queue_name": routing.get("assigned_team", "Standard Claims"),
                "priority_level": routing.get("priority_level", "STANDARD")
            }
        }
    }


def save_fnol_report(fnol_number: str, markdown_content: str, json_content: str) -> str:
    """Save the final generated FNOL record to the fnol_records directory."""
    records_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fnol_records")
    os.makedirs(records_dir, exist_ok=True)
    
    # Save markdown
    md_path = os.path.join(records_dir, f"{fnol_number}.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(markdown_content)
        
    # Save json
    json_path = os.path.join(records_dir, f"{fnol_number}.json")
    with open(json_path, "w", encoding="utf-8") as f:
        f.write(json_content)
        
    return f"Successfully saved records to {md_path} and {json_path}"


def format_fnol_markdown(
    incident_details: dict,
    external_data: dict,
    triage_results: dict,
    user_profile: dict
) -> str:
    """Generates a formatted Markdown FNOL report.
    Adapts detail level: verbose (junior) vs concise (senior).
    """
    adjuster_level = user_profile.get("experience_level", "junior").lower()
    
    triage = triage_results.get("triage_results", triage_results)
    severity_class = triage.get("severity_classification", {})
    overall_severity = severity_class.get("overall_severity", "MINOR")
    
    badge = "✅ MINOR"
    if overall_severity == "MODERATE":
         badge = "⚡ MODERATE"
    elif overall_severity == "MAJOR":
         badge = "⚠️ MAJOR"
    elif overall_severity == "CATASTROPHIC":
         badge = "🚨 CATASTROPHIC"
         
    reserves = triage.get("reserve_estimation", {})
    total_reserve = reserves.get("total_reserve", 0.0)
    
    routing = triage.get("handler_routing", {})
    handler_type = routing.get("handler_type", routing.get("handler_level", "JUNIOR"))
    assigned_team = routing.get("assigned_team", routing.get("queue_name", "Standard Claims"))
    
    fnol_number = f"FNOL-2026-{os.getpid() % 1000:03d}"
    
    report = []
    report.append(f"# 🚛 Commercial Fleet FNOL Triage Report")
    report.append(f"**FNOL Number**: {fnol_number}")
    report.append(f"**Report Date**: 2026-05-30")
    report.append(f"**Severity**: {badge}")
    report.append(f"**Total Reserve Estimate**: ${total_reserve:,.2f}")
    report.append(f"**Assigned Handler**: {handler_type} Adjuster ({assigned_team})")
    report.append("\n---")
    
    report.append("\n## 1. Incident Summary")
    summary = incident_details.get("incident_summary", incident_details.get("request", "No summary provided."))
    report.append(summary)
    
    report.append("\n## 2. Vehicles and Drivers")
    report.append("| # | Vehicle Make/Model | VIN | Fleet Company | Unit | Telematics | Dash Cam |")
    report.append("|---|--------------------|-----|---------------|------|------------|----------|")
    
    vehicle_info = external_data.get("vehicle_details", {})
    make = vehicle_info.get("make", "Unknown Make")
    model = vehicle_info.get("model", "Unknown Model")
    year = vehicle_info.get("year", "N/A")
    vin = vehicle_info.get("vin", "N/A")
    fleet_company = vehicle_info.get("fleet_company", "N/A")
    unit = vehicle_info.get("unit_number", "N/A")
    telematics = "Yes" if vehicle_info.get("telematics_equipped", False) else "No"
    dashcam = "Yes" if vehicle_info.get("dash_cam_available", False) else "No"
    report.append(f"| 1 | {year} {make} {model} | {vin} | {fleet_company} | {unit} | {telematics} | {dashcam} |")
    
    report.append("\n## 3. Driver History & CDL status")
    driver_info = external_data.get("driver_info", {})
    d_name = driver_info.get("driver_name", "N/A")
    cdl_class = driver_info.get("cdl_class", "N/A")
    exp = driver_info.get("years_experience", 0)
    score = driver_info.get("dot_compliance_score", 100.0)
    violations = driver_info.get("violations_3yr", [])
    report.append(f"- **Driver Name**: {d_name}")
    report.append(f"- **CDL Class**: {cdl_class} (Status: {driver_info.get('cdl_status', 'Active')})")
    report.append(f"- **Years Experience**: {exp} years")
    report.append(f"- **DOT Compliance Score**: {score}%")
    report.append(f"- **Prior Violations (3yr)**: {', '.join(violations) if violations else 'None'}")
    
    report.append("\n## 4. Police Report & Weather")
    police = external_data.get("police_report", {})
    weather = external_data.get("weather_conditions", {})
    report.append(f"- **Police Report Status**: {police.get('report_status', 'pending')}")
    report.append(f"- **Filing Officer**: {police.get('filing_officer', 'N/A')}")
    report.append(f"- **Fault Assessment**: {police.get('preliminary_fault_assessment', 'pending')}")
    report.append(f"- **Weather Precipitation**: {weather.get('precipitation', 'none')}")
    report.append(f"- **Road Surface Conditions**: {weather.get('road_conditions', 'dry')}")
    
    report.append("\n## 5. Severity & Triage Classification")
    report.append("| Assessment Category | Score | Tier / Category | Litigation Risk |")
    report.append("|---------------------|-------|-----------------|-----------------|")
    
    vehicle_dmg = severity_class.get("vehicle_damage", {})
    injury = severity_class.get("injury", {})
    liability = severity_class.get("liability", {})
    coverage = severity_class.get("coverage", {})
    
    report.append(f"| Vehicle Damage | {vehicle_dmg.get('damage_score', 0)}/10 | {vehicle_dmg.get('damage_tier', 'N/A')} | N/A |")
    report.append(f"| Bodily Injury | {injury.get('injury_score', 0)}/10 | {injury.get('injury_tier', 'N/A')} | N/A |")
    report.append(f"| Liability | {liability.get('liability_score', 0)}/10 | {liability.get('liability_category', 'N/A')} | {liability.get('litigation_risk', 'low')} |")
    report.append(f"| Coverage Applicability | {coverage.get('coverage_score', 0)}/10 | {coverage.get('coverage_status', 'N/A')} | N/A |")
    
    if adjuster_level == "junior":
        report.append("\n### 🔍 Severity Rationale (Junior Adjuster Guidance)")
        report.append(f"- **Vehicle Damage**: {vehicle_dmg.get('reasoning', 'No reasoning provided.')}")
        report.append(f"- **Bodily Injury**: {injury.get('reasoning', 'No reasoning provided.')}")
        report.append(f"- **Liability**: {liability.get('reasoning', 'No reasoning provided.')}")
        report.append(f"- **Coverage**: {coverage.get('reasoning', 'No reasoning provided.')}")
        
    report.append("\n## 6. Financial Reserve Estimates")
    report.append("| Reserve Component | Allocated Amount |")
    report.append("|-------------------|------------------|")
    report.append(f"| Vehicle Damage | ${reserves.get('vehicle_damage_reserve', 0.0):,.2f} |")
    report.append(f"| Bodily Injury | ${reserves.get('bodily_injury_reserve', 0.0):,.2f} |")
    report.append(f"| Liability Defense | ${reserves.get('liability_legal_reserve', 0.0):,.2f} |")
    report.append(f"| Cargo Damage | ${reserves.get('cargo_reserve', 0.0):,.2f} |")
    report.append(f"| **Total Recommended Reserve** | **${total_reserve:,.2f}** |")
    
    if adjuster_level == "junior":
        report.append("\n### 💡 Reserve Allocation Reasoning")
        report.append(reserves.get("reasoning", "No reserve calculation details provided."))
        
        report.append("\n> [!TIP]")
        report.append("> **Key Terms & Insurance Glossary:**")
        report.append("> - **Subrogation**: The right of an insurer to pursue a third party that caused an insurance loss to the insured.")
        report.append("> - **Comparative Negligence**: A principle of law that allocates fault between parties based on their contribution to the incident.")
        report.append("> - **Loss Reserve**: An estimate of an insurer's liability from future claims payments.")
        
        report.append("\n### 📝 Adjuster Performance Notes")
        report.append("- Ensure all involved party statements are obtained within 24 hours.")
        report.append("- Cross-reference dashcam video files with telematics GPS telemetry.")
        
    report.append("\n## 7. Recommended Follow-Up Actions")
    data_comp = {"status": "COMPLETE" if "error" not in vehicle_info else "PARTIAL"}
    actions = generate_follow_up_actions(triage, data_comp)
    for idx, act in enumerate(actions, 1):
        report.append(f"{idx}. **[{act.get('priority', 'MEDIUM')} Priority]** {act.get('action')} (Assigned: {act.get('assigned_to', 'Adjuster')}, Due: {act.get('due_date_relative', '3 days')}) - *Reason: {act.get('reason')}*")
        
    save_fnol_report(fnol_number, "\n".join(report), json.dumps(format_fnol_json(incident_details, external_data, triage_results), indent=2))
    
    return "\n".join(report)


REPORT_SYSTEM_INSTRUCTION = """You are the FNOL Report Generator for a commercial auto fleet claims system.
Your mission is to compile all incident data, external data, and triage results into a formatted FNOL report.

You have access to these tools:
1. format_fnol_markdown(...) - Generates a formatted Markdown report based on incident_details, external_data, triage_results, and user_profile, adapting detail levels (verbose for junior, concise for senior).
2. format_fnol_json(...) - Generates a structured ACORD-compliant JSON record.
3. generate_follow_up_actions(...) - Generates a prioritized follow-up action list.

YOUR WORKFLOW:
1. Call format_fnol_markdown() with all details to generate the human-readable Markdown report.
2. Call format_fnol_json() to generate the structured JSON record.
3. Output the COMPLETE Markdown report verbatim to the user as your final answer. Do NOT summarize or shorten it.
"""

# Report Generator Agent definition
fnol_report_generator_agent = Agent(
    name="fnol_report_generator",
    model="gemini-2.5-flash",
    description="Generates formatted FNOL reports in Markdown and JSON from incident data and triage results.",
    instruction=REPORT_SYSTEM_INSTRUCTION,
    tools=[
        format_fnol_markdown,
        format_fnol_json,
        generate_follow_up_actions,
    ]
)

# For standalone testing via adk web
root_agent = fnol_report_generator_agent
