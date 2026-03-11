"""Ingest node — clean and normalise the incoming email."""

import logging

from src.graph.state import AgentState
from src.utils.helpers import strip_html

logger = logging.getLogger(__name__)

_MAX_BODY_CHARS = 4_000   # keep LLM prompts reasonably sized


def ingest_node(state: AgentState) -> dict:
    logger.info("Ingesting email message_id=%s", state["message_id"])

    cleaned = strip_html(state["raw_body"])
    if len(cleaned) > _MAX_BODY_CHARS:
        cleaned = cleaned[:_MAX_BODY_CHARS] + "\n\n[... message truncated ...]"

    return {"body": cleaned}
