# 🚛 Auto Fleet Claims FNOL & Triage Agent

A conversational multi-agent AI system for First Notice of Loss (FNOL) intake and claims triage for commercial auto fleet insurers. Built with **Google ADK**, **Gemini 2.5 Flash**, and **A2A Protocol**.

## 🏗️ Architecture

```
Adjuster (chat) → Claims Orchestrator (Gemini 2.5 Flash)
                       │
                       ├─ 1. Incident Data Collector (Gemini 2.5 Flash) — ReAct
                       │      └─ VIN lookup, police report, weather, driver history
                       │
                       ├─ 2. Severity & Triage Agent (Gemini 2.5 Flash) — CoT
                       │      └─ 4 parallel assessments + reserves + handler routing
                       │
                       └─ 3. FNOL Report Generator (Gemini 2.5 Flash) — Few-Shot
                              └─ Markdown + JSON reports
```

## ⚡ Quick Start

```bash
# 1. Clone and setup
cd auto-fleet-claims-fnol
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt

# 2. Configure API key
# Edit .env and add your Gemini API key:
# GOOGLE_API_KEY=AIza...

# 3. Verify setup
python main.py verify

# 4. Run the demo
adk web . --port 8000
# Open http://localhost:8000
```

## 🧪 Testing Individual Agents

Google ADK's web interface supports loading multiple agents simultaneously from a single root directory. 

To test any sub-agent individually:
1. Run a single server: `adk web . --port 8000`
2. Open `http://localhost:8000`
3. Click the **Agent Dropdown** in the top-left corner (it will say `claims_orchestrator` by default).
4. Select `data_collector`, `severity_triage`, or `report_generator` to test them in isolation!
## 📡 A2A Server

```bash
python a2a/a2a_server.py                           # Starts on port 8002
curl http://localhost:8002/.well-known/agent.json   # Agent card discovery
```

## 📋 Demo Scenarios

**Junior Adjuster (Maria):** "Hi! I'm fairly new — about a year."
- Parking lot incident, Ford Transit 250, VIN: 1FTFW1ET5DFC10235
- Expected: MINOR severity, ~$3,500 reserve, Standard Claims Team

**Senior Adjuster (Tom):** "Multi-vehicle on I-94. Our KW T680."
- Highway pileup, Kenworth T680, VIN: 1XKYD49X1MJ442891
- Expected: MAJOR severity, ~$350K reserve, Complex Claims — Litigation Unit

## 📁 Project Structure

```
├── agents/                     # 4 ADK agents
│   ├── claims_orchestrator.py  # Root agent (Gemini 2.5 Flash)
│   ├── data_collector.py       # ReAct data gathering (Gemini 2.5 Flash)
│   ├── severity_triage.py      # CoT severity assessment (Gemini 2.5 Flash)
│   └── report_generator.py     # Few-shot reports (Gemini 2.5 Flash)
├── prompt_manager/             # Versioned prompt template system
│   ├── manager.py              # PromptManager class
│   └── templates/              # Templates for all 4 agents
├── mock_apis/                  # Simulated external APIs
├── user_profile/               # JSON-based adjuster profiling
├── a2a/                        # A2A protocol agent cards + server
├── telemetry/                  # Arize + OpenTelemetry tracing
├── data/                       # Mock incidents + user profiles
├── main.py                     # Verification + batch processing
└── requirements.txt
```

## 🔧 Tech Stack

| Component | Technology |
|-----------|-----------|
| Agent Framework | Google ADK (google-adk) |
| LLM (Complex) | Gemini 2.5 Flash |
| LLM (Fast) | Gemini 2.5 Flash |
| Agent Protocol | A2A SDK |
| Monitoring | Arize + OpenTelemetry |
| Validation | Pydantic |
| UI | ADK Web (built-in) |
