import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

import pandas as pd

DB_PATH = Path(__file__).parent / "data" / "feedback.db"


def get_connection():
    DB_PATH.parent.mkdir(exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init_db():
    """Create the feedback and tasks tables if they don't exist yet."""
    with closing(get_connection()) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                feedback_type TEXT,
                product TEXT,
                rating INTEGER,
                created_at TEXT,
                sentiment TEXT,
                sentiment_score REAL,
                category TEXT,
                priority TEXT,
                keywords TEXT,
                summary TEXT
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                category TEXT,
                priority TEXT,
                rice_score REAL,
                status TEXT DEFAULT 'Backlog',
                sprint TEXT DEFAULT 'Unassigned',
                created_at TEXT
            )
            """
        )
        conn.commit()


def _insert(table: str, record: dict):
    record.setdefault("created_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    columns = ", ".join(record.keys())
    placeholders = ", ".join(["?"] * len(record))
    with closing(get_connection()) as conn:
        conn.execute(
            f"INSERT INTO {table} ({columns}) VALUES ({placeholders})",
            list(record.values()),
        )
        conn.commit()


def add_feedback(record: dict):
    _insert("feedback", record)


def get_all_feedback() -> pd.DataFrame:
    with closing(get_connection()) as conn:
        return pd.read_sql_query("SELECT * FROM feedback ORDER BY created_at DESC", conn)


def clear_feedback():
    with closing(get_connection()) as conn:
        conn.execute("DELETE FROM feedback")
        conn.commit()


def add_task(record: dict):
    _insert("tasks", record)


def get_tasks() -> pd.DataFrame:
    with closing(get_connection()) as conn:
        return pd.read_sql_query("SELECT * FROM tasks ORDER BY id DESC", conn)


def update_task(task_id: int, status: str, sprint: str):
    with closing(get_connection()) as conn:
        conn.execute(
            "UPDATE tasks SET status = ?, sprint = ? WHERE id = ?",
            (status, sprint, task_id),
        )
        conn.commit()