"""
Lightweight local history storage using SQLite.

Only a filename, timestamp, predicted specialty/category, entity count, and
a short result summary are stored by default -- NOT the full report text --
per the app's privacy requirements (see config.STORE_FULL_TEXT_IN_HISTORY).

Every function catches its own DB errors and returns a safe default
(empty list / False / None) rather than raising, so a database problem
never crashes the app.
"""

import sqlite3
from contextlib import contextmanager
from datetime import datetime
from typing import Optional

from src.config import DB_PATH, STORE_FULL_TEXT_IN_HISTORY


@contextmanager
def _connect():
    conn = None
    try:
        conn = sqlite3.connect(str(DB_PATH))
        conn.row_factory = sqlite3.Row
        yield conn
        conn.commit()
    finally:
        if conn is not None:
            conn.close()


def init_db() -> bool:
    try:
        with _connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS reports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    filename TEXT NOT NULL,
                    uploaded_at TEXT NOT NULL,
                    prediction TEXT,
                    confidence REAL,
                    entity_count INTEGER,
                    word_count INTEGER,
                    summary TEXT,
                    full_text TEXT
                )
            """)
        return True
    except Exception:
        return False


def add_report(
    filename: str,
    prediction: Optional[str],
    confidence: Optional[float],
    entity_count: int,
    word_count: int,
    summary: str,
    full_text: Optional[str] = None,
) -> Optional[int]:
    try:
        with _connect() as conn:
            cur = conn.execute(
                """INSERT INTO reports
                   (filename, uploaded_at, prediction, confidence, entity_count, word_count, summary, full_text)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    filename,
                    datetime.now().isoformat(timespec="seconds"),
                    prediction,
                    confidence,
                    entity_count,
                    word_count,
                    summary,
                    full_text if STORE_FULL_TEXT_IN_HISTORY else None,
                ),
            )
            return cur.lastrowid
    except Exception:
        return None


def get_all_reports() -> list:
    try:
        with _connect() as conn:
            rows = conn.execute("SELECT * FROM reports ORDER BY uploaded_at DESC").fetchall()
            return [dict(r) for r in rows]
    except Exception:
        return []


def get_report(report_id: int) -> Optional[dict]:
    try:
        with _connect() as conn:
            row = conn.execute("SELECT * FROM reports WHERE id = ?", (report_id,)).fetchone()
            return dict(row) if row else None
    except Exception:
        return None


def delete_report(report_id: int) -> bool:
    try:
        with _connect() as conn:
            conn.execute("DELETE FROM reports WHERE id = ?", (report_id,))
        return True
    except Exception:
        return False
