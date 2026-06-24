"""
agents/notifier.py
Notifier Agent — composes and sends the daily briefing email via Gmail MCP.

ADK Concepts:
  - Multi-agent systems (sub-agent of Orchestrator)
  - MCP servers         (Gmail MCP)
  - Agent skills        (build_daily_briefing)
"""

from __future__ import annotations
import logging
from google.adk.agents import LlmAgent
from google.adk.tools import FunctionTool, MCPToolset
from google.adk.tools.mcp_tool.mcp_toolset import SseConnectionParams

from config.settings import MODEL_NAME, MCP_GMAIL_URL
from skills.send_email import build_daily_briefing, SKILL_DEFINITION as EMAIL_DEF

logger = logging.getLogger(__name__)

NOTIFIER_INSTRUCTION = """
You are the Notifier Agent inside a personal scheduling assistant.

You have access to:
  - `build_daily_briefing` skill (composes the HTML email payload)
  - Gmail MCP tools             (to actually send the email)

Your job, given a finalized schedule and the user's email address:
1. Call `build_daily_briefing` with the scheduled task list, recipient email, and date.
2. Call `gmail_send_email` (Gmail MCP) with the returned payload.
3. Confirm success and return a brief status report in JSON.

Rules:
- Never send the email without first building it through `build_daily_briefing`.
- If sending fails, report the error — do not retry more than once.
- Do not include raw calendar event IDs in the email body.
- Output ONLY valid JSON.

Output schema:
{
  "status":    "sent | failed",
  "to":        "user@example.com",
  "subject":   "...",
  "error":     "empty string if sent successfully"
}
"""


def build_notifier_agent() -> LlmAgent:
    """Construct and return the configured Notifier Agent."""
    email_tool = FunctionTool(
        func=EMAIL_DEF["function"],
    )

    gmail_mcp = MCPToolset(
        connection_params=SseConnectionParams(url=MCP_GMAIL_URL),
        tool_filter=["gmail_send_email"],
    )

    agent = LlmAgent(
        name="notifier_agent",
        model=MODEL_NAME,
        instruction=NOTIFIER_INSTRUCTION,
        tools=[email_tool, gmail_mcp],
        output_key="notification_status",
    )

    logger.info("Notifier Agent initialized with Gmail MCP.")
    return agent
