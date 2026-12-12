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
    """Create the feedback table if it doesn't exist yet."""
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
        conn.commit()


def add_feedback(record: dict):
    """Insert one feedback row. 'record' is a dict with the column names."""
    record.setdefault("created_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    columns = ", ".join(record.keys())
    placeholders = ", ".join(["?"] * len(record))
    with closing(get_connection()) as conn:
        conn.execute(
            f"INSERT INTO feedback ({columns}) VALUES ({placeholders})",
            list(record.values()),
        )
        conn.commit()


def get_all_feedback() -> pd.DataFrame:
    """Return all feedback as a Pandas table, newest first."""
    with closing(get_connection()) as conn:
        return pd.read_sql_query(
            "SELECT * FROM feedback ORDER BY created_at DESC", conn
        )