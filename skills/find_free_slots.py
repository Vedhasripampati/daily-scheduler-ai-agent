"""
skills/find_free_slots.py
Reusable skill: given a list of calendar events, find free focus windows.

ADK Concept: Agent Skills
Works with data fetched by the Scheduler Agent via Google Calendar MCP.
Stateless — safe to call from any agent.
"""

from __future__ import annotations
from datetime import datetime, timedelta, timezone
from typing import Any
import logging

from config.settings import WORK_START_HOUR, WORK_END_HOUR, MIN_BREAK_MINUTES

logger = logging.getLogger(__name__)


def _to_dt(value: str | datetime) -> datetime:
    """Parse ISO string or return datetime as-is, always timezone-aware."""
    if isinstance(value, datetime):
        if value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return dt


def find_free_slots(
    events: list[dict[str, Any]],
    date: str,
    needed_minutes: int,
    num_slots: int = 3,
) -> list[dict[str, str]]:
    """
    ADK Skill: find available focus windows in a working day.

    Args:
        events:         List of calendar event dicts, each with 'start' and 'end'
                        as ISO datetime strings.
        date:           Target date as 'YYYY-MM-DD'.
        needed_minutes: Minimum length of each focus slot (minutes).
        num_slots:      How many slot suggestions to return.

    Returns:
        List of dicts: [{"start": <ISO>, "end": <ISO>, "duration_minutes": int}]
    """
    try:
        target = datetime.fromisoformat(date).replace(tzinfo=timezone.utc)
    except ValueError:
        logger.error("Invalid date format: %s", date)
        return []

    work_start = target.replace(hour=WORK_START_HOUR, minute=0, second=0, microsecond=0)
    work_end   = target.replace(hour=WORK_END_HOUR,   minute=0, second=0, microsecond=0)
    min_gap    = timedelta(minutes=MIN_BREAK_MINUTES)
    needed     = timedelta(minutes=needed_minutes)

    # Collect and sort busy windows for today only
    busy: list[tuple[datetime, datetime]] = []
    for ev in events:
        try:
            s = _to_dt(ev["start"])
            e = _to_dt(ev["end"])
        except (KeyError, ValueError):
            continue
        if s.date() == target.date():
            busy.append((s, e))

    busy.sort(key=lambda x: x[0])

    # Walk the working day and collect gaps
    free_slots: list[dict[str, str]] = []
    cursor = work_start

    for event_start, event_end in busy:
        gap_end = event_start - min_gap
        if gap_end - cursor >= needed:
            free_slots.append({
                "start":            cursor.isoformat(),
                "end":              gap_end.isoformat(),
                "duration_minutes": int((gap_end - cursor).total_seconds() / 60),
            })
        cursor = max(cursor, event_end + min_gap)
        if len(free_slots) >= num_slots:
            break

    # Remaining time after last event
    if len(free_slots) < num_slots and work_end - cursor >= needed:
        free_slots.append({
            "start":            cursor.isoformat(),
            "end":              work_end.isoformat(),
            "duration_minutes": int((work_end - cursor).total_seconds() / 60),
        })

    logger.info("Found %d free slot(s) on %s", len(free_slots), date)
    return free_slots[:num_slots]


# ── ADK tool descriptor ────────────────────────────────────────────────────────
SKILL_DEFINITION = {
    "name": "find_free_slots",
    "description": (
        "Analyses a list of Google Calendar events for a given day and returns "
        "available focus windows of at least `needed_minutes` duration, "
        "respecting work-hours boundaries and break gaps."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "events": {
                "type": "array",
                "description": "Calendar events with 'start' and 'end' ISO strings.",
            },
            "date": {
                "type": "string",
                "description": "Target date in YYYY-MM-DD format.",
            },
            "needed_minutes": {
                "type": "integer",
                "description": "Minimum focus-slot length in minutes.",
            },
            "num_slots": {
                "type": "integer",
                "description": "Maximum number of slots to return (default 3).",
            },
        },
        "required": ["events", "date", "needed_minutes"],
    },
    "function": find_free_slots,
}
