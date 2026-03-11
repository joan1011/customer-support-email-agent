"""Retrieve node — semantic search via FAISS, keyword fallback."""

import logging

from src.graph.state import AgentState
from src.services.kb_service import kb_service
from src.services.vector_store import vector_store

logger = logging.getLogger(__name__)


def retrieve_node(state: AgentState) -> dict:
    logger.info("Retrieving KB context for message_id=%s", state["message_id"])

    # Richer query = subject + first 500 chars of cleaned body
    query = f"{state['subject']} {state['body'][:500]}"

    if vector_store.is_ready:
        # ── Semantic search (FAISS) ────────────────────────────────────────────
        snippets = vector_store.search(query, top_k=4)
        logger.info(
            "FAISS returned %d snippets for message_id=%s", len(snippets), state["message_id"]
        )
    else:
        # ── Keyword fallback (no index built yet) ──────────────────────────────
        logger.warning(
            "FAISS index not ready — falling back to keyword search. "
            "Run `python scripts/build_index.py` to enable semantic search."
        )
        snippets = kb_service.search(query, top_k=4)
        logger.info(
            "Keyword search returned %d snippets for message_id=%s",
            len(snippets),
            state["message_id"],
        )

    return {"context": snippets}
