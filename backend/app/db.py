from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any, Iterator

from app.config import BASE_DIR, settings


def _now() -> str:
    return datetime.now().replace(microsecond=0).isoformat()


def _db_path() -> Path:
    path = Path(settings.db_path)
    if not path.is_absolute():
        path = BASE_DIR / path
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(_db_path())
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                color TEXT NOT NULL DEFAULT 'yellow',
                mood TEXT,
                tags TEXT NOT NULL DEFAULT '[]',
                ai_feedback TEXT,
                ai_suggestion TEXT,
                ai_question TEXT,
                ai_comment TEXT,
                model_source TEXT,
                model_name TEXT,
                llm_raw TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS llm_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                note_id INTEGER NOT NULL,
                provider TEXT,
                model_name TEXT,
                prompt_preview TEXT,
                raw_response TEXT,
                parsed_json TEXT,
                error TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY(note_id) REFERENCES notes(id) ON DELETE CASCADE
            )
            """
        )
        conn.execute("CREATE INDEX IF NOT EXISTS idx_notes_created_at ON notes(created_at DESC)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_llm_runs_note_id ON llm_runs(note_id)")


def _row_to_dict(row: sqlite3.Row | None) -> dict[str, Any] | None:
    if row is None:
        return None
    data = dict(row)
    try:
        data["tags"] = json.loads(data.get("tags") or "[]")
    except json.JSONDecodeError:
        data["tags"] = []
    return data


def create_note(content: str, color: str | None = None) -> int:
    now = _now()
    note_color = color or "yellow"
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO notes (content, color, created_at, updated_at)
            VALUES (?, ?, ?, ?)
            """,
            (content, note_color, now, now),
        )
        return int(cursor.lastrowid)


def list_notes(limit: int = 100) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT * FROM notes
            ORDER BY datetime(created_at) DESC, id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [item for item in (_row_to_dict(row) for row in rows) if item is not None]


def get_note(note_id: int) -> dict[str, Any] | None:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM notes WHERE id = ?", (note_id,)).fetchone()
    return _row_to_dict(row)


def update_note(note_id: int, content: str | None = None, color: str | None = None) -> dict[str, Any] | None:
    current = get_note(note_id)
    if not current:
        return None

    new_content = content if content is not None else current["content"]
    new_color = color if color is not None else current["color"]
    now = _now()
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE notes
            SET content = ?, color = ?, updated_at = ?
            WHERE id = ?
            """,
            (new_content, new_color, now, note_id),
        )
    return get_note(note_id)


def update_note_insight(note_id: int, insight: dict[str, Any]) -> dict[str, Any] | None:
    now = _now()
    tags = insight.get("tags") or []
    if not isinstance(tags, list):
        tags = []

    with get_connection() as conn:
        conn.execute(
            """
            UPDATE notes
            SET
                mood = ?,
                tags = ?,
                ai_feedback = ?,
                ai_suggestion = ?,
                ai_question = ?,
                ai_comment = ?,
                color = ?,
                model_source = ?,
                model_name = ?,
                llm_raw = ?,
                updated_at = ?
            WHERE id = ?
            """,
            (
                insight.get("mood"),
                json.dumps(tags, ensure_ascii=False),
                insight.get("insight"),
                insight.get("suggestion"),
                insight.get("question"),
                insight.get("funny_comment"),
                insight.get("color") or "yellow",
                insight.get("model_source"),
                insight.get("model_name"),
                insight.get("raw"),
                now,
                note_id,
            ),
        )
    return get_note(note_id)


def delete_note(note_id: int) -> bool:
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
        return cursor.rowcount > 0


def recent_notes(limit: int = 10, exclude_note_id: int | None = None) -> list[dict[str, Any]]:
    with get_connection() as conn:
        if exclude_note_id is None:
            rows = conn.execute(
                """
                SELECT * FROM notes
                ORDER BY datetime(created_at) DESC, id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT * FROM notes
                WHERE id != ?
                ORDER BY datetime(created_at) DESC, id DESC
                LIMIT ?
                """,
                (exclude_note_id, limit),
            ).fetchall()
    return [item for item in (_row_to_dict(row) for row in rows) if item is not None]


def record_llm_run(
    note_id: int,
    provider: str,
    model_name: str | None,
    prompt_preview: str,
    raw_response: str | None,
    parsed_json: dict[str, Any] | None,
    error: str | None,
) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO llm_runs (
                note_id,
                provider,
                model_name,
                prompt_preview,
                raw_response,
                parsed_json,
                error,
                created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                note_id,
                provider,
                model_name,
                prompt_preview[:1000],
                raw_response,
                json.dumps(parsed_json, ensure_ascii=False) if parsed_json is not None else None,
                error,
                _now(),
            ),
        )


def stats() -> dict[str, Any]:
    notes = list_notes(limit=50)
    tag_counter: dict[str, int] = {}
    latest_mood = None
    for index, note in enumerate(notes):
        if index == 0:
            latest_mood = note.get("mood")
        for tag in note.get("tags", []):
            tag_counter[tag] = tag_counter.get(tag, 0) + 1
    recent_tags = [tag for tag, _ in sorted(tag_counter.items(), key=lambda item: item[1], reverse=True)[:8]]
    return {
        "total_notes": len(list_notes(limit=10000)),
        "recent_tags": recent_tags,
        "latest_mood": latest_mood,
    }
