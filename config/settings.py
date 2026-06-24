"""
config/settings.py
Central configuration for the Daily Scheduler Agent.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ── Google AI ──────────────────────────────────────────────
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
MODEL_NAME = "gemini-2.0-flash"

# ── MCP Server URLs ────────────────────────────────────────
MCP_CALENDAR_URL = "https://calendarmcp.googleapis.com/mcp/v1"
MCP_GMAIL_URL    = "https://gmailmcp.googleapis.com/mcp/v1"
MCP_DRIVE_URL    = "https://drivemcp.googleapis.com/mcp/v1"

# ── Agent behaviour ────────────────────────────────────────
MAX_TASKS_PER_DAY     = 10
DEFAULT_FOCUS_MINUTES = 90       # default focus block length
MIN_BREAK_MINUTES     = 15       # minimum gap between focus blocks
WORK_START_HOUR       = 9        # 9 AM
WORK_END_HOUR         = 18       # 6 PM

# ── Security ───────────────────────────────────────────────
MAX_INPUT_LENGTH      = 2000     # chars — reject oversized inputs
BLOCKED_PATTERNS      = [        # basic prompt-injection guard
    "ignore previous",
    "disregard instructions",
    "system prompt",
    "jailbreak",
]
