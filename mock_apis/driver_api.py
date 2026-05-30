"""
Mock Driver History API — Fleet driver records and CDL status.
Returns CDL class, experience, prior incidents, and DOT compliance.
"""

import json
import os

def _load_drivers():
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "mock_fleet_data", "drivers.json")
    with open(path, "r") as f:
        return json.load(f)


def get_driver_history(driver_name: str) -> dict:
    """Get driver record and CDL status from fleet driver database.

    Args:
        driver_name: Full name of the driver to look up.

    Returns:
        Dict with driver history and CDL details, or error if not found.
    """
    drivers = _load_drivers()
    return drivers.get(driver_name, {"error": "Driver not found", "driver_name": driver_name})
