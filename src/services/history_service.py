"""History service — persists every processed email and its agent output."""

import logging
from datetime import datetime, timezone
from pathlib import Path

from src.utils.json_store import JSONFileStore

logger = logging.getLogger(__name__)


class HistoryService(JSONFileStore):
    """Append-only log of all emails processed by the agent."""

    _file = Path("data_or_knowledge_base/email_history.json")

    def record(self, email_payload: dict, final_state: dict) -> None:
        """Save the input email + full agent output to history."""
        history = self._load()
        history.insert(
            0,
            {
                "message_id": email_payload.get("message_id"),
                "sender": email_payload.get("sender"),
                "subject": email_payload.get("subject"),
                "raw_body": email_payload.get("body"),
                "received_at": email_payload.get("received_at"),
                "processed_at": datetime.now(timezone.utc).isoformat(),
                # Agent output
                "category": final_state.get("category"),
                "urgency": final_state.get("urgency"),
                "context": final_state.get("context", []),
                "draft_reply": final_state.get("draft_reply"),
                "needs_human_review": final_state.get("needs_human_review", False),
                "review_reason": final_state.get("review_reason"),
                "reply_sent": final_state.get("reply_sent", False),
                "follow_up_date": final_state.get("follow_up_date"),
                "error": final_state.get("error"),
            },
        )
        self._save(history)
        logger.info("Recorded email message_id=%s to history", email_payload.get("message_id"))

    def all(self) -> list[dict]:
        return self._load()

    def stats(self) -> dict:
        history = self._load()
        return {
            "total": len(history),
            "sent": sum(1 for e in history if e.get("reply_sent")),
            "needs_review": sum(1 for e in history if e.get("needs_human_review")),
            "with_followup": sum(1 for e in history if e.get("follow_up_date")),
            "errors": sum(1 for e in history if e.get("error")),
        }
