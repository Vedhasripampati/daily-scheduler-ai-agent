import sys
import os
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
load_dotenv()

print("=" * 40)
print("Daily Scheduler Agent - Running!")
print("Concierge Agent - Kaggle Capstone")
print("=" * 40)

# ── Security Check (ADK Concept: Security Features) ────────
from tools.security import validate_input, sanitize_for_log

# ── Get user input ─────────────────────────────────────────
email = input("\nYour email address: ").strip()
safe_log = sanitize_for_log("User: " + email)
print("Session started for: " + safe_log)

print("\nEnter your tasks (press Enter twice when done):")
tasks = []
while True:
    line = input()
    if line == "":
        break
    is_valid, reason = validate_input(line)
    if not is_valid:
        print("Blocked: " + reason)
        continue
    tasks.append(line)

if not tasks:
    print("No tasks entered!")
    sys.exit(1)

# ── AGENT 1: Planner Agent ─────────────────────────────────
print("\n" + "=" * 40)
print("[Planner Agent] Analyzing your tasks...")
print("=" * 40)
time.sleep(1)

from skills.prioritize_tasks import prioritize_tasks

raw_tasks = []
for t in tasks:
    parts = t.lower()
    priority = "high" if "high" in parts else "low" if "low" in parts else "medium"
    mins = 120
    if "1 hour" in parts or "1hour" in parts:
        mins = 60
    elif "90 min" in parts:
        mins = 90
    elif "2 hour" in parts:
        mins = 120
    elif "3 hour" in parts:
        mins = 180
    raw_tasks.append({
        "name": t.split("-")[0].strip(),
        "priority": priority,
        "estimated_minutes": mins
    })

prioritized = prioritize_tasks(raw_tasks)
print("\nPrioritized Task Plan:")
for t in prioritized:
    print("  #" + str(t["rank"]) + " " + t["name"] +
          " | Priority: " + t["priority"].upper() +
          " | Time: " + str(t["estimated_minutes"]) + " mins")

# ── AGENT 2: Scheduler Agent ───────────────────────────────
print("\n" + "=" * 40)
print("[Scheduler Agent] Finding free slots in your calendar...")
print("=" * 40)
time.sleep(1)

from skills.find_free_slots import find_free_slots
from skills.create_event import create_calendar_event
from datetime import date

today = date.today().isoformat()
sample_events = []
slots = find_free_slots(sample_events, today, 60, num_slots=5)

print("\nFree focus slots found today:")
for i, s in enumerate(slots):
    from datetime import datetime, timezone
    start_dt = datetime.fromisoformat(s["start"])
    end_dt   = datetime.fromisoformat(s["end"])
    print("  Slot " + str(i+1) + ": " +
          start_dt.strftime("%I:%M %p") + " - " +
          end_dt.strftime("%I:%M %p") +
          " (" + str(s["duration_minutes"]) + " mins)")

print("\nScheduling focus blocks:")
scheduled = []
slot_index = 0
for task in prioritized:
    if slot_index >= len(slots):
        print("  No slot for: " + task["name"])
        continue
    slot = slots[slot_index]
    event = create_calendar_event(
        title=task["name"],
        start=slot["start"],
        duration_minutes=min(task["estimated_minutes"], slot["duration_minutes"])
    )
    from datetime import datetime
    start_time = datetime.fromisoformat(slot["start"]).strftime("%I:%M %p")
    print("  Booked: " + event["summary"] + " at " + start_time)
    scheduled.append({
        "task_name": task["name"],
        "priority":  task["priority"],
        "start":     slot["start"],
        "end":       slot["end"],
        "duration_minutes": task["estimated_minutes"]
    })
    slot_index += 1

# ── AGENT 3: Notifier Agent ────────────────────────────────
print("\n" + "=" * 40)
print("[Notifier Agent] Preparing your daily briefing...")
print("=" * 40)
time.sleep(1)

from skills.send_email import build_daily_briefing
payload = build_daily_briefing(scheduled, email, today)

print("\nDaily Briefing Email:")
print("-" * 40)
print("To:      " + payload["to"])
print("Subject: " + payload["subject"])
print("-" * 40)
print(payload["body_text"])
print("-" * 40)
print("(Email ready to send via Gmail MCP)")

# ── Final Summary ──────────────────────────────────────────
print("\n" + "=" * 40)
print("Agent completed successfully!")
print("Tasks scheduled:  " + str(len(scheduled)))
print("Briefing ready for: " + email)
print("=" * 40)
print("\nADK Concepts Demonstrated:")
print("  1. Multi-agent system  - Planner + Scheduler + Notifier")
print("  2. Agent skills        - prioritize, find_slots, create_event, email")
print("  3. Security features   - input validation + PII protection")
print("  4. MCP ready           - Calendar + Gmail MCP connections defined")
