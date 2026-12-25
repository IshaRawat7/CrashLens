import sqlite3
import json
from pathlib import Path
from datetime import datetime, timezone
import os

DB_PATH = Path(
    os.getenv(
        "CRASHLENS_DB_PATH",
        str(Path(__file__).resolve().parent.parent / "data" / "crashlens.db")
    )
)
def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(
        DB_PATH,
        timeout=10,
        check_same_thread=False
    )
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS log_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                level TEXT NOT NULL,
                service TEXT,
                message TEXT NOT NULL,
                source TEXT
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                severity TEXT NOT NULL,
                title TEXT NOT NULL,
                message TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS risk_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                risk_score REAL NOT NULL,
                risk_level TEXT NOT NULL,
                cpu_percent REAL,
                memory_percent REAL,
                error_count INTEGER
            )
        """)


def save_event(event):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO log_events
            (timestamp, level, service, message, source)
            VALUES (?, ?, ?, ?, ?)
        """, (
            event.get("timestamp"),
            event.get("level", "UNKNOWN"),
            event.get("service", "unknown"),
            event.get("message", ""),
            event.get("source", "live")
        ))


def save_alert(severity, title, message):
    timestamp = datetime.now(timezone.utc).isoformat()

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO alerts (timestamp, severity, title, message)
            VALUES (?, ?, ?, ?)
        """, (timestamp, severity, title, message))


def save_risk(risk):
    timestamp = datetime.now(timezone.utc).isoformat()

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO risk_history
            (timestamp, risk_score, risk_level, cpu_percent,
             memory_percent, error_count)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            timestamp,
            risk["score"],
            risk["level"],
            risk["cpu"],
            risk["memory"],
            risk["error_count"]
        ))


def get_recent_events(limit=100):
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT * FROM log_events
            ORDER BY id DESC
            LIMIT ?
        """, (limit,)).fetchall()

    return [dict(row) for row in rows]


def get_recent_alerts(limit=50):
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT * FROM alerts
            ORDER BY id DESC
            LIMIT ?
        """, (limit,)).fetchall()

    return [dict(row) for row in rows]


def get_risk_history(limit=100):
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT * FROM risk_history
            ORDER BY id DESC
            LIMIT ?
        """, (limit,)).fetchall()

    return [dict(row) for row in rows]


def get_event_counts():
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT level, COUNT(*) AS total
            FROM log_events
            GROUP BY level
        """).fetchall()

    return {row["level"]: row["total"] for row in rows}