"""
email_service.py
Email provider abstraction layer.
Currently supports SMTP. Structured for Gmail API / SendGrid to be added later.
Credentials are NEVER exposed to the frontend.
"""

import os
import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)

# ── SMTP Config from environment ─────────────────────────────────────────────
SMTP_HOST      = os.getenv("SMTP_HOST",       "smtp.gmail.com")
SMTP_PORT      = int(os.getenv("SMTP_PORT",   "587"))
SMTP_USERNAME  = os.getenv("SMTP_USERNAME",   "")
SMTP_PASSWORD  = os.getenv("SMTP_PASSWORD",   "")
SMTP_FROM      = os.getenv("SMTP_FROM_EMAIL", SMTP_USERNAME)
SMTP_USE_TLS   = os.getenv("SMTP_USE_TLS",    "true").lower() == "true"

# ── Safeguards ────────────────────────────────────────────────────────────────
MAX_RECIPIENTS_WITHOUT_EXTRA_CONFIRM = int(os.getenv("MAX_RECIPIENTS_AUTO", "10"))

# ── Recipient directory (backend-managed only) ────────────────────────────────
# In production, load this from a database or secure config file.
# The AI model CANNOT modify this list.
RECIPIENT_GROUPS: Dict[str, List[Dict]] = {
    "all_employees": [
        # Add real employee emails here in production
        {"name": "Demo Employee 1", "email": "demo1@example.com"},
        {"name": "Demo Employee 2", "email": "demo2@example.com"},
    ],
    "management": [
        {"name": "Manager Demo", "email": "manager@example.com"},
    ],
    "engineering": [
        {"name": "Engineer Demo", "email": "engineer@example.com"},
    ],
}


def get_recipient_group(group_name: str) -> Optional[List[Dict]]:
    """Return the list of recipients for a group. Returns None if group not found."""
    # Normalize: lowercase, replace spaces with underscores
    key = group_name.lower().strip().replace(" ", "_")
    return RECIPIENT_GROUPS.get(key)


def get_recipient_count(group_name: str) -> int:
    group = get_recipient_group(group_name)
    return len(group) if group else 0


def list_available_groups() -> List[str]:
    return list(RECIPIENT_GROUPS.keys())


def send_email(
    recipient_group: str,
    subject: str,
    body: str,
    task_id: str,
) -> Dict:
    """
    Send email to an approved recipient group via SMTP.
    Never accepts arbitrary email addresses from the AI model.
    """
    recipients = get_recipient_group(recipient_group)
    if not recipients:
        raise ValueError(f"Unknown recipient group: '{recipient_group}'. "
                         f"Available: {list_available_groups()}")

    if not SMTP_USERNAME or not SMTP_PASSWORD:
        # Demo mode: simulate sending without actual SMTP
        logger.warning(
            "SMTP credentials not configured — running in DEMO mode. "
            "Task %s | group: %s | recipients: %d",
            task_id, recipient_group, len(recipients)
        )
        return {
            "status":     "demo_sent",
            "recipients": len(recipients),
            "group":      recipient_group,
            "note":       "Demo mode — no real email sent. Configure SMTP in .env to send real emails.",
        }

    sent_count  = 0
    failed_list = []

    try:
        server = smtplib.SMTP(SMTP_HOST, SMTP_PORT)
        if SMTP_USE_TLS:
            server.starttls()
        server.login(SMTP_USERNAME, SMTP_PASSWORD)

        for recipient in recipients:
            try:
                msg = MIMEMultipart("alternative")
                msg["Subject"] = subject
                msg["From"]    = SMTP_FROM
                msg["To"]      = recipient["email"]

                # Plain text part
                text_part = MIMEText(body, "plain", "utf-8")
                msg.attach(text_part)

                server.sendmail(SMTP_FROM, [recipient["email"]], msg.as_string())
                sent_count += 1
                logger.info("Email sent to %s | task: %s", recipient["email"], task_id)

            except Exception as e:
                failed_list.append(recipient["email"])
                logger.error("Failed to send to %s: %s", recipient["email"], str(e))

        server.quit()

    except Exception as e:
        logger.error("SMTP connection failed for task %s: %s", task_id, str(e))
        raise RuntimeError(f"SMTP connection error: {str(e)}")

    return {
        "status":      "completed",
        "sent":        sent_count,
        "failed":      len(failed_list),
        "total":       len(recipients),
        "group":       recipient_group,
    }
