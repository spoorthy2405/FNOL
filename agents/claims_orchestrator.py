"""
Claims Orchestrator Agent — Adjuster Profile Management.

With RemoteA2aAgent, the Orchestrator no longer needs local tool functions
for data collection, severity assessment, or report generation.
Those responsibilities are handled by the sub-agents via A2A protocol.

This module only exports the update_adjuster_profile tool, which manages
adjuster preferences stored locally in user_profiles/.
"""

import sys
import os

# Add project root to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from prompt_manager.templates.orchestrator import register_all
from prompt_manager.manager import prompt_manager

# Register orchestrator templates
register_all(prompt_manager)


def update_adjuster_profile(user_id: str, experience_level: str,
                            specialization: str, preferred_detail_level: str,
                            preferred_report_format: str) -> str:
    """Update the adjuster's profile based on their answers to the profiling questions.

    Args:
        user_id: A unique string for the user (can be 'adjuster_001').
        experience_level: 'junior' or 'senior'.
        specialization: A comma-separated list of specializations.
        preferred_detail_level: 'verbose' or 'concise'.
        preferred_report_format: 'narrative' or 'structured data table'.

    Returns:
        Status message.
    """
    from user_profiles.profile_store import UserProfileStore
    store = UserProfileStore()
    profile = store.get_or_create(user_id)
    profile["experience_level"] = experience_level.lower()
    profile["specialization"] = [s.strip() for s in specialization.split(",")] if specialization else []
    profile["preferred_detail_level"] = preferred_detail_level.lower()
    profile["preferred_report_format"] = preferred_report_format.lower()
    profile["profiling_complete"] = True
    profile["session_count"] += 1
    store.save_profile(user_id, profile)
    return f"Profile successfully updated for {user_id}."


# NOTE: With RemoteA2aAgent architecture, the following functions are NO LONGER needed:
# - collect_incident_data() → Handled by Data Collector Agent on Port 8001
# - run_severity_assessment() → Handled by Severity Triage Agent on Port 8002
# - generate_fnol_report() → Handled by Report Generator Agent on Port 8003
#
# The Orchestrator now delegates to these agents via ADK's built-in
# RemoteA2aAgent sub-agent transfers instead of manual tool calls.
