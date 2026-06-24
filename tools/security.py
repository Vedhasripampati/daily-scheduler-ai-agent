"""
tools/security.py
Input validation and PII guardrails.

ADK Concept: Security Features
- Validates all user input before passing to agents
- Strips PII from logs
- Guards against prompt injection
"""

import re
import logging
from config.settings import MAX_INPUT_LENGTH, BLOCKED_PATTERNS

logger = logging.getLogger(__name__)

# Patterns that look like personal data we should never log
_PII_PATTERNS = [
    (re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}"), "[EMAIL]"),
    (re.compile(r"\b\d{10,}\b"),                                          "[PHONE]"),
    (re.compile(r"\b\d{4}[\s\-]?\d{4}[\s\-]?\d{4}[\s\-]?\d{4}\b"),      "[CARD]"),
]


def validate_input(user_input: str) -> tuple[bool, str]:
    """
    Validate raw user input before it reaches any agent.

    Returns:
        (is_valid, reason)  — reason is empty string when valid.
    """
    if not isinstance(user_input, str):
        return False, "Input must be a string."

    stripped = user_input.strip()

    if not stripped:
        return False, "Input cannot be empty."

    if len(stripped) > MAX_INPUT_LENGTH:
        return False, (
            f"Input too long ({len(stripped)} chars). "
            f"Please keep it under {MAX_INPUT_LENGTH} characters."
        )

    lowered = stripped.lower()
    for pattern in BLOCKED_PATTERNS:
        if pattern in lowered:
            logger.warning("Blocked prompt injection attempt: %r", pattern)
            return False, "Input contains disallowed content."

    return True, ""


def sanitize_for_log(text: str) -> str:
    """
    Replace recognisable PII with placeholders before logging.
    Keeps the structure readable while protecting sensitive data.
    """
    for pattern, replacement in _PII_PATTERNS:
        text = pattern.sub(replacement, text)
    return text


def safe_log(logger_instance: logging.Logger, level: str, message: str, *args) -> None:
    """
    Convenience wrapper that sanitizes all string args before logging.
    """
    sanitized_args = tuple(
        sanitize_for_log(a) if isinstance(a, str) else a for a in args
    )
    getattr(logger_instance, level)(message, *sanitized_args)
