"""
agents/scheduler.py
Scheduler Agent — reads Google Calendar via MCP, finds free slots,
and books focus blocks.

ADK Concepts:
  - Multi-agent systems  (sub-agent of Orchestrator)
  - MCP servers          (Google Calendar MCP)
  - Agent skills         (find_free_slots, create_calendar_event)
"""

from __future__ import annotations
import logging
from google.adk.agents import LlmAgent
from google.adk.tools import FunctionTool, MCPToolset
from google.adk.tools.mcp_tool.mcp_toolset import SseConnectionParams

from config.settings import MODEL_NAME, MCP_CALENDAR_URL
from skills.find_free_slots import find_free_slots, SKILL_DEFINITION as SLOTS_DEF
from skills.create_event    import create_calendar_event, SKILL_DEFINITION as EVENT_DEF

logger = logging.getLogger(__name__)

SCHEDULER_INSTRUCTION = """
You are the Scheduler Agent inside a personal scheduling assistant.

You have access to:
  - Google Calendar MCP tools (to read events and create focus blocks)
  - `find_free_slots`       skill (to compute available windows)
  - `create_calendar_event` skill (to build validated event payloads)

Your job, given a prioritized task list and a target date:
1. Call `calendar_list_events` (Calendar MCP) to fetch today's existing events.
2. Call `find_free_slots` to identify free windows long enough for each task.
3. For each task (in priority order), assign it to the best available slot.
4. Call `create_calendar_event` to build the event payload.
5. Call `calendar_create_event` (Calendar MCP) to actually book the block.
6. Return a JSON summary of what was scheduled.

Rules:
- Schedule highest-priority tasks first.
- Never double-book a slot — mark each slot as used after assigning it.
- If not enough free slots exist, schedule what you can and note the rest as "unscheduled".
- Keep focus blocks contiguous — don't split one task across two slots.
- Output ONLY valid JSON.

Output schema:
{
  "scheduled": [
    {
      "task_name": "...",
      "priority": "high",
      "start": "<ISO datetime>",
      "end":   "<ISO datetime>",
      "duration_minutes": 90,
      "calendar_event_id": "..."
    }
  ],
  "unscheduled": ["task name", ...]
}
"""


def build_scheduler_agent() -> LlmAgent:
    """Construct and return the configured Scheduler Agent."""
    # Native Python skills
    slots_tool = FunctionTool(
        func=SLOTS_DEF["function"],
    )
    event_tool = FunctionTool(
        func=EVENT_DEF["function"],
    )

    # Google Calendar MCP — provides calendar_list_events, calendar_create_event, etc.
    calendar_mcp = MCPToolset(
        connection_params=SseConnectionParams(url=MCP_CALENDAR_URL),
        tool_filter=["calendar_list_events", "calendar_create_event"],
    )

    agent = LlmAgent(
        name="scheduler_agent",
        model=MODEL_NAME,
        instruction=SCHEDULER_INSTRUCTION,
        tools=[slots_tool, event_tool, calendar_mcp],
        output_key="schedule",
    )

    logger.info("Scheduler Agent initialized with Calendar MCP.")
    return agent
