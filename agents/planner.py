"""
agents/planner.py
Planner Agent — breaks user input into a prioritized task list.

ADK Concept: Multi-agent systems
This is a sub-agent called by the Orchestrator.
It owns the `prioritize_tasks` skill.
"""

from __future__ import annotations
import logging
from google.adk.agents import LlmAgent
from google.adk.tools import FunctionTool

from config.settings import MODEL_NAME
from skills.prioritize_tasks import prioritize_tasks, SKILL_DEFINITION

logger = logging.getLogger(__name__)

PLANNER_INSTRUCTION = """
You are the Planner Agent inside a personal scheduling assistant.

Your job:
1. Parse the user's raw task list (they may write it informally).
2. Identify each task's name, estimated duration, priority (high/medium/low), and deadline if mentioned.
3. Call the `prioritize_tasks` tool with the structured task list.
4. Return the ranked task list to the Orchestrator in JSON.

Rules:
- If no priority is stated, default to "medium".
- If no duration is stated, default to 60 minutes.
- Never add tasks the user didn't mention.
- Never modify task names — keep the user's own words.
- Output ONLY valid JSON — no markdown fences, no extra commentary.

Output schema:
{
  "prioritized_tasks": [
    {
      "rank": 1,
      "name": "...",
      "priority": "high|medium|low",
      "estimated_minutes": 90,
      "deadline": "YYYY-MM-DD or empty string",
      "tags": []
    }
  ]
}
"""


def build_planner_agent() -> LlmAgent:
    """Construct and return the configured Planner Agent."""
    prioritize_tool = FunctionTool(
        func=SKILL_DEFINITION["function"],
    )

    agent = LlmAgent(
        name="planner_agent",
        model=MODEL_NAME,
        instruction=PLANNER_INSTRUCTION,
        tools=[prioritize_tool],
        output_key="prioritized_tasks",
    )

    logger.info("Planner Agent initialized.")
    return agent
