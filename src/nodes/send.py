"""Send node — dispatch the approved draft reply to the customer."""

import logging

from src.graph.state import AgentState
from src.services.email_service import EmailService

logger = logging.getLogger(__name__)

_email_service = EmailService()


def send_node(state: AgentState) -> dict:
    """Send the draft reply via SMTP."""
    logger.info("Sending reply for message_id=%s to %s", state["message_id"], state["sender"])

    success = _email_service.send_reply(
        to=state["sender"],
        subject=f"Re: {state['subject']}",
        body=state["draft_reply"] or "",
    )
    return {"reply_sent": success}
