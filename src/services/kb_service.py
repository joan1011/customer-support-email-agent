"""Knowledge Base service — keyword search over local markdown/text files."""

import logging
from pathlib import Path

logger = logging.getLogger(__name__)

KB_DIR = Path("data_or_knowledge_base")


class KBService:
    """Loads KB documents and performs keyword-based retrieval."""

    def __init__(self, kb_dir: Path = KB_DIR) -> None:
        self._chunks: list[tuple[str, str]] = []  # (source_file, paragraph)
        self._load(kb_dir)

    def _load(self, kb_dir: Path) -> None:
        for ext in ("*.md", "*.txt"):
            for path in kb_dir.glob(ext):
                if path.name.startswith(".") or path.name == "README.md":
                    continue
                text = path.read_text(encoding="utf-8", errors="ignore")
                paragraphs = [p.strip() for p in text.split("\n\n") if len(p.strip()) > 30]
                for para in paragraphs:
                    self._chunks.append((path.name, para))
        logger.info("KBService loaded %d chunks from %s", len(self._chunks), kb_dir)

    def search(self, query: str, top_k: int = 4) -> list[str]:
        """Return the top_k most relevant KB snippets for the query."""
        if not self._chunks:
            return []

        query_tokens = set(query.lower().split())

        scored: list[tuple[int, str, str]] = []
        for source, chunk in self._chunks:
            chunk_tokens = set(chunk.lower().split())
            overlap = len(query_tokens & chunk_tokens)
            if overlap > 0:
                scored.append((overlap, source, chunk))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [f"[{src}]\n{chunk}" for _, src, chunk in scored[:top_k]]


# Module-level singleton — loaded once at startup
kb_service = KBService()
