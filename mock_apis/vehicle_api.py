"""
Mock Fleet Vehicle API — VIN lookup for fleet vehicles.
Returns vehicle details including year, make, model, fleet unit, and account.
"""

import json
import os

def _load_vehicles():
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "mock_fleet_data", "vehicles.json")
    print(f"[DEBUG] Attempting to load vehicles from: {path}")
    with open(path, "r") as f:
        return json.load(f)


def lookup_vehicle_by_vin(vin: str) -> dict:
    """Simulated fleet vehicle database lookup by VIN number.

    Args:
        vin: 17-character Vehicle Identification Number.

    Returns:
        Dict with vehicle details or error message if VIN not found.
    """
    vehicles = _load_vehicles()
    return vehicles.get(vin, {"error": f"VIN '{vin}' not found in fleet database"})
