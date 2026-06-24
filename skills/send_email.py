"""
skills/send_email.py
Reusable skill: compose a daily briefing email for Gmail MCP.

ADK Concept: Agent Skills
Generates a clean HTML email from the finalized schedule.
The Notifier Agent calls this skill then passes the payload to Gmail MCP.
"""

from __future__ import annotations
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


def build_daily_briefing(
    scheduled_tasks: list[dict],
    recipient_email: str,
    date: str,
) -> dict:
    """
    ADK Skill: Build a daily briefing email payload.

    Args:
        scheduled_tasks:  List of dicts with keys: task_name, start, end, priority
        recipient_email:  Destination email address
        date:             Date string for the subject line (YYYY-MM-DD)

    Returns:
        Dict with 'to', 'subject', 'body_html', 'body_text'
        ready to pass to Gmail MCP send_email tool.
    """
    if not scheduled_tasks:
        raise ValueError("No tasks to include in briefing — nothing to send.")

    try:
        display_date = datetime.fromisoformat(date).strftime("%A, %d %B %Y")
    except ValueError:
        display_date = date

    total_mins = sum(t.get("duration_minutes", 60) for t in scheduled_tasks)
    total_hrs  = total_mins / 60

    rows_html = ""
    rows_text = ""
    for i, t in enumerate(scheduled_tasks, 1):
        start_label = _fmt_time(t.get("start", ""))
        end_label   = _fmt_time(t.get("end", ""))
        priority    = t.get("priority", "medium").capitalize()
        badge_color = {"High": "#A32D2D", "Medium": "#854F0B", "Low": "#3B6D11"}.get(priority, "#444")
        name        = t.get("task_name", f"Task {i}")

        rows_html += f"""
        <tr>
          <td style="padding:10px 8px;border-bottom:1px solid #eee;font-size:13px;color:#555;">{i}</td>
          <td style="padding:10px 8px;border-bottom:1px solid #eee;font-size:14px;font-weight:500;">{name}</td>
          <td style="padding:10px 8px;border-bottom:1px solid #eee;font-size:13px;">{start_label} – {end_label}</td>
          <td style="padding:10px 8px;border-bottom:1px solid #eee;">
            <span style="background:{badge_color}18;color:{badge_color};padding:2px 8px;border-radius:99px;font-size:11px;font-weight:500;">{priority}</span>
          </td>
        </tr>"""

        rows_text += f"  {i}. {name} | {start_label}–{end_label} | {priority}\n"

    html_body = f"""
<!DOCTYPE html>
<html><head><meta charset="utf-8"></head>
<body style="margin:0;padding:0;background:#f8f8f6;font-family:system-ui,-apple-system,sans-serif;">
  <table width="100%" cellpadding="0" cellspacing="0"><tr><td align="center" style="padding:32px 16px;">
    <table width="580" cellpadding="0" cellspacing="0" style="background:#fff;border-radius:12px;border:1px solid #e8e8e4;">

      <tr><td style="padding:28px 32px 20px;border-bottom:1px solid #eee;">
        <p style="margin:0;font-size:11px;font-weight:500;letter-spacing:.06em;text-transform:uppercase;color:#888;">Daily Scheduler Agent</p>
        <h1 style="margin:8px 0 4px;font-size:22px;font-weight:500;color:#1a1a1a;">Your focus plan</h1>
        <p style="margin:0;font-size:14px;color:#666;">{display_date}</p>
      </td></tr>

      <tr><td style="padding:20px 32px;">
        <table width="100%" cellpadding="0" cellspacing="0">
          <tr style="background:#f8f8f6;">
            <th style="padding:8px;text-align:left;font-size:11px;font-weight:500;color:#888;text-transform:uppercase;">#</th>
            <th style="padding:8px;text-align:left;font-size:11px;font-weight:500;color:#888;text-transform:uppercase;">Task</th>
            <th style="padding:8px;text-align:left;font-size:11px;font-weight:500;color:#888;text-transform:uppercase;">Time</th>
            <th style="padding:8px;text-align:left;font-size:11px;font-weight:500;color:#888;text-transform:uppercase;">Priority</th>
          </tr>
          {rows_html}
        </table>
      </td></tr>

      <tr><td style="padding:16px 32px 28px;border-top:1px solid #eee;">
        <p style="margin:0;font-size:13px;color:#888;">
          {len(scheduled_tasks)} tasks &nbsp;·&nbsp; {total_hrs:.1f} hrs of focused work &nbsp;·&nbsp; Scheduled by your Concierge Agent
        </p>
      </td></tr>

    </table>
  </td></tr></table>
</body></html>"""

    text_body = (
        f"Your focus plan — {display_date}\n"
        f"{'='*40}\n\n"
        f"{rows_text}\n"
        f"{len(scheduled_tasks)} tasks · {total_hrs:.1f} hrs\n"
        f"Scheduled by your Daily Scheduler Agent\n"
    )

    payload = {
        "to":        recipient_email,
        "subject":   f"Your focus plan for {display_date}",
        "body_html": html_body,
        "body_text": text_body,
    }

    logger.info("Built briefing email for %d tasks → %s", len(scheduled_tasks), date)
    return payload


def _fmt_time(iso: str) -> str:
    """Format an ISO datetime string to HH:MM."""
    try:
        return datetime.fromisoformat(iso.replace("Z", "+00:00")).strftime("%H:%M")
    except ValueError:
        return iso


# ── ADK tool descriptor ────────────────────────────────────────────────────────
SKILL_DEFINITION = {
    "name": "build_daily_briefing",
    "description": (
        "Composes a formatted daily briefing email from the finalized schedule. "
        "Returns a payload dict ready to pass to Gmail MCP send_email."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "scheduled_tasks":  {"type": "array",  "description": "Finalized task schedule list."},
            "recipient_email":  {"type": "string", "description": "Recipient email address."},
            "date":             {"type": "string", "description": "Schedule date (YYYY-MM-DD)."},
        },
        "required": ["scheduled_tasks", "recipient_email", "date"],
    },
    "function": build_daily_briefing,
}
