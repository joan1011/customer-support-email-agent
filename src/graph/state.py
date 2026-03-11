"""LangGraph agent state — TypedDict so nodes return partial dicts."""

from typing import Optional, TypedDict


class AgentState(TypedDict):
    # ── Email data ────────────────────────────────────────────────────
    message_id: str
    sender: str
    subject: str
    body: str           # cleaned body (HTML stripped)
    raw_body: str       # original body as received

    # ── Classification ────────────────────────────────────────────────
    category: Optional[str]   # billing | technical | general | escalation | spam
    urgency: Optional[str]    # low | medium | high | urgent

    # ── Retrieval ─────────────────────────────────────────────────────
    context: list[str]        # KB snippets returned by retrieve node

    # ── Generation ────────────────────────────────────────────────────
    draft_reply: Optional[str]

    # ── Human review ─────────────────────────────────────────────────
    needs_human_review: bool
    review_reason: Optional[str]

    # ── Output ────────────────────────────────────────────────────────
    reply_sent: bool
    follow_up_date: Optional[str]   # ISO datetime string if scheduled

    # ── Error tracking ────────────────────────────────────────────────
    error: Optional[str]
