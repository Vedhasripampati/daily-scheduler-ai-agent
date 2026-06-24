"""
skills/prioritize_tasks.py
Reusable skill: rank a list of tasks by urgency × importance.

ADK Concept: Agent Skills
This skill is callable by any agent in the system via the ADK
tool-registration mechanism.  It is stateless and side-effect-free
so it can be safely reused across agents.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Literal
import logging

logger = logging.getLogger(__name__)

Priority = Literal["high", "medium", "low"]
PRIORITY_WEIGHT = {"high": 3, "medium": 2, "low": 1}


@dataclass
class Task:
    name: str
    priority: Priority = "medium"
    estimated_minutes: int = 60
    deadline: str = ""          # ISO date string, empty = no deadline
    tags: list[str] = field(default_factory=list)

    @property
    def weight(self) -> int:
        """Numeric sort key — higher = schedule sooner."""
        base = PRIORITY_WEIGHT.get(self.priority, 1)
        deadline_bonus = 2 if self.deadline else 0
        return base + deadline_bonus


def prioritize_tasks(tasks: list[dict]) -> list[dict]:
    """
    ADK Skill: sort tasks by priority weight descending.

    Args:
        tasks: list of task dicts with keys:
               name, priority, estimated_minutes, deadline (optional), tags (optional)

    Returns:
        Sorted list of task dicts, highest priority first,
        each annotated with a `rank` field.
    """
    if not tasks:
        return []

    parsed: list[Task] = []
    for raw in tasks:
        try:
            parsed.append(Task(
                name=str(raw.get("name", "Untitled")),
                priority=raw.get("priority", "medium"),
                estimated_minutes=int(raw.get("estimated_minutes", 60)),
                deadline=raw.get("deadline", ""),
                tags=raw.get("tags", []),
            ))
        except (TypeError, ValueError) as exc:
            logger.warning("Skipping malformed task %r: %s", raw, exc)

    sorted_tasks = sorted(parsed, key=lambda t: t.weight, reverse=True)

    return [
        {
            "rank": idx + 1,
            "name": t.name,
            "priority": t.priority,
            "estimated_minutes": t.estimated_minutes,
            "deadline": t.deadline,
            "tags": t.tags,
            "weight": t.weight,
        }
        for idx, t in enumerate(sorted_tasks)
    ]


# ── ADK tool descriptor ────────────────────────────────────────────────────────
SKILL_DEFINITION = {
    "name": "prioritize_tasks",
    "description": (
        "Ranks a list of user tasks by urgency and importance. "
        "Returns the same tasks sorted from highest to lowest priority, "
        "each annotated with a numeric rank."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "tasks": {
                "type": "array",
                "description": "List of task objects to prioritize.",
                "items": {
                    "type": "object",
                    "properties": {
                        "name":               {"type": "string"},
                        "priority":           {"type": "string", "enum": ["high", "medium", "low"]},
                        "estimated_minutes":  {"type": "integer"},
                        "deadline":           {"type": "string"},
                        "tags":               {"type": "array", "items": {"type": "string"}},
                    },
                    "required": ["name"],
                },
            }
        },
        "required": ["tasks"],
    },
    "function": prioritize_tasks,
}
