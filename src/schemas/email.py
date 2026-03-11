"""Pydantic schemas for API request/response contracts."""

from enum import StrEnum
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class EmailCategory(StrEnum):
    BILLING = "billing"
    TECHNICAL = "technical"
    GENERAL = "general"
    ESCALATION = "escalation"
    SPAM = "spam"


class EmailUrgency(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class IncomingEmail(BaseModel):
    message_id: str = Field(..., description="Unique email message ID")
    sender: EmailStr
    subject: str
    body: str
    received_at: Optional[str] = None


class AgentResponse(BaseModel):
    message_id: str
    category: Optional[EmailCategory] = None
    urgency: Optional[EmailUrgency] = None
    context: list[str] = []
    draft_reply: Optional[str] = None
    needs_human_review: bool = False
    review_reason: Optional[str] = None
    reply_sent: bool = False
    follow_up_date: Optional[str] = None
    error: Optional[str] = None


class ReviewItem(BaseModel):
    """A queued email awaiting human review."""
    message_id: str
    sender: str
    subject: str
    body: str
    category: Optional[str] = None
    urgency: Optional[str] = None
    draft_reply: Optional[str] = None
    review_reason: Optional[str] = None
    queued_at: str
    status: str  # pending | approved | rejected


class ReviewDecision(BaseModel):
    final_reply: Optional[str] = Field(None, description="Override draft; leave null to use original draft")


class FollowUpItem(BaseModel):
    message_id: str
    sender: str
    subject: str
    category: str
    follow_up_date: str
    status: str  # scheduled | completed | cancelled
