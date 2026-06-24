"""
skills/create_event.py
Reusable skill: build a structured calendar event payload for Calendar MCP.

ADK Concept: Agent Skills
Prepares a validated event dict that the Scheduler Agent passes to the
Google Calendar MCP `calendar_create_event` tool.
"""

from __future__ import annotations
from datetime import datetime, timedelta, timezone
import logging

logger = logging.getLogger(__name__)


def create_calendar_event(
    title: str,
    start: str,
    duration_minutes: int,
    description: str = "",
    color: str = "blueberry",
) -> dict:
    """
    ADK Skill: Build a validated Calendar event payload.

    Args:
        title:            Event title, e.g. "Focus: Write report"
        start:            ISO start datetime string
        duration_minutes: Length of the event in minutes
        description:      Optional body text
        color:            Google Calendar color name (default "blueberry")

    Returns:
        Dict ready to pass to Calendar MCP create_event.
    """
    if not title.strip():
        raise ValueError("Event title cannot be empty.")
    if duration_minutes < 15:
        raise ValueError("Focus blocks should be at least 15 minutes.")
    if duration_minutes > 480:
        raise ValueError("Focus blocks cannot exceed 8 hours.")

    start_dt = datetime.fromisoformat(start.replace("Z", "+00:00"))
    end_dt   = start_dt + timedelta(minutes=duration_minutes)

    event = {
        "summary":     f"🎯 Focus: {title}",
        "description": description or f"Scheduled by Daily Scheduler Agent — {title}",
        "start":       {"dateTime": start_dt.isoformat(), "timeZone": "UTC"},
        "end":         {"dateTime": end_dt.isoformat(),   "timeZone": "UTC"},
        "colorId":     _color_id(color),
        "reminders":   {"useDefault": False, "overrides": [{"method": "popup", "minutes": 5}]},
    }

    logger.info("Built calendar event: %r (%d min) at %s", title, duration_minutes, start)
    return event


def _color_id(name: str) -> str:
    """Map color names to Google Calendar colorId strings."""
    mapping = {
        "blueberry": "9",
        "grape":     "3",
        "lavender":  "1",
        "sage":      "2",
        "basil":     "10",
        "peacock":   "7",
        "flamingo":  "4",
        "tangerine": "6",
        "banana":    "5",
        "graphite":  "8",
    }
    return mapping.get(name.lower(), "9")


# ── ADK tool descriptor ────────────────────────────────────────────────────────
SKILL_DEFINITION = {
    "name": "create_calendar_event",
    "description": (
        "Builds a validated Google Calendar event payload for a focus block. "
        "Returns the event dict ready to pass to the Calendar MCP create tool."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "title":            {"type": "string",  "description": "Task name for the focus block."},
            "start":            {"type": "string",  "description": "ISO start datetime."},
            "duration_minutes": {"type": "integer", "description": "Block length in minutes."},
            "description":      {"type": "string",  "description": "Optional event body text."},
            "color":            {"type": "string",  "description": "Google Calendar color name."},
        },
        "required": ["title", "start", "duration_minutes"],
    },
    "function": create_calendar_event,
}
