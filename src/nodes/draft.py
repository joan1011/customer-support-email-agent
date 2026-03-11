"""Draft node — generate an email reply via LLM."""

import logging

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from src.core.dependencies import get_llm
from src.graph.state import AgentState
from src.prompts.templates import DRAFT_REPLY_PROMPT

logger = logging.getLogger(__name__)

# Urgency levels that trigger mandatory human review
_REVIEW_URGENCIES = {"high", "urgent"}
_REVIEW_CATEGORIES = {"escalation"}


def draft_node(state: AgentState) -> dict:
    logger.info("Drafting reply for message_id=%s", state["message_id"])

    context_text = (
        "\n\n---\n\n".join(state["context"])
        if state["context"]
        else "No specific knowledge base context available."
    )

    llm = get_llm()
    prompt = ChatPromptTemplate.from_template(DRAFT_REPLY_PROMPT)
    chain = prompt | llm | StrOutputParser()

    draft = chain.invoke(
        {
            "subject": state["subject"],
            "sender": state["sender"],
            "body": state["body"],
            "category": state.get("category", "general"),
            "context": context_text,
        }
    )

    # Decide whether this draft needs a human to review before sending
    needs_review = (
        state.get("urgency") in _REVIEW_URGENCIES
        or state.get("category") in _REVIEW_CATEGORIES
    )
    review_reason = (
        f"Urgency '{state.get('urgency')}' / category '{state.get('category')}' requires human approval"
        if needs_review
        else None
    )

    logger.info(
        "Draft ready for message_id=%s | needs_human_review=%s",
        state["message_id"],
        needs_review,
    )
    return {
        "draft_reply": draft,
        "needs_human_review": needs_review,
        "review_reason": review_reason,
    }
