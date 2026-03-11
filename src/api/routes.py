"""FastAPI route definitions."""

import logging
from typing import Optional

from fastapi import APIRouter, BackgroundTasks, HTTPException

from src.graph import agent_graph
from src.schemas import (
    AgentResponse,
    FollowUpItem,
    IncomingEmail,
    ReviewDecision,
    ReviewItem,
)
from src.services.email_service import EmailService
from src.services.followup_service import FollowUpService
from src.services.history_service import HistoryService
from src.services.review_service import ReviewService

logger = logging.getLogger(__name__)

router = APIRouter()

_review_svc = ReviewService()
_followup_svc = FollowUpService()
_email_svc = EmailService()
_history_svc = HistoryService()


# ── Health ─────────────────────────────────────────────────────────────────────

@router.get("/health", tags=["System"])
def health_check():
    return {"status": "healthy"}


# ── Email processing ───────────────────────────────────────────────────────────

@router.post("/emails/process", response_model=AgentResponse, tags=["Email"])
def process_email(email: IncomingEmail) -> AgentResponse:
    """Submit a single email to the LangGraph agent pipeline."""
    initial_state = {
        "message_id": email.message_id,
        "sender": str(email.sender),
        "subject": email.subject,
        "body": email.body,
        "raw_body": email.body,
        "category": None,
        "urgency": None,
        "context": [],
        "draft_reply": None,
        "needs_human_review": False,
        "review_reason": None,
        "reply_sent": False,
        "follow_up_date": None,
        "error": None,
    }

    try:
        final_state: dict = agent_graph.invoke(initial_state)
    except Exception as exc:
        logger.exception("Agent failed for message_id=%s", email.message_id)
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    # Persist to history for the UI inbox
    _history_svc.record(email.model_dump(), final_state)

    return AgentResponse(
        message_id=final_state["message_id"],
        category=final_state.get("category"),
        urgency=final_state.get("urgency"),
        context=final_state.get("context", []),
        draft_reply=final_state.get("draft_reply"),
        needs_human_review=final_state.get("needs_human_review", False),
        review_reason=final_state.get("review_reason"),
        reply_sent=final_state.get("reply_sent", False),
        follow_up_date=final_state.get("follow_up_date"),
        error=final_state.get("error"),
    )


@router.post("/emails/fetch-and-process", tags=["Email"])
def fetch_and_process(background_tasks: BackgroundTasks):
    """Fetch all unread emails from IMAP and process them in the background."""
    emails = _email_svc.fetch_unread()
    if not emails:
        return {"message": "No unread emails found", "count": 0}

    def _run(raw_emails: list[dict]) -> None:
        for raw in raw_emails:
            try:
                incoming = IncomingEmail(**raw)
                process_email(incoming)
            except Exception:
                logger.exception("Background processing failed for message_id=%s", raw.get("message_id"))

    background_tasks.add_task(_run, emails)
    return {"message": f"Processing {len(emails)} email(s) in background", "count": len(emails)}


# ── Email history (for UI inbox) ───────────────────────────────────────────────

@router.get("/emails/history", tags=["Email"])
def get_email_history():
    """Return all processed emails with their agent output (newest first)."""
    return _history_svc.all()


@router.get("/emails/history/stats", tags=["Email"])
def get_history_stats():
    """Return aggregate stats for the inbox."""
    return _history_svc.stats()


# ── Human review queue ─────────────────────────────────────────────────────────

@router.get("/reviews", response_model=list[ReviewItem], tags=["Review"])
def list_pending_reviews():
    return _review_svc.get_pending()


@router.post("/reviews/{message_id}/approve", tags=["Review"])
def approve_review(message_id: str, decision: Optional[ReviewDecision] = None):
    """Approve a queued email and send the reply."""
    final_reply = decision.final_reply if decision else None
    item = _review_svc.approve(message_id, final_reply=final_reply)
    if not item:
        raise HTTPException(status_code=404, detail="Review item not found or already processed")

    sent = _email_svc.send_reply(
        to=item["sender"],
        subject=f"Re: {item['subject']}",
        body=item["final_reply"],
    )
    return {"status": "approved", "message_id": message_id, "reply_sent": sent}


@router.post("/reviews/{message_id}/reject", tags=["Review"])
def reject_review(message_id: str, reason: str = ""):
    success = _review_svc.reject(message_id, reason=reason)
    if not success:
        raise HTTPException(status_code=404, detail="Review item not found or already processed")
    return {"status": "rejected", "message_id": message_id}


# ── Follow-ups ─────────────────────────────────────────────────────────────────

@router.get("/followups/due", response_model=list[FollowUpItem], tags=["Follow-up"])
def list_due_followups():
    return _followup_svc.get_due()


@router.post("/followups/{message_id}/complete", tags=["Follow-up"])
def complete_followup(message_id: str):
    success = _followup_svc.mark_completed(message_id)
    if not success:
        raise HTTPException(status_code=404, detail="Follow-up not found")
    return {"status": "completed", "message_id": message_id}
