"""Human review queue — persisted as JSON in the knowledge base directory."""

import logging
from datetime import datetime, timezone
from pathlib import Path

from src.utils.json_store import JSONFileStore

logger = logging.getLogger(__name__)


class ReviewService(JSONFileStore):
    """CRUD operations for the human review queue."""

    _file = Path("data_or_knowledge_base/pending_reviews.json")

    # ── Write ──────────────────────────────────────────────────────────────────

    def enqueue(self, state: dict) -> None:
        """Add an email state to the review queue."""
        queue = self._load()
        queue.append(
            {
                "message_id": state["message_id"],
                "sender": state["sender"],
                "subject": state["subject"],
                "body": state["body"],
                "category": state.get("category"),
                "urgency": state.get("urgency"),
                "draft_reply": state.get("draft_reply"),
                "review_reason": state.get("review_reason"),
                "queued_at": datetime.now(timezone.utc).isoformat(),
                "status": "pending",
            }
        )
        self._save(queue)
        logger.info("Enqueued message_id=%s for human review", state["message_id"])

    # ── Read ───────────────────────────────────────────────────────────────────

    def get_pending(self) -> list[dict]:
        return [r for r in self._load() if r["status"] == "pending"]

    def get_by_id(self, message_id: str) -> dict | None:
        return next((r for r in self._load() if r["message_id"] == message_id), None)

    # ── Update ─────────────────────────────────────────────────────────────────

    def approve(self, message_id: str, final_reply: str | None = None) -> dict | None:
        """Approve a pending review; optionally override the draft reply."""
        queue = self._load()
        for item in queue:
            if item["message_id"] == message_id and item["status"] == "pending":
                item["status"] = "approved"
                item["final_reply"] = final_reply or item.get("draft_reply", "")
                item["reviewed_at"] = datetime.now(timezone.utc).isoformat()
                self._save(queue)
                logger.info("Approved review for message_id=%s", message_id)
                return item
        return None

    def reject(self, message_id: str, reason: str = "") -> bool:
        """Reject a pending review."""
        queue = self._load()
        for item in queue:
            if item["message_id"] == message_id and item["status"] == "pending":
                item["status"] = "rejected"
                item["reject_reason"] = reason
                item["reviewed_at"] = datetime.now(timezone.utc).isoformat()
                self._save(queue)
                logger.info("Rejected review for message_id=%s", message_id)
                return True
        return False
