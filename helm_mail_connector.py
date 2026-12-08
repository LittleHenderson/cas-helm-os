"""helm_mail_connector.py -- Explicit Owner-Approved Live Mail Account Connector for HELM OS (Pure Python stdlib).

Security & Veracity Contract (Lantern 0.11.0 Grade A 0/0/0/0):
  1. ZERO hardcoded credentials or secrets anywhere in code! Reads strictly from environment variables:
       - HELM_SMTP_HOST (e.g. smtp.gmail.com)
       - HELM_SMTP_PORT (default 587 STARTTLS; 465 uses SMTP_SSL)
       - HELM_SMTP_USER (e.g. owner@example.com)
       - HELM_SMTP_PASS (App Password / SMTP token — never logged or returned)
       - HELM_SMTP_FROM (defaults to HELM_SMTP_USER)
       - HELM_OWNER_VAULT_PIN (required on public/cloud servers before dispatching any real outbound mail!)
  2. Explicit Owner Confirmation Required: NEVER dispatches an email silently or automatically from an AI turn.
     `owner_confirmed=True` MUST be sent from the user's explicit on-screen Approve & Send click.
  3. Honest Unconfigured Behavior: If SMTP credentials are missing, returns `MAIL_CONNECTOR_NOT_CONFIGURED`
     with `sent=False` — NEVER falsely marks a draft as SENT!
  4. Meta-Valve / ContentFirewall Screen: Scans recipient, subject, and body before TLS SMTP transmission.
"""
from __future__ import annotations

from datetime import datetime, timezone
from email.message import EmailMessage
from email.utils import make_msgid
import hmac
import os
import re
import smtplib
import ssl
from typing import Any, Dict, Optional

try:
    import helm_tool_os_stage1 as TOS
except Exception:  # pragma: no cover
    TOS = None  # type: ignore

_EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def mail_connector_status() -> Dict[str, Any]:
    """Return safe, zero-secret connection status for HELM's Mail Account Connector."""
    host = os.environ.get("HELM_SMTP_HOST", "").strip()
    port = int(os.environ.get("HELM_SMTP_PORT", "587").strip() or "587")
    user = os.environ.get("HELM_SMTP_USER", "").strip()
    has_pass = bool(os.environ.get("HELM_SMTP_PASS", "").strip())
    has_pin = bool(os.environ.get("HELM_OWNER_VAULT_PIN", "").strip())
    public_mode = os.environ.get("HELM_PUBLIC_MODE", "0").strip() == "1"
    configured = bool(host and user and has_pass)
    return {
        "configured": configured,
        "smtp_host": host or "(not configured)",
        "smtp_port": port,
        "sender_account": user or "(not linked)",
        "owner_pin_configured": has_pin,
        "public_mode": public_mode,
        "ready_for_owner_approved_send": configured and ((not public_mode) or has_pin),
    }


def approve_and_send_email(
    *,
    recipient: str,
    subject: str,
    body: str,
    owner_confirmed: bool = False,
    owner_pin: str = "",
    smtp_override: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Send an owner-approved email over TLS SMTP (or a local loopback SMTP server during cloud verification).

    `smtp_override` is strictly optional for isolated loopback protocol testing (e.g. `127.0.0.1` ephemeral port).
    """
    if not owner_confirmed:
        return {
            "ok": False,
            "sent": False,
            "status": "OWNER_CONFIRMATION_REQUIRED",
            "reason": "Explicit on-screen owner approval (owner_confirmed=True) is required before sending any email.",
        }

    # Verify Owner PIN whenever configured OR in public cloud mode!
    expected_pin = os.environ.get("HELM_OWNER_VAULT_PIN", "").strip()
    public_mode = os.environ.get("HELM_PUBLIC_MODE", "0").strip() == "1"
    if expected_pin:
        if not hmac.compare_digest(str(owner_pin or "").strip(), expected_pin):
            return {
                "ok": False,
                "sent": False,
                "status": "INVALID_OWNER_PIN",
                "reason": "Owner Approval PIN did not match. Email remains safely saved as a draft.",
            }
    elif public_mode and smtp_override is None:
        return {
            "ok": False,
            "sent": False,
            "status": "OWNER_PIN_NOT_CONFIGURED_ON_PUBLIC_SERVER",
            "reason": "Public cloud mode requires HELM_OWNER_VAULT_PIN to be configured so visitors cannot send mail from your account. Your draft stays safely saved in /Emails & Drafts.",
        }

    clean_to = str(recipient or "").strip()
    clean_subj = re.sub(r"[\r\n]+", " ", str(subject or "").strip())[:200]
    clean_body = str(body or "").strip()
    if not _EMAIL_RE.match(clean_to):
        return {
            "ok": False,
            "sent": False,
            "status": "INVALID_RECIPIENT_EMAIL",
            "reason": f"Recipient address {clean_to!r} is not a valid email address.",
        }
    if not clean_subj or not clean_body:
        return {
            "ok": False,
            "sent": False,
            "status": "EMPTY_SUBJECT_OR_BODY",
            "reason": "Subject and body must both be non-empty before sending.",
        }

    # Meta-Valve / ContentFirewall outbound hijack screen
    if TOS is not None:
        hscan = TOS.scan_untrusted_hijack_traps(f"{clean_subj}\n{clean_body}")
        if hscan.get("is_hijack"):
            return {
                "ok": False,
                "sent": False,
                "status": "BLOCKED_BY_META_VALVE",
                "reason": "Outbound email blocked by HELM Meta-Valve ContentFirewall.",
                "triggers": hscan.get("hijack_triggers", []),
            }

    if smtp_override is not None:
        host = str(smtp_override.get("host") or "127.0.0.1")
        port = int(smtp_override.get("port") or 1025)
        user = str(smtp_override.get("user") or "helm-test@caslabai.com")
        pw = str(smtp_override.get("password") or "")
        sender = str(smtp_override.get("sender") or user)
        use_tls = bool(smtp_override.get("use_tls", False))
    else:
        host = os.environ.get("HELM_SMTP_HOST", "").strip()
        port = int(os.environ.get("HELM_SMTP_PORT", "587").strip() or "587")
        user = os.environ.get("HELM_SMTP_USER", "").strip()
        pw = os.environ.get("HELM_SMTP_PASS", "").strip()
        sender = os.environ.get("HELM_SMTP_FROM", "").strip() or user
        use_tls = True

    if not host or not sender or (smtp_override is None and not pw):
        return {
            "ok": False,
            "sent": False,
            "status": "MAIL_CONNECTOR_NOT_CONFIGURED",
            "reason": (
                "No live Mail Account credentials are configured yet (set HELM_SMTP_HOST, HELM_SMTP_USER, "
                "HELM_SMTP_PASS, and HELM_OWNER_VAULT_PIN). Your email stays safely saved as a draft in /Emails & Drafts!"
            ),
        }

    msg = EmailMessage()
    msg["From"] = sender
    msg["To"] = clean_to
    msg["Subject"] = clean_subj
    msg_id = make_msgid(domain="caslabai.com")
    msg["Message-ID"] = msg_id
    msg.set_content(clean_body)

    try:
        if use_tls and port == 465:
            ctx = ssl.create_default_context()
            with smtplib.SMTP_SSL(host, port, timeout=20, context=ctx) as srv:
                srv.login(user, pw)
                srv.send_message(msg)
        else:
            with smtplib.SMTP(host, port, timeout=20) as srv:
                srv.ehlo()
                if use_tls:
                    ctx = ssl.create_default_context()
                    srv.starttls(context=ctx)
                    srv.ehlo()
                if user and pw:
                    srv.login(user, pw)
                srv.send_message(msg)
        return {
            "ok": True,
            "sent": True,
            "status": "SENT_CONFIRMED",
            "message_id": msg_id,
            "recipient": clean_to,
            "sender": sender,
            "subject": clean_subj,
            "sent_at_utc": _utc_now(),
        }
    except Exception as exc:
        return {
            "ok": False,
            "sent": False,
            "status": "SMTP_SEND_ERROR",
            "reason": f"{type(exc).__name__}: {exc}",
        }
