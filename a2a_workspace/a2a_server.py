"""
A2A Server — DEPRECATED.

This Flask-based manual A2A server is NO LONGER USED in the current architecture.
All sub-agents now use ADK's built-in `to_a2a()` wrapper which automatically:
  - Serves the agent card at /.well-known/agent.json
  - Handles A2A JSON-RPC message/send requests
  - Manages session state and response formatting

The sub-agent servers are now started via:
  - data_collector_agent/main.py     → Port 8001 (uses to_a2a)
  - severity_triage_agent/main.py    → Port 8002 (uses to_a2a)
  - report_generator_agent/main.py   → Port 8003 (uses to_a2a)

The Orchestrator connects to them using RemoteA2aAgent (sub_agents=[...])
defined in claims_orchestrator/agent.py.

This file is kept for reference only. Do NOT run this server.
"""

# This file is deprecated and not used in the RemoteA2aAgent architecture.
# See data_collector_agent/main.py, severity_triage_agent/main.py,
# and report_generator_agent/main.py for the active A2A servers.
