"""Human review node — queue email for agent review before sending."""

import logging

from src.graph.state import AgentState
from src.services.review_service import ReviewService

logger = logging.getLogger(__name__)

_review_service = ReviewService()


def human_review_node(state: AgentState) -> dict:
    """
    Persist the current email + draft to the review queue.
    The graph ends here; a human approves/rejects via the review API,
    which then triggers the actual send.
    """
    logger.warning(
        "Queuing message_id=%s for human review | reason: %s",
        state["message_id"],
        state.get("review_reason"),
    )
    _review_service.enqueue(dict(state))
    return {}
