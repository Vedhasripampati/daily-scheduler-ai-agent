"""
agents/orchestrator.py
Orchestrator Agent — root agent that coordinates Planner, Scheduler, Notifier.

ADK Concept: Multi-agent systems
This is the entry point. It delegates to sub-agents via AgentTool,
passing state between them through the ADK session context.

Run:
    python -m agents.orchestrator
"""

from __future__ import annotations
import asyncio
import json
import logging
from datetime import date

from google.adk.agents import LlmAgent
from google.adk.tools import AgentTool
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai.types import Content, Part

from config.settings import MODEL_NAME, GOOGLE_API_KEY
from agents.planner   import build_planner_agent
from agents.scheduler import build_scheduler_agent
from agents.notifier  import build_notifier_agent
from tools.security   import validate_input, safe_log

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(name)s | %(message)s")
logger = logging.getLogger(__name__)

ORCHESTRATOR_INSTRUCTION = f"""
You are a friendly personal scheduling concierge called "Aria".

Today's date is {{today}}.

You coordinate three specialist agents:
  1. planner_agent   — turns a raw task list into a prioritized plan
  2. scheduler_agent — reads Google Calendar and books focus blocks
  3. notifier_agent  — sends a daily briefing email via Gmail

Your workflow for each user request:
  Step 1 → Call planner_agent with the user's task list.
  Step 2 → Call scheduler_agent with the prioritized tasks and today's date.
  Step 3 → Call notifier_agent with the finalized schedule and the user's email.
  Step 4 → Report back to the user: what was scheduled, any gaps, and confirm the email was sent.

Tone: warm, concise, professional. Use plain language — no jargon.
Always confirm the final schedule clearly before finishing.

If the user asks anything outside scheduling (politics, code help, etc.),
politely redirect: "I'm Aria, your scheduling assistant — I can only help with your daily plan."
"""


def build_orchestrator() -> LlmAgent:
    """Build the root Orchestrator Agent with all sub-agents wired in."""
    planner   = build_planner_agent()
    scheduler = build_scheduler_agent()
    notifier  = build_notifier_agent()

    # Wrap each sub-agent as a callable tool for the orchestrator
    planner_tool   = AgentTool(agent=planner)
    scheduler_tool = AgentTool(agent=scheduler)
    notifier_tool  = AgentTool(agent=notifier)

    instruction = ORCHESTRATOR_INSTRUCTION.replace("{today}", str(date.today()))

    orchestrator = LlmAgent(
        name="orchestrator_agent",
        model=MODEL_NAME,
        instruction=instruction,
        tools=[planner_tool, scheduler_tool, notifier_tool],
    )

    logger.info("Orchestrator initialized with 3 sub-agents.")
    return orchestrator


async def run_agent(user_message: str, user_email: str) -> str:
    """
    Run a full scheduling session.

    Args:
        user_message: The user's raw task list + any preferences.
        user_email:   Where to send the daily briefing.

    Returns:
        The agent's final reply as a string.
    """
    # Security: validate before anything touches an agent
    is_valid, reason = validate_input(user_message)
    if not is_valid:
        return f"Sorry, I couldn't process that request: {reason}"

    safe_log(logger, "info", "New scheduling request from %s", user_email)

    session_service = InMemorySessionService()
    session = await session_service.create_session(
        app_name="daily_scheduler",
        user_id=user_email,
    )

    orchestrator = build_orchestrator()
    runner = Runner(
        agent=orchestrator,
        app_name="daily_scheduler",
        session_service=session_service,
    )

    # Include user email in the message so sub-agents can use it
    full_message = (
        f"{user_message}\n\n"
        f"[System context — do not repeat to user]\n"
        f"user_email: {user_email}\n"
        f"target_date: {date.today().isoformat()}"
    )

    content = Content(role="user", parts=[Part(text=full_message)])
    final_reply = ""

    async for event in runner.run_async(
        user_id=user_email,
        session_id=session.id,
        new_message=content,
    ):
        if event.is_final_response() and event.content and event.content.parts:
            final_reply = event.content.parts[0].text

    return final_reply or "Something went wrong — no response from the agent."


# ── CLI entry point ────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("Daily Scheduler Agent — Concierge Mode")
    print("=" * 40)
    email = input("Your email address: ").strip()
    print("\nEnter your tasks for today (press Enter twice when done):")

    lines = []
    while True:
        line = input()
        if line == "":
            break
        lines.append(line)

    task_input = "\n".join(lines)
    if not task_input.strip():
        print("No tasks provided. Exiting.")
    else:
        reply = asyncio.run(run_agent(task_input, email))
        print("\n" + "=" * 40)
        print(reply)
