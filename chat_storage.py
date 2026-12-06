# chat_storage.py
"""
Conversation storage — ChatGPT-style history.
Har conversation ek JSON file me save hota hai: chats/<uuid>.json
"""

import json
import uuid
from pathlib import Path
from datetime import datetime


CHATS_DIR = Path(__file__).resolve().parent / "chats"
CHATS_DIR.mkdir(exist_ok=True)


def new_conversation_id() -> str:
    return str(uuid.uuid4())


def list_conversations():
    """Return list of {id, title, updated_at, message_count}, newest first."""
    convos = []
    for f in CHATS_DIR.glob("*.json"):
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
            convos.append({
                "id": data["id"],
                "title": data.get("title", "Untitled"),
                "updated_at": data.get("updated_at", ""),
                "message_count": len(data.get("messages", [])),
            })
        except Exception:
            continue
    convos.sort(key=lambda x: x["updated_at"], reverse=True)
    return convos


def load_conversation(conv_id: str):
    p = CHATS_DIR / f"{conv_id}.json"
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def save_conversation(conv_id: str, title: str, messages: list):
    data = {
        "id": conv_id,
        "title": title,
        "updated_at": datetime.now().isoformat(),
        "messages": messages,
    }
    (CHATS_DIR / f"{conv_id}.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def delete_conversation(conv_id: str):
    p = CHATS_DIR / f"{conv_id}.json"
    if p.exists():
        p.unlink()


def search_conversations(query: str):
    """Search title + message content. Empty query → all, sorted by date."""
    if not query or not query.strip():
        return list_conversations()

    q = query.lower().strip()
    results = []
    for f in CHATS_DIR.glob("*.json"):
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
            title = data.get("title", "").lower()
            content = " ".join(
                m.get("content", "") for m in data.get("messages", [])
            ).lower()
            if q in title or q in content:
                results.append({
                    "id": data["id"],
                    "title": data.get("title", "Untitled"),
                    "updated_at": data.get("updated_at", ""),
                    "message_count": len(data.get("messages", [])),
                })
        except Exception:
            continue
    results.sort(key=lambda x: x["updated_at"], reverse=True)
    return results