"""
Incident Data Collector Agent — ReAct Pattern.

Gathers vehicle, driver, police, and weather data from mock external APIs.
Uses ReAct (Reasoning + Acting) prompting with tool calls.
Model: Gemini 2.5 Flash (fast, task-based).
"""

import json
import sys
import os

# Add project root to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from google.adk.agents import Agent
from mock_apis.vehicle_api import lookup_vehicle_by_vin as _lookup_vin
from mock_apis.police_report_api import get_police_report as _get_police
from mock_apis.weather_api import get_weather_conditions as _get_weather
from mock_apis.driver_api import get_driver_history as _get_driver
from prompt_manager.templates.data_collector import register_all
from prompt_manager.manager import prompt_manager

# Register data collector templates
register_all(prompt_manager)


def decode_vin(vin: str) -> dict:
    """Simulated NHTSA VIN decode API call.

    Returns: year, make, model, body_class, weight_class, gvwr,
             engine_type, fuel_type, cargo_type_capability.
    """
    data = _lookup_vin(vin)
    if "error" not in data:
        make = data.get("make", "")
        model = data.get("model", "")
        year = data.get("year", 2021)
        weight_class = data.get("weight_class", "Class 8")
        
        if "Cascadia" in model:
            return {
                "year": year,
                "make": make,
                "model": model,
                "body_class": "Truck-Tractor",
                "weight_class": weight_class,
                "gvwr": "Heavy Duty Class 8 (> 33,000 lbs)",
                "engine_type": "Detroit DD15 14.8L",
                "fuel_type": "Diesel",
                "cargo_type_capability": "Dry Van / Reefer / Flatbed"
            }
        else:
            return {
                "year": year,
                "make": make,
                "model": model,
                "body_class": "Cargo Van",
                "weight_class": weight_class,
                "gvwr": "Light Duty Class 2 (6,001 - 10,000 lbs)",
                "engine_type": "3.5L EcoBoost V6",
                "fuel_type": "Gasoline",
                "cargo_type_capability": "Small Parcel / Local Freight"
            }
    
    if vin.upper().startswith("1FU") or "1FU" in vin.upper():
        return {
            "year": 2021,
            "make": "Freightliner",
            "model": "Cascadia",
            "body_class": "Truck-Tractor",
            "weight_class": "Class 8",
            "gvwr": "Heavy Duty Class 8 (> 33,000 lbs)",
            "engine_type": "Detroit DD15 14.8L",
            "fuel_type": "Diesel",
            "cargo_type_capability": "Dry Van / Reefer / Flatbed"
        }

    return {
        "year": 2022,
        "make": "Ford",
        "model": "Transit 250",
        "body_class": "Cargo Van",
        "weight_class": "Class 2",
        "gvwr": "Light Duty Class 2 (6,001 - 10,000 lbs)",
        "engine_type": "3.5L V6",
        "fuel_type": "Gasoline",
        "cargo_type_capability": "Small Parcel / Local Freight"
    }



def lookup_driver_history(driver_name: str, license_number: str = None) -> dict:
    """Simulated DOT/DMV driver record API call.

    Returns: cdl_status, cdl_class, endorsements, restrictions,
             violations_3yr (list), accidents_5yr (list), dot_compliance_score,
             years_experience, prior_claims (list).
    """
    data = _get_driver(driver_name)
    if "error" not in data:
        cdl_class = data.get("cdl_class", "Class A")
        years_experience = data.get("years_experience", 12)
        dot_compliance_score = data.get("dot_compliance_score", 98.5)
        
        if "Rodriguez" in driver_name:
            return {
                "cdl_status": "Active",
                "cdl_class": cdl_class,
                "endorsements": ["H (Hazardous Materials)", "T (Double/Triple Trailers)"],
                "restrictions": ["E (No Manual Transmission)"],
                "violations_3yr": [],
                "accidents_5yr": [],
                "dot_compliance_score": dot_compliance_score,
                "years_experience": years_experience,
                "prior_claims": []
            }
        else:
            return {
                "cdl_status": "Active",
                "cdl_class": cdl_class,
                "endorsements": [],
                "restrictions": [],
                "violations_3yr": ["Speeding in school zone (2025)"],
                "accidents_5yr": ["Minor backing incident (2024)"],
                "dot_compliance_score": dot_compliance_score,
                "years_experience": years_experience,
                "prior_claims": ["Minor PD Claim (2024)"]
            }
            
    return {
        "cdl_status": "Active",
        "cdl_class": "Class A",
        "endorsements": [],
        "restrictions": [],
        "violations_3yr": [],
        "accidents_5yr": [],
        "dot_compliance_score": 95.0,
        "years_experience": 5,
        "prior_claims": []
    }


def lookup_police_report(report_number: str = None, incident_location: str = None,
                         incident_date: str = None) -> dict:
    """Simulated law enforcement records API call.

    Returns: report_status (filed/pending/not_filed), filing_officer,
             preliminary_fault_assessment, citations_issued (list),
             diagram_available, narrative_summary.
    """
    if report_number:
        data = _get_police(report_number)
        if "error" not in data:
            return {
                "report_status": "filed",
                "filing_officer": f"{data.get('responding_officer', 'Officer')} ({data.get('agency', 'Local PD')})",
                "preliminary_fault_assessment": data.get("fault", "None assigned"),
                "citations_issued": data.get("citations", []),
                "diagram_available": data.get("diagram_available", False),
                "narrative_summary": f"Incident logged under report {report_number}. Preliminary assessment: {data.get('fault', 'none')}."
            }
            
    return {
        "report_status": "pending",
        "filing_officer": "Unknown",
        "preliminary_fault_assessment": "Investigation ongoing",
        "citations_issued": [],
        "diagram_available": False,
        "narrative_summary": "No report found. Officer response was dispatched but report is pending."
    }


def lookup_weather_conditions(location: str, datetime_str: str) -> dict:
    """Simulated weather API call for conditions at incident time/location.

    Returns: temperature, precipitation (rain/snow/ice/none),
             visibility_miles, wind_speed_mph, road_conditions
             (dry/wet/icy/flooded), weather_advisory_active.
    """
    data = _get_weather(location, datetime_str)
    condition = data.get("condition", "clear")
    
    precip = "none"
    if condition in ("rain", "snow", "ice"):
        precip = condition
        
    vis_miles = 10.0
    vis_str = data.get("visibility", "good")
    if vis_str == "reduced":
        vis_miles = 3.0
    elif vis_str in ("poor", "very poor"):
        vis_miles = 0.5
        
    return {
        "temperature": data.get("temperature_f", 72),
        "precipitation": precip,
        "visibility_miles": vis_miles,
        "wind_speed_mph": data.get("wind_speed_mph", 5),
        "road_conditions": data.get("road_surface", "dry"),
        "weather_advisory_active": data.get("contributing_factor", False)
    }


def lookup_fleet_vehicle(vin: str, fleet_id: str = None) -> dict:
    """Simulated fleet management system API call.

    Returns: unit_number, fleet_company, last_maintenance_date,
             maintenance_status (current/overdue), mileage,
             active_recalls (list), telematics_equipped,
             dash_cam_available.
    """
    data = _lookup_vin(vin)
    if "error" not in data:
        unit = data.get("fleet_unit", "Unknown")
        company = data.get("fleet_account", "Unknown")
        last_maint = data.get("last_maintenance", "2026-01-01")
        recall = data.get("recall_status", "NONE")
        recalls = [] if recall == "NONE" else [recall]
        
        if "Cascadia" in data.get("model", ""):
            return {
                "unit_number": unit,
                "fleet_company": company,
                "last_maintenance_date": last_maint,
                "maintenance_status": "current",
                "mileage": 142500,
                "active_recalls": recalls,
                "telematics_equipped": True,
                "dash_cam_available": True
            }
        else:
            return {
                "unit_number": unit,
                "fleet_company": company,
                "last_maintenance_date": last_maint,
                "maintenance_status": "current",
                "mileage": 34120,
                "active_recalls": recalls,
                "telematics_equipped": True,
                "dash_cam_available": False
            }
            
    return {
        "unit_number": "FV-0892",
        "fleet_company": "Rapid Delivery Services",
        "last_maintenance_date": "2026-04-01",
        "maintenance_status": "current",
        "mileage": 34120,
        "active_recalls": [],
        "telematics_equipped": True,
        "dash_cam_available": False
    }


# Build the instruction from the ReAct template
_instruction = prompt_manager.get_prompt("data_collector", "incident_data_react", {
    "incident_summary": "Incident details will be provided at runtime by the orchestrator.",
    "missing_fields": "All fields — this is the initial load. Collect everything available."
})

# Data Collector Agent definition
data_collector_agent = Agent(
    name="incident_data_collector",
    model="gemini-2.5-flash",
    description="Collects vehicle, driver, police, and weather data for auto fleet FNOL claims using ReAct tool calling.",
    instruction=_instruction,
    tools=[
        decode_vin,
        lookup_driver_history,
        lookup_police_report,
        lookup_weather_conditions,
        lookup_fleet_vehicle,
    ]
)

# For standalone testing via adk web
root_agent = data_collector_agent
