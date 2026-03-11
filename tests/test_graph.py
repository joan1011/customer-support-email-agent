"""Tests for graph state and node helpers."""

from src.nodes.ingest import _strip_html


def _make_state(**overrides) -> dict:
    base = {
        "message_id": "msg-001",
        "sender": "user@example.com",
        "subject": "Test subject",
        "body": "Clean body",
        "raw_body": "Clean body",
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
    base.update(overrides)
    return base


def test_initial_state_defaults():
    state = _make_state()
    assert state["needs_human_review"] is False
    assert state["category"] is None
    assert state["draft_reply"] is None
    assert state["reply_sent"] is False


def test_strip_html_removes_tags():
    html = "<p>Hello <b>World</b></p>"
    assert "Hello" in _strip_html(html)
    assert "<" not in _strip_html(html)


def test_strip_html_removes_style_blocks():
    html = "<style>body { color: red; }</style><p>Content</p>"
    result = _strip_html(html)
    assert "color" not in result
    assert "Content" in result
