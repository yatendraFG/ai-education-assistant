# document_manager.py
"""
Session-based document storage.
Har workspace ka apna folder: documents/{ws_id}/
"""

import shutil
from pathlib import Path

BASE = Path(__file__).resolve().parent
DOCS_BASE = BASE / "documents"
DOCS_BASE.mkdir(exist_ok=True)

SUPPORTED_EXTS = {".pdf", ".docx", ".txt"}


def _session_dir(ws_id: str) -> Path:
    d = DOCS_BASE / ws_id
    d.mkdir(exist_ok=True)
    return d


def save_file(ws_id: str, filename: str, content: bytes) -> Path:
    """Save uploaded file to session's folder. Returns full path."""
    ext = Path(filename).suffix.lower()
    if ext not in SUPPORTED_EXTS:
        raise ValueError(f"Unsupported file type: {ext}")

    # Sanitize filename
    safe = Path(filename).name
    path = _session_dir(ws_id) / safe
    path.write_bytes(content)
    return path


def list_files(ws_id: str) -> list[Path]:
    """List all uploaded files for a session, newest first."""
    d = _session_dir(ws_id)
    files = [p for p in d.iterdir() if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS]
    return sorted(files, key=lambda p: p.stat().st_mtime, reverse=True)


def delete_file(ws_id: str, filename: str) -> bool:
    p = _session_dir(ws_id) / filename
    if p.exists():
        p.unlink()
        return True
    return False


def file_size_kb(path: Path) -> float:
    return path.stat().st_size / 1024


def clear_all(ws_id: str):
    """Delete ALL files for a session."""
    d = _session_dir(ws_id)
    for p in d.iterdir():
        if p.is_file():
            p.unlink()