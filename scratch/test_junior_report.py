import asyncio
import os
import sys
import json

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

from agents.report_generator import fnol_report_generator_agent
from google.adk.tools.tool_context import ToolContext

async def simulate_junior_report():
    print("--- SIMULATING JUNIOR REPORT GENERATION ---")
    
    incident_details = {
        "incident_type": "Multi-Vehicle Collision",
        "date": "2026-05-15",
        "location": "Downtown Intersection",
        "vehicles": [
            {"id": "FLT-001", "type": "Fleet Truck", "damage": "Heavy front-end", "drivable": False},
            {"id": "CIV-002", "type": "Sedan", "damage": "Total loss", "drivable": False}
        ],
        "injuries": "Driver of sedan hospitalized with neck pain."
    }
    
    triage_results = {
        "overall_severity": "MAJOR",
        "overall_score": 7.5,
        "category_scores": {
            "Vehicle Damage": 8,
            "Injury": 7,
            "Liability": 8,
            "Coverage": 2
        },
        "reserves": {
            "Vehicle Damage": 45000,
            "Bodily Injury": 150000,
            "Liability Defense": 25000,
            "Other": 10000,
            "Total": 230000
        },
        "handler_routing": "Complex Claims Team"
    }
    
    request = f"""
    Incident Details: {json.dumps(incident_details)}
    External Data: "Police report confirms fleet driver ran red light. Weather: Rain."
    Triage Results: {json.dumps(triage_results)}
    Adjuster Experience Level: JUNIOR
    IMPORTANT: Generate a JUNIOR report with verbose explanations, follow-up actions with reasons, key terms, and adjuster notes.
    """
    
    # We use the agent's run method directly
    # Note: In a real A2A setup, this would go through the A2A protocol
    # Here we just want to see what the agent produces
    
    try:
        response = await fnol_report_generator_agent.run_async(request)
        print("\n=== GENERATED REPORT ===\n")
        print(response)
        print("\n========================\n")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(simulate_junior_report())
