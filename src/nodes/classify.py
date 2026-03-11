"""Classify node — LLM-based intent classification with structured output."""

import logging

from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field

from src.core.dependencies import get_llm
from src.graph.state import AgentState
from src.prompts.templates import CLASSIFY_PROMPT

logger = logging.getLogger(__name__)

VALID_CATEGORIES = {"billing", "technical", "general", "escalation", "spam"}
VALID_URGENCIES = {"low", "medium", "high", "urgent"}


class _ClassifyOutput(BaseModel):
    category: str = Field(description="billing | technical | general | escalation | spam")
    urgency: str = Field(description="low | medium | high | urgent")
    reasoning: str = Field(description="One-sentence explanation")


def classify_node(state: AgentState) -> dict:
    logger.info("Classifying email message_id=%s", state["message_id"])

    llm = get_llm()
    structured_llm = llm.with_structured_output(_ClassifyOutput)
    prompt = ChatPromptTemplate.from_template(CLASSIFY_PROMPT)
    chain = prompt | structured_llm

    result: _ClassifyOutput = chain.invoke(
        {"subject": state["subject"], "body": state["body"]}
    )

    category = result.category.lower() if result.category.lower() in VALID_CATEGORIES else "general"
    urgency = result.urgency.lower() if result.urgency.lower() in VALID_URGENCIES else "medium"

    logger.info(
        "Classified message_id=%s → category=%s urgency=%s | %s",
        state["message_id"],
        category,
        urgency,
        result.reasoning,
    )
    return {"category": category, "urgency": urgency}
