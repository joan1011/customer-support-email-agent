"""Follow-up node — schedule a reminder for emails that need follow-through."""

import logging

from src.graph.state import AgentState
from src.services.followup_service import FollowUpService

logger = logging.getLogger(__name__)

_followup_service = FollowUpService()


def followup_node(state: AgentState) -> dict:
    """Schedule a follow-up based on the email category."""
    follow_up_date = _followup_service.schedule(
        message_id=state["message_id"],
        sender=state["sender"],
        subject=state["subject"],
        category=state.get("category", "general"),
    )

    if follow_up_date:
        logger.info(
            "Follow-up scheduled for message_id=%s on %s", state["message_id"], follow_up_date
        )
    else:
        logger.info("No follow-up needed for message_id=%s", state["message_id"])

    return {"follow_up_date": follow_up_date}
