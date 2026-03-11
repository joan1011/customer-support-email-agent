"""Escalate node — mark urgent/escalation emails for immediate human review."""

import logging

from src.graph.state import AgentState

logger = logging.getLogger(__name__)


def escalate_node(state: AgentState) -> dict:
    """
    Set the human-review flag and reason for escalation-class emails.
    The human_review node will persist it to the review queue.
    """
    logger.warning(
        "Escalating message_id=%s (category=%s urgency=%s)",
        state["message_id"],
        state.get("category"),
        state.get("urgency"),
    )
    return {
        "needs_human_review": True,
        "review_reason": f"Auto-escalated: category='{state.get('category')}' urgency='{state.get('urgency')}'",
    }
