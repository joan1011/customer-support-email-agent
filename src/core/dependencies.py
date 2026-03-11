"""FastAPI dependency injection helpers."""

from langchain_openai import ChatOpenAI

from src.core.config import settings


def get_llm() -> ChatOpenAI:
    """Return a ChatOpenAI instance using the current settings.

    Not cached — settings (especially the API key) must be read fresh on
    every call so that .env changes are picked up without a full restart.
    ChatOpenAI is lightweight to construct; the actual HTTP connections are
    pooled internally by the openai SDK.
    """
    return ChatOpenAI(
        model=settings.OPENAI_MODEL,
        api_key=settings.OPENAI_API_KEY,
    )
