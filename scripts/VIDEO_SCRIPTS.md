# Video Scripts — Kaggle Capstone Submission

Two videos required: Antigravity demo + Deployability demo.
Aim for 2–4 minutes each. Record screen + voice narration.

---

## Video 1: Antigravity Demo
**Deliverable:** Antigravity (Video)
**What to show:** Multi-agent system running inside Antigravity 2.0

### Script

**[0:00 – 0:20] Open with Antigravity 2.0 dashboard**
> "This is my Concierge Agent — a daily study and work scheduler — built with Google's Agent Development Kit and running inside Antigravity 2.0."

Show: Antigravity 2.0 desktop app open, project visible in the sidebar.

---

**[0:20 – 0:50] Show the multi-agent architecture**
> "The system uses four agents coordinated by an Orchestrator. The Planner Agent prioritizes your tasks, the Scheduler Agent reads your Google Calendar via MCP and finds free focus slots, and the Notifier Agent sends a daily briefing to your Gmail."

Show: Open `agents/orchestrator.py` in the IDE. Scroll through the `AgentTool` registrations showing planner, scheduler, notifier wired up.

---

**[0:50 – 1:30] Run the agent live**
> "Let me run it now. I'll give it three tasks for today."

Show:
1. Open the Antigravity 2.0 terminal panel
2. Type: `python -m agents.orchestrator`
3. Enter your email when prompted
4. Enter tasks:
   ```
   Write capstone notebook - high priority - 2 hours
   Record demo video - high priority - 1 hour
   Test all agents - medium - 90 mins
   ```
5. Press Enter twice

> "Watch how the Orchestrator delegates — first to the Planner Agent to prioritize, then to the Scheduler Agent to check my calendar..."

---

**[1:30 – 2:00] Show MCP connections active**
> "The Scheduler Agent is calling Google Calendar via MCP right now — reading my real calendar events to find free time."

Show: In Antigravity 2.0 → Integrations panel → show Calendar MCP and Gmail MCP listed as connected with green status.

---

**[2:00 – 2:40] Show the result**
> "The agent found free slots, booked three focus blocks on my calendar, and sent me a briefing email — all autonomously."

Show:
1. Terminal output showing scheduled tasks
2. Open Google Calendar — show the three new "Focus:" events booked
3. Open Gmail — show the daily briefing email arrived

---

**[2:40 – 3:00] Close**
> "This demonstrates a multi-agent system, MCP server integration, agent skills, and security features — all running in Antigravity 2.0."

---

## Video 2: Deployability Demo
**Deliverable:** Deployability (Video)
**What to show:** Agent can be deployed and run independently of the IDE

### Script

**[0:00 – 0:20] Context**
> "Now I'll show this agent is deployable — it can run as a scheduled background task, not just interactively from the IDE."

---

**[0:20 – 1:00] Show scheduled task in Antigravity 2.0**
> "Antigravity 2.0 supports scheduled tasks with cron-style scheduling. I've set my scheduler agent to run every morning at 8 AM automatically."

Show:
1. Antigravity 2.0 → Scheduled Tasks panel
2. Create new scheduled task:
   - Command: `python -m agents.orchestrator`
   - Schedule: `0 8 * * *` (every day 8 AM)
   - Label: "Daily focus planner"
3. Show the task saved and active

> "This means the agent wakes up every morning, reads my calendar, and sends me a briefing — without me doing anything."

---

**[1:00 – 1:40] Show CLI deployment**
> "I can also run the agent from Antigravity CLI — no IDE needed."

Show terminal:
```bash
antigravity run agents.orchestrator --scheduled --time 08:00
```

> "The Antigravity CLI is the replacement for Gemini CLI, optimized for agentic workflows."

---

**[1:40 – 2:20] Show Firebase / Cloud export (optional but strong)**
> "For production deployment, Antigravity integrates directly with Firebase."

Show:
1. Antigravity 2.0 → File → Export to Firebase
2. Show project appearing in Firebase console
3. Show the agent deployed as a Cloud Function

---

**[2:20 – 2:40] Final summary**
> "Whether run on a schedule in Antigravity, via CLI, or deployed to Google Cloud — this agent is production-ready and fully deployable."

---

## Recording tips

- Use OBS Studio or QuickTime for screen recording
- Keep resolution at 1080p minimum
- Speak slowly — judges will watch at 1x speed
- Don't rush the terminal — let output print visibly
- Upload to YouTube (unlisted) and paste the link in your Kaggle notebook
