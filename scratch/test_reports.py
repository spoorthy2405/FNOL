import httpx
import json

def test_report_generation(adjuster_level):
    url = "http://localhost:8003/jsonrpc"
    
    incident_details = {
        "incident_id": "INC-2026-05-15-001",
        "type": "Parking lot collision",
        "vehicles": [{"id": "FV-0892", "make": "Ford", "model": "Transit 250", "damage": "Rear bumper dented"}],
        "injuries": "None",
        "location": "Dallas, TX"
    }
    
    external_data = {
        "vehicle_lookup": {"vin": "1FTFW1ET5DFC10235", "status": "Active"},
        "police_report": {"agency": "Dallas PD", "number": "2026-9912", "findings": "Fleet driver backed into bollard."},
        "weather": "Clear, 75F"
    }
    
    triage_results = {
        "severity": "MINOR",
        "scores": {"damage": 2, "injury": 0, "liability": 3, "coverage": 1},
        "reserves": {"total": 3500, "breakdown": {"damage": 2500, "liability": 0, "other": 1000}},
        "handler": "Standard Claims Team"
    }

    # Format the request for the A2A JSON-RPC interface
    # The A2AStarletteApplication handles JSON-RPC. 
    # Usually it expects a 'message' or similar in the 'request' field.
    
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "execute",
        "params": {
            "input": f"Incident: {json.dumps(incident_details)}\nData: {json.dumps(external_data)}\nTriage: {json.dumps(triage_results)}\nAdjuster Level: {adjuster_level}\nIMPORTANT: Generate a {adjuster_level} report."
        }
    }
    
    try:
        response = httpx.post(url, json=payload, timeout=30.0)
        return response.json()
    except Exception as e:
        return str(e)

print("Testing JUNIOR report:")
print(json.dumps(test_report_generation("JUNIOR"), indent=2))

print("\nTesting SENIOR report:")
print(json.dumps(test_report_generation("SENIOR"), indent=2))
