import asyncio
import os
import sys
import json

# Reconfigure stdout to prevent UnicodeEncodeError when printing emojis/special characters on Windows
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from google.adk.tools.tool_context import ToolContext
from claims_orchestrator.agent import orchestrate_claim

async def test_flow():
    # Mock tool context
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
    
    ctx = MockContext()
    
    incident = """Incident Details:
    - Incident Type: Major accident, tractor-trailer jackknifed with hazardous material spill
    - Location: Seattle, WA
    - Date and Time: 8:00 PM on 15-05-2025
    - Vehicle VIN: 1FUJU6DR3CL8K1234
    - Driver Name: James Rodriguez
    - Injuries: Other driver reported neck injuries
    - Police Report Number: SEA-9912
    - Tow Required: Yes
    - Vehicle Drivable: No
    """
    
    print("Starting orchestration...")
    try:
        report = await orchestrate_claim(incident, ctx)
        print("Report generated successfully!")
        print(report[:500] + "...")
    except Exception as e:
        print(f"ERROR during orchestration: {e}")
        import traceback
        traceback.print_exc()

def main():
    asyncio.run(test_flow())

if __name__ == "__main__":
    main()

