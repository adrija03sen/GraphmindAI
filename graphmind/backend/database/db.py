"""
SQLite persistence for conversations/messages and simple analytics
counters (memory hits/misses). The graph itself is persisted separately
by GraphEngine (JSON node-link file), matching the spec's separation of
"conversation history" from "graph memory".
"""

import os
import sqlite3
import time
from contextlib import contextmanager

SCHEMA = """
CREATE TABLE IF NOT EXISTS conversations (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    created_at REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    conversation_id TEXT NOT NULL,
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    created_at REAL NOT NULL,
    memory_hit INTEGER DEFAULT 0,
    FOREIGN KEY(conversation_id) REFERENCES conversations(id)
);

CREATE TABLE IF NOT EXISTS analytics (
    key TEXT PRIMARY KEY,
    value INTEGER NOT NULL DEFAULT 0
);
"""

DEFAULT_COUNTERS = ["memory_hits", "memory_misses", "total_conversations", "total_messages"]


class Database:
    def __init__(self, db_path: str = "./data/graphmind.db"):
        os.makedirs(os.path.dirname(db_path) or ".", exist_ok=True)
        self.db_path = db_path
        with self._connect() as conn:
            conn.executescript(SCHEMA)
            for key in DEFAULT_COUNTERS:
                conn.execute("INSERT OR IGNORE INTO analytics (key, value) VALUES (?, 0)", (key,))
            conn.commit()

    @contextmanager
    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    def create_conversation(self, conversation_id: str, title: str) -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT OR IGNORE INTO conversations (id, title, created_at) VALUES (?, ?, ?)",
                (conversation_id, title, time.time()),
            )
            conn.execute("UPDATE analytics SET value = value + 1 WHERE key = 'total_conversations'")
            conn.commit()

    def add_message(self, conversation_id: str, role: str, content: str, memory_hit: bool = False) -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO messages (conversation_id, role, content, created_at, memory_hit) VALUES (?, ?, ?, ?, ?)",
                (conversation_id, role, content, time.time(), int(memory_hit)),
            )
            conn.execute("UPDATE analytics SET value = value + 1 WHERE key = 'total_messages'")
            counter = "memory_hits" if memory_hit else "memory_misses"
            conn.execute(f"UPDATE analytics SET value = value + 1 WHERE key = '{counter}'")
            conn.commit()

    def list_conversations(self) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM conversations ORDER BY created_at DESC").fetchall()
            return [dict(r) for r in rows]

    def get_messages(self, conversation_id: str) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM messages WHERE conversation_id = ? ORDER BY created_at ASC",
                (conversation_id,),
            ).fetchall()
            return [dict(r) for r in rows]

    def get_recent_message_texts(self, conversation_id: str, limit: int = 6) -> list[str]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT role, content FROM messages WHERE conversation_id = ? ORDER BY created_at DESC LIMIT ?",
                (conversation_id, limit),
            ).fetchall()
            return [f"{r['role']}: {r['content']}" for r in reversed(rows)]

    def analytics(self) -> dict:
        with self._connect() as conn:
            rows = conn.execute("SELECT key, value FROM analytics").fetchall()
            return {r["key"]: r["value"] for r in rows}


_db_instance: Database | None = None


def get_db(db_path: str = "./data/graphmind.db") -> Database:
    global _db_instance
    if _db_instance is None:
        _db_instance = Database(db_path)
    return _db_instance
