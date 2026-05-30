import asyncio
import os
import sys
import json
import traceback

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Mock ToolContext
class MockPluginManager:
    def __init__(self):
        self.plugins = []

class MockInvocationContext:
    def __init__(self):
        self.app_name = "claims_orchestrator"
        from google.adk.auth.credential_service.in_memory_credential_service import InMemoryCredentialService
        self.credential_service = InMemoryCredentialService()
        self.plugin_manager = MockPluginManager()
        self.user_id = "adjuster_001"

class MockState(dict):
    def to_dict(self):
        return dict(self)
    def update(self, other):
        super().update(other)

class MockContext:
    def __init__(self):
        self.state = MockState({"user_id": "adjuster_001", "adjuster_level": "JUNIOR"})
        self._invocation_context = MockInvocationContext()
        self.actions = type('Actions', (), {'skip_summarization': False})()

async def run_diagnose():
    from claims_orchestrator.agent import orchestrate_claim
    ctx = MockContext()
    
    incident = """Incident Details:
    - Incident Type: Parking lot backing incident
    - Location: 4100 Industrial Parkway, Seattle, WA (Primary Logistics Depot)
    - Date and Time: May 29th, around 3:30 PM
    - Vehicle VIN: 1FTFW1ET5DFC10235
    - Driver Name: John Doe
    - Injuries: None
    - Police Report Number: None
    - Tow Required: No
    - Vehicle Drivable: Yes
    """
    
    print("Running orchestrate_claim...")
    try:
        report = await orchestrate_claim(incident, ctx)
        print("Success! Report generated:\n", report)
    except Exception as e:
        print("\n!!! ERROR CAUGHT DURING RUNNING orchestrate_claim !!!")
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(run_diagnose())
