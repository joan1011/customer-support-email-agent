"""Email I/O — IMAP fetch + SMTP send using stdlib."""

import email
import imaplib
import logging
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from src.core.config import settings

logger = logging.getLogger(__name__)


class EmailService:
    """Handles reading from and sending to email servers."""

    # ── IMAP ──────────────────────────────────────────────────────────────────

    def fetch_unread(self) -> list[dict]:
        """
        Connect to IMAP, fetch unseen messages and return them as plain dicts.
        Returns [] when IMAP is not configured (dev mode).
        """
        if not settings.EMAIL_HOST or not settings.EMAIL_USER:
            logger.warning("IMAP not configured — skipping fetch (dev mode)")
            return []

        messages: list[dict] = []
        try:
            with imaplib.IMAP4_SSL(settings.EMAIL_HOST, settings.EMAIL_PORT) as imap:
                imap.login(settings.EMAIL_USER, settings.EMAIL_PASSWORD)
                imap.select("INBOX")

                _, data = imap.search(None, "UNSEEN")
                uid_list = data[0].split()
                logger.info("Found %d unseen emails", len(uid_list))

                for uid in uid_list:
                    _, raw = imap.fetch(uid, "(RFC822)")
                    msg = email.message_from_bytes(raw[0][1])  # type: ignore[index]

                    body = ""
                    if msg.is_multipart():
                        for part in msg.walk():
                            if part.get_content_type() == "text/plain":
                                body = part.get_payload(decode=True).decode(errors="replace")
                                break
                    else:
                        body = msg.get_payload(decode=True).decode(errors="replace")

                    messages.append(
                        {
                            "message_id": msg.get("Message-ID", uid.decode()),
                            "sender": msg.get("From", ""),
                            "subject": msg.get("Subject", "(no subject)"),
                            "body": body,
                            "received_at": msg.get("Date", ""),
                        }
                    )
        except Exception as exc:
            logger.error("IMAP fetch failed: %s", exc)

        return messages

    # ── SMTP ──────────────────────────────────────────────────────────────────

    def send_reply(self, to: str, subject: str, body: str) -> bool:
        """
        Send an email reply via SMTP with STARTTLS.
        Returns True on success, False otherwise.
        Skips silently when SMTP is not configured (dev mode).
        """
        if not settings.SMTP_HOST or not settings.EMAIL_USER:
            logger.warning("SMTP not configured — skipping send (dev mode). Reply:\n%s", body)
            return False

        msg = MIMEMultipart("alternative")
        msg["From"] = settings.EMAIL_USER
        msg["To"] = to
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain", "utf-8"))

        try:
            with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=15) as server:
                server.ehlo()
                server.starttls()
                server.login(settings.EMAIL_USER, settings.EMAIL_PASSWORD)
                server.sendmail(settings.EMAIL_USER, to, msg.as_string())
            logger.info("Sent reply to %s | subject=%s", to, subject)
            return True
        except Exception as exc:
            logger.error("SMTP send failed: %s", exc)
            return False
