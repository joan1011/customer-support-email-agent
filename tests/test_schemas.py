"""Tests for Pydantic schema validation."""

import pytest
from pydantic import ValidationError

from src.schemas.email import AgentResponse, EmailCategory, IncomingEmail


def test_incoming_email_valid():
    email = IncomingEmail(
        message_id="msg-001",
        sender="user@example.com",
        subject="Help with billing",
        body="I was charged twice this month.",
    )
    assert email.message_id == "msg-001"
    assert str(email.sender) == "user@example.com"


def test_incoming_email_invalid_sender():
    with pytest.raises(ValidationError):
        IncomingEmail(
            message_id="msg-002",
            sender="not-an-email",
            subject="Test",
            body="Body",
        )


def test_agent_response_defaults():
    resp = AgentResponse(message_id="msg-003")
    assert resp.category is None
    assert resp.needs_human_review is False
    assert resp.reply_sent is False


def test_email_category_values():
    assert EmailCategory.BILLING == "billing"
    assert EmailCategory.SPAM == "spam"
