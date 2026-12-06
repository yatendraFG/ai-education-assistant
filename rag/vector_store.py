# rag/vector_store.py
"""
Chroma vector store management.

Two modes:
  LEGACY (global)  → get_vector_store(), build_vector_store()  — used by ingest.py
  SESSION (per-ws) → get_session_store(), add_chunks_to_session(), etc.
"""

import shutil
from pathlib import Path
from langchain_chroma import Chroma

from config import CHROMA_DIR, COLLECTION_NAME
from rag.embeddings import get_embeddings


# ============================================================
# LEGACY — global store (ingest.py, chat.py ke liye)
# ============================================================

def get_vector_store() -> Chroma:
    """Open existing global Chroma store (read-only)."""
    if not CHROMA_DIR.exists():
        raise RuntimeError(
            f"Vector store not found at {CHROMA_DIR}. "
            "Run 'python ingest.py' first."
        )
    return Chroma(
        collection_name=COLLECTION_NAME,
        persist_directory=str(CHROMA_DIR),
        embedding_function=get_embeddings(),
    )


def build_vector_store(chunks, reset: bool = True) -> Chroma:
    """Create the global vector store from chunks."""
    if reset and CHROMA_DIR.exists():
        shutil.rmtree(CHROMA_DIR)

    return Chroma.from_documents(
        documents=chunks,
        embedding=get_embeddings(),
        collection_name=COLLECTION_NAME,
        persist_directory=str(CHROMA_DIR),
    )


# ============================================================
# SESSION-BASED — per-workspace stores (Streamlit app ke liye)
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
CHROMA_BASE = BASE_DIR / "chroma_db"


def get_session_store(ws_id: str) -> Chroma:
    """Open/create the Chroma collection for a workspace."""
    persist_dir = CHROMA_BASE / ws_id
    persist_dir.mkdir(parents=True, exist_ok=True)
    return Chroma(
        collection_name=f"ws_{ws_id}",
        persist_directory=str(persist_dir),
        embedding_function=get_embeddings(),
    )


def add_chunks_to_session(chunks, ws_id: str):
    """Add chunks to a workspace's vector store (creates if needed)."""
    store = get_session_store(ws_id)
    if chunks:
        store.add_documents(chunks)


def delete_chunks_by_source(ws_id: str, source_path: str) -> int:
    """Remove all chunks whose metadata['source'] matches. Returns count."""
    store = get_session_store(ws_id)
    collection = store._collection

    results = collection.get(where={"source": source_path})
    ids = results.get("ids", [])
    if ids:
        collection.delete(ids=ids)
    return len(ids)


def session_chunk_count(ws_id: str) -> int:
    """Return total chunks indexed for a workspace."""
    try:
        store = get_session_store(ws_id)
        return store._collection.count()
    except Exception:
        return 0