# rag/embeddings.py
"""
Embedding model management.
Free, local, HuggingFace-based embeddings.
Groq LLM deta hai, but embeddings nahi — isliye ye alag model use kar rahe hain.
"""

from langchain_huggingface import HuggingFaceEmbeddings

from config import EMBEDDING_MODEL


# Module-level cache — model sirf ek baar load hoga
_embeddings = None


def get_embeddings() -> HuggingFaceEmbeddings:
    """
    Return the embedding model (loaded once, cached in memory).

    Model: all-MiniLM-L6-v2
    - 384 dimensions
    - ~80MB download (first run only)
    - Fast on CPU
    - English optimized (Hinglish ke liye bhi decent)
    """
    global _embeddings

    if _embeddings is None:
        print(f"🔢 Loading embedding model: {EMBEDDING_MODEL}")
        print("   (Pehli baar ~80MB download hoga, 1-2 min lag sakta hai)")

        _embeddings = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL,
            model_kwargs={"device": "cpu"},           # GPU hai to "cuda"
            encode_kwargs={"normalize_embeddings": True},
        )

        print("   ✅ Embedding model ready")

    return _embeddings