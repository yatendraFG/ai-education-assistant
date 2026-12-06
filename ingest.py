# ingest.py
"""
Ingestion script — documents ko padh ke Chroma DB me index karta hai.
Ek baar chalao (ya jab documents change hon).

Usage:
    python ingest.py             # clean rebuild (default)
    python ingest.py --append    # purane DB me add karo (delete nahi)
"""

import sys
import argparse
from pathlib import Path

# Config
from config import DOCUMENTS_DIR, CHROMA_DIR

# RAG modules
from rag.document_loader import load_multiple_documents
from rag.text_splitter import split_documents
from rag.vector_store import build_vector_store


SUPPORTED_EXTS = {".pdf", ".docx", ".txt"}


def find_documents():
    """documents/ folder me supported files dhoondo (recursive)."""
    if not DOCUMENTS_DIR.exists():
        print(f"❌ Documents folder nahi mila: {DOCUMENTS_DIR}")
        print(f"   Banao: mkdir documents")
        print(f"   Phir PDFs/notes usme daalo.")
        sys.exit(1)

    files = [
        p for p in DOCUMENTS_DIR.rglob("*")
        if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS
    ]

    if not files:
        print(f"❌ {DOCUMENTS_DIR} me koi supported file nahi mili.")
        print(f"   Supported: {', '.join(SUPPORTED_EXTS)}")
        sys.exit(1)

    return files


def main(reset: bool = True):
    print("=" * 60)
    print("🚀 INGESTION STARTED")
    print("=" * 60)

    # ---------- Step 1: Documents dhundo ----------
    files = find_documents()
    print(f"\n📂 {len(files)} file(s) mili:")
    for f in files:
        print(f"   • {f.relative_to(DOCUMENTS_DIR)}")

    # ---------- Step 2: Load ----------
    print(f"\n📥 Loading documents...")
    docs = load_multiple_documents([str(f) for f in files])
    print(f"   ✅ {len(docs)} page(s)/section(s) load hui")

    if not docs:
        print("❌ Koi content nahi mila. Files khali hain ya scanned images hain?")
        sys.exit(1)

    # ---------- Step 3: Split ----------
    print(f"\n✂️  Chunking...")
    chunks = split_documents(docs)
    print(f"   ✅ {len(chunks)} chunk(s) bane")

    if not chunks:
        print("❌ Chunks nahi bane. Text splitter check karo.")
        sys.exit(1)

    # ---------- Step 4: Embed + Store ----------
    print(f"\n🔢 Embedding & storing in Chroma...")
    print(f"   (Pehli baar ~1-2 min lag sakta hai — model download hoga)")
    build_vector_store(chunks, reset=reset)
    print(f"   ✅ {len(chunks)} chunks indexed → {CHROMA_DIR}")

    # ---------- Done ----------
    print("\n" + "=" * 60)
    print("🎉 INGESTION COMPLETE!")
    print("=" * 60)
    print(f"\nNext: Test RAG chain → python -m rag.chains")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--append",
        action="store_true",
        help="Existing DB me add karo (default: clean rebuild)"
    )
    args = parser.parse_args()
    main(reset=not args.append)