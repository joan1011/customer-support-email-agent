"""FAISS-backed semantic vector store service.

Usage:
    1. Run `python scripts/build_index.py` once to embed all KB documents and
       persist the FAISS index to data_or_knowledge_base/faiss_index/.
    2. At runtime this service loads the saved index and performs similarity
       search for any query.
    3. Falls back to an empty list if the index has not been built yet.
"""

import logging
from pathlib import Path

from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings

from src.core.config import settings

logger = logging.getLogger(__name__)

FAISS_INDEX_DIR = Path("data_or_knowledge_base/faiss_index")


class VectorStoreService:
    """Semantic similarity search over the persisted FAISS index."""

    def __init__(self) -> None:
        self._store: FAISS | None = None
        self._load()

    # ── Lifecycle ──────────────────────────────────────────────────────────────

    def _load(self) -> None:
        """Load the FAISS index from disk if it exists."""
        if not FAISS_INDEX_DIR.exists():
            logger.warning(
                "FAISS index not found at '%s'. "
                "Run `python scripts/build_index.py` to build it.",
                FAISS_INDEX_DIR,
            )
            return

        try:
            embeddings = OpenAIEmbeddings(api_key=settings.OPENAI_API_KEY)
            self._store = FAISS.load_local(
                str(FAISS_INDEX_DIR),
                embeddings,
                allow_dangerous_deserialization=True,  # safe: we wrote the index ourselves
            )
            logger.info("FAISS index loaded from '%s'", FAISS_INDEX_DIR)
        except Exception as exc:
            logger.error("Failed to load FAISS index: %s", exc)

    # ── Search ─────────────────────────────────────────────────────────────────

    def search(self, query: str, top_k: int = 4) -> list[str]:
        """
        Return the top_k most semantically similar KB chunks for the query.
        Each result is prefixed with its source document name.
        Returns [] if the index is not loaded.
        """
        if not self._store:
            return []

        try:
            docs_and_scores = self._store.similarity_search_with_score(query, k=top_k)
            results = []
            for doc, score in docs_and_scores:
                source = doc.metadata.get("source", "kb")
                source_name = Path(source).name
                results.append(f"[{source_name} | score: {score:.3f}]\n{doc.page_content}")
            return results
        except Exception as exc:
            logger.error("FAISS search failed: %s", exc)
            return []

    # ── Status ─────────────────────────────────────────────────────────────────

    @property
    def is_ready(self) -> bool:
        return self._store is not None


# Module-level singleton — loaded once at application startup
vector_store = VectorStoreService()
