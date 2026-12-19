"""SQLite mapping store: chat -> topic, message -> message. No content stored."""
import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS topics (
    chat_id INTEGER PRIMARY KEY,
    topic_id INTEGER NOT NULL,
    name TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS messages (
    chat_id INTEGER NOT NULL,
    orig_msg_id INTEGER NOT NULL,
    archive_msg_id INTEGER NOT NULL,
    PRIMARY KEY (chat_id, orig_msg_id)
);
CREATE TABLE IF NOT EXISTS connections (
    owner_id INTEGER PRIMARY KEY,
    connection_id TEXT NOT NULL
);
"""


class Store:
    def __init__(self, path: str = "backup.db"):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path)
        self.db.executescript(SCHEMA)

    def get_topic(self, chat_id: int):
        row = self.db.execute(
            "SELECT topic_id, name FROM topics WHERE chat_id = ?", (chat_id,)
        ).fetchone()
        return {"topic_id": row[0], "name": row[1]} if row else None

    def save_topic(self, chat_id: int, topic_id: int, name: str):
        self.db.execute(
            "INSERT OR IGNORE INTO topics (chat_id, topic_id, name) VALUES (?, ?, ?)",
            (chat_id, topic_id, name),
        )
        self.db.commit()

    def topic_titles(self) -> set:
        return {
            r[0]
            for r in self.db.execute("SELECT name FROM topics").fetchall()
        }

    def save_message(self, chat_id: int, orig_msg_id: int, archive_msg_id: int):
        self.db.execute(
            "INSERT OR REPLACE INTO messages VALUES (?, ?, ?)",
            (chat_id, orig_msg_id, archive_msg_id),
        )
        self.db.commit()

    def get_archive_msg(self, chat_id: int, orig_msg_id: int):
        row = self.db.execute(
            "SELECT archive_msg_id FROM messages WHERE chat_id = ? AND orig_msg_id = ?",
            (chat_id, orig_msg_id),
        ).fetchone()
        return row[0] if row else None

    def save_connection(self, owner_id: int, connection_id: str):
        self.db.execute(
            "INSERT OR REPLACE INTO connections VALUES (?, ?)",
            (owner_id, connection_id),
        )
        self.db.commit()

    def close(self):
        self.db.close()
