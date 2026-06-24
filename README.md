# Daily Study/Work Scheduler — Concierge Agent
### Kaggle Capstone: 5-Day AI Agents Intensive Vibe Coding Course with Google

A multi-agent personal scheduler that reads your Google Calendar, understands your tasks, finds optimal focus slots, and sends you a daily briefing via Gmail — all powered by Google's Agent Development Kit (ADK).

---

## ADK Concepts Demonstrated (3+ required)

| # | Concept | Where Used |
|---|---------|-----------|
| 1 | **Multi-agent systems** | Orchestrator → Planner → Scheduler → Notifier agents |
| 2 | **MCP servers** | Google Calendar MCP + Gmail MCP for real data |
| 3 | **Agent skills** | Reusable skills: `find_free_slots`, `prioritize_tasks`, `create_calendar_event`, `send_summary_email` |
| 4 | **Security features** | PII guardrails, input validation, no data leaving user scope |

---

## Architecture

```
User Input (tasks + priorities)
        │
        ▼
┌─────────────────────┐
│  Orchestrator Agent │  ← coordinates all sub-agents
└──────────┬──────────┘
           │
    ┌──────┴──────┐──────────────┐
    ▼             ▼              ▼
┌────────┐  ┌──────────┐  ┌──────────┐
│Planner │  │Scheduler │  │Notifier  │
│Agent   │  │Agent     │  │Agent     │
└────────┘  └──────────┘  └──────────┘
    │             │              │
    ▼             ▼              ▼
prioritize   Calendar MCP   Gmail MCP
_tasks       find_free_     send_summary
skill        slots skill    _email skill
```

---

## Project Structure

```
daily_scheduler_agent/
├── README.md
├── requirements.txt
├── config/
│   └── settings.py          # API keys, config constants
├── agents/
│   ├── orchestrator.py      # Root agent — coordinates everything
│   ├── planner.py           # Breaks tasks into prioritized plan
│   ├── scheduler.py         # Finds calendar slots, books them
│   └── notifier.py          # Sends daily briefing via Gmail
├── skills/
│   ├── prioritize_tasks.py  # Task prioritization skill
│   ├── find_free_slots.py   # Calendar analysis skill
│   ├── create_event.py      # Calendar booking skill
│   └── send_email.py        # Gmail summary skill
├── tools/
│   └── security.py          # Input validation + PII guardrails
├── tests/
│   └── test_agents.py       # Unit tests for each agent
└── notebooks/
    └── capstone_demo.ipynb  # Kaggle submission notebook
```

---

## Quick Start

```bash
pip install -r requirements.txt
export GOOGLE_API_KEY="your_key_here"
python -m agents.orchestrator
```

---

## Demo Flow

1. User provides: task list + priorities + working hours
2. Planner Agent: ranks tasks by urgency/importance
3. Scheduler Agent: reads Google Calendar → finds free slots → books focus blocks
4. Notifier Agent: sends a clean daily briefing email via Gmail

---

## Security Features

- All user data stays within the user's own Google account scope
- Input validation rejects malicious prompts before agent processing
- PII is never logged or stored between sessions
- OAuth 2.0 scoped to minimum required permissions only
