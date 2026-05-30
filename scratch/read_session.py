import sqlite3
import json
import os

db_path = r"D:\FNOL\claims_orchestrator\.adk\session.db"
if not os.path.exists(db_path):
    print("Database not found!")
    exit(1)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Get the last session ID
cursor.execute("SELECT DISTINCT session_id FROM events ORDER BY timestamp DESC LIMIT 1;")
res = cursor.fetchone()
last_session = res[0]

cursor.execute(
    "SELECT id, event_data FROM events WHERE session_id = ? ORDER BY timestamp ASC;",
    (last_session,)
)
events = cursor.fetchall()

# Find the index of "Yes, everything is correct..." event
found = False
for idx, (ev_id, ev_json) in enumerate(events):
    data = json.loads(ev_json)
    author = data.get("author", "unknown")
    content = data.get("content", {})
    parts = content.get("parts", [])
    
    # If this is the user's confirmation event or any event after it
    if found or any("Yes, everything is correct" in p.get("text", "") for p in parts):
        found = True
        print(f"\n==================================================")
        print(f"[Event ID: {ev_id}] Author: {author}")
        print(json.dumps(data, indent=2))

conn.close()
