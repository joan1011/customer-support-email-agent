"""LangGraph agent — full graph wiring with routing logic."""

from langgraph.graph import END, StateGraph

from src.graph.state import AgentState
from src.nodes.classify import classify_node
from src.nodes.draft import draft_node
from src.nodes.escalate import escalate_node
from src.nodes.followup import followup_node
from src.nodes.human_review import human_review_node
from src.nodes.ingest import ingest_node
from src.nodes.retrieve import retrieve_node
from src.nodes.send import send_node

# ── Conditional edge functions ────────────────────────────────────────────────


def _route_after_classify(state: AgentState) -> str:
    """
    spam       → END  (no reply sent)
    escalation / urgent → escalate node (then human_review)
    others     → retrieve KB context, then draft
    """
    category = state.get("category", "general")
    urgency = state.get("urgency", "medium")

    if category == "spam":
        return END

    if category == "escalation" or urgency == "urgent":
        return "escalate"

    return "retrieve_context"


def _route_after_draft(state: AgentState) -> str:
    """high urgency / escalation → human review queue; others → send automatically."""
    if state.get("needs_human_review"):
        return "human_review"
    return "send"


def _route_after_send(state: AgentState) -> str:
    """billing / technical / escalation → schedule follow-up; others → done."""
    if state.get("category") in {"billing", "technical", "escalation"}:
        return "schedule_followup"
    return END


# ── Graph construction ────────────────────────────────────────────────────────


def build_graph() -> StateGraph:
    graph = StateGraph(AgentState)

    # Nodes
    graph.add_node("ingest", ingest_node)
    graph.add_node("classify", classify_node)
    graph.add_node("escalate", escalate_node)
    graph.add_node("retrieve_context", retrieve_node)
    graph.add_node("draft", draft_node)
    graph.add_node("human_review", human_review_node)
    graph.add_node("send", send_node)
    graph.add_node("schedule_followup", followup_node)

    # Edges
    graph.set_entry_point("ingest")
    graph.add_edge("ingest", "classify")

    graph.add_conditional_edges(
        "classify",
        _route_after_classify,
        {"escalate": "escalate", "retrieve_context": "retrieve_context", END: END},
    )

    # Escalation path → queue for human (no auto-draft)
    graph.add_edge("escalate", "human_review")
    graph.add_edge("human_review", END)

    # Normal path → retrieve → draft → send or review
    graph.add_edge("retrieve_context", "draft")

    graph.add_conditional_edges(
        "draft",
        _route_after_draft,
        {"human_review": "human_review", "send": "send"},
    )

    graph.add_conditional_edges(
        "send",
        _route_after_send,
        {"schedule_followup": "schedule_followup", END: END},
    )

    graph.add_edge("schedule_followup", END)

    return graph.compile()


# Module-level compiled graph — import this everywhere
agent_graph = build_graph()
