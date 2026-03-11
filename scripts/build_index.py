"""
Build (or rebuild) the FAISS semantic index from all KB documents.

Run once before starting the application:
    python scripts/build_index.py

Re-run whenever you add / update documents in data_or_knowledge_base/.
"""

import sys
from pathlib import Path

# Allow imports from the project root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.core.config import settings
from src.core.logging import setup_logging

import logging

setup_logging()
logger = logging.getLogger("build_index")

KB_DIR = Path("data_or_knowledge_base")
FAISS_INDEX_DIR = KB_DIR / "faiss_index"

# Files to skip (not real KB content)
EXCLUDE_PATTERNS = {"README.md", "pending_reviews.json", "follow_ups.json"}


def load_documents():
    """Load all .md and .txt files from the knowledge base directory."""
    all_docs = []

    for ext, glob in [("Markdown", "**/*.md"), ("Text", "**/*.txt")]:
        loader = DirectoryLoader(
            str(KB_DIR),
            glob=glob,
            loader_cls=TextLoader,
            loader_kwargs={"encoding": "utf-8"},
            show_progress=True,
            use_multithreading=False,
        )
        docs = loader.load()
        # Filter excluded files
        docs = [
            d for d in docs
            if Path(d.metadata.get("source", "")).name not in EXCLUDE_PATTERNS
        ]
        logger.info("Loaded %d %s documents", len(docs), ext)
        all_docs.extend(docs)

    return all_docs


def split_documents(docs):
    """Split documents into overlapping chunks for embedding."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=600,        # ~150 tokens — fits well within embedding context
        chunk_overlap=80,      # overlap keeps context across chunk boundaries
        separators=["\n\n", "\n", ".", " ", ""],
    )
    chunks = splitter.split_documents(docs)
    logger.info("Split into %d chunks", len(chunks))
    return chunks


def build_faiss_index(chunks):
    """Embed all chunks with OpenAI embeddings and save the FAISS index."""
    logger.info("Embedding %d chunks with model text-embedding-3-small …", len(chunks))

    embeddings = OpenAIEmbeddings(
        model="text-embedding-3-small",   # fast and cheap; swap to -large for higher quality
        api_key=settings.OPENAI_API_KEY,
    )

    store = FAISS.from_documents(chunks, embeddings)

    FAISS_INDEX_DIR.mkdir(parents=True, exist_ok=True)
    store.save_local(str(FAISS_INDEX_DIR))

    logger.info(
        "FAISS index saved to %s  (%d vectors)", FAISS_INDEX_DIR, store.index.ntotal
    )
    return store


def main():
    logger.info("=== Building FAISS knowledge base index ===")
    logger.info("KB directory : %s", KB_DIR.resolve())

    docs = load_documents()
    if not docs:
        logger.error("No documents found in %s — nothing to index.", KB_DIR)
        sys.exit(1)

    chunks = split_documents(docs)
    build_faiss_index(chunks)

    logger.info("=== Done. Start the app with: python main.py ===")


if __name__ == "__main__":
    main()
