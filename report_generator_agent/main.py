"""
Report Generator Agent — A2A Microservice Server (Port 8003).

This server wraps the Report Generator agent brain (agents/report_generator.py)
and exposes it as an A2A-compliant service using ADK's to_a2a() utility.

The Orchestrator connects to this server via RemoteA2aAgent, which:
  - Reads the agent card at http://localhost:8003/.well-known/agent.json
  - Sends messages via A2A JSON-RPC protocol
  - Receives structured responses automatically

Start with: python report_generator_agent/main.py
"""

import os
import sys
import uvicorn
from google.adk.a2a.utils.agent_to_a2a import to_a2a
from dotenv import load_dotenv

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

load_dotenv(os.path.join(PROJECT_ROOT, ".env"))

# ──────────────────────────────────────────────────────────────
# Arize Phoenix Tracing Integration
# ──────────────────────────────────────────────────────────────
from telemetry.arize_setup import init_arize_tracing

init_arize_tracing(project_name="report-generator-agent")


from agents.report_generator import fnol_report_generator_agent

# Convert agent to A2A app — automatically serves agent card and handles JSON-RPC
app = to_a2a(fnol_report_generator_agent, port=8003)

def main():
    uvicorn.run(app, host="0.0.0.0", port=8003)

if __name__ == "__main__":
    main()

