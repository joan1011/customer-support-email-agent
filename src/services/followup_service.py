"""Follow-up scheduler — persists scheduled follow-ups to a JSON file."""

import logging
from datetime import datetime, timedelta, timezone
from pathlib import Path

from src.utils.json_store import JSONFileStore

logger = logging.getLogger(__name__)

# Days until follow-up per category (0 = no follow-up)
FOLLOWUP_DAYS: dict[str, int] = {
    "billing": 2,
    "technical": 3,
    "general": 0,   # no follow-up for general enquiries
    "escalation": 1,
    "spam": 0,
}


class FollowUpService(JSONFileStore):
    """Schedule and retrieve follow-up reminders."""

    _file = Path("data_or_knowledge_base/follow_ups.json")

    def schedule(
        self,
        message_id: str,
        sender: str,
        subject: str,
        category: str,
    ) -> str | None:
        """
        Schedule a follow-up for the given email.
        Returns the ISO follow-up datetime string, or None if the category
        does not require a follow-up.
        """
        days = FOLLOWUP_DAYS.get(category, 0)
        if days == 0:
            return None

        follow_up_at = (datetime.now(timezone.utc) + timedelta(days=days)).isoformat()

        items = self._load()
        items.append(
            {
                "message_id": message_id,
                "sender": sender,
                "subject": subject,
                "category": category,
                "follow_up_date": follow_up_at,
                "status": "scheduled",
                "created_at": datetime.now(timezone.utc).isoformat(),
            }
        )
        self._save(items)
        logger.info(
            "Follow-up scheduled for message_id=%s on %s", message_id, follow_up_at
        )
        return follow_up_at

    def get_due(self) -> list[dict]:
        """Return all follow-ups that are past their scheduled date."""
        now = datetime.now(timezone.utc).isoformat()
        return [
            f for f in self._load()
            if f["status"] == "scheduled" and f["follow_up_date"] <= now
        ]

    def mark_completed(self, message_id: str) -> bool:
        items = self._load()
        for item in items:
            if item["message_id"] == message_id:
                item["status"] = "completed"
                self._save(items)
                return True
        return False
