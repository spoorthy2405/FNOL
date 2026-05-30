"""
Mock Police Report API — Retrieve police reports by report number.
Returns agency, fault determination, citations, and responding officer.
"""

import json
import os

def _load_police_reports():
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "mock_fleet_data", "police_reports.json")
    with open(path, "r") as f:
        return json.load(f)


def get_police_report(report_number: str) -> dict:
    """Retrieve police report by report number.

    Args:
        report_number: Police report identifier (e.g., 'PD-2026-08834').

    Returns:
        Dict with report details or error message if not found.
    """
    reports = _load_police_reports()
    return reports.get(report_number, {"error": f"Report '{report_number}' not found"})
