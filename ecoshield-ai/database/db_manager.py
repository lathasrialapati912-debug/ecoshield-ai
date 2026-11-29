"""SQLite storage for anonymized community progress."""

import math
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import TypedDict

from utils.validators import clean_text

MAX_ESTIMATE_KG_CO2 = 1_000_000.0


class PopularAction(TypedDict):
    action_name: str
    count: int


class CommunityStats(TypedDict):
    total_actions: int
    households: int
    estimated_co2_kg: float
    popular: list[PopularAction]


def get_connection(database_path: Path) -> sqlite3.Connection:
    database_path = Path(database_path)
    database_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(database_path, timeout=10)
    connection.execute("PRAGMA busy_timeout = 10000")
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA journal_mode = WAL")
    connection.execute("PRAGMA synchronous = NORMAL")
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database(database_path: Path) -> None:
    """Create required tables when they do not exist."""
    with get_connection(database_path) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS actions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                action_name TEXT NOT NULL,
                category TEXT NOT NULL,
                estimated_kg_co2 REAL NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS households (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                participant_id TEXT NOT NULL UNIQUE,
                created_at TEXT NOT NULL
            )
            """
        )
        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_actions_action_name ON actions(action_name)"
        )
        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_actions_created_at ON actions(created_at)"
        )


def record_action(
    database_path: Path, action_name: str, category: str, estimated_kg_co2: float
) -> int:
    action_name = clean_text(action_name, 120)
    category = clean_text(category, 60)
    if not action_name or not category:
        raise ValueError("Action name and category are required.")
    if (
        isinstance(estimated_kg_co2, bool)
        or not isinstance(estimated_kg_co2, (int, float))
        or not math.isfinite(estimated_kg_co2)
        or estimated_kg_co2 < 0
    ):
        raise ValueError("Estimated emissions must be a finite, non-negative number.")
    if estimated_kg_co2 > MAX_ESTIMATE_KG_CO2:
        raise ValueError("Estimated emissions exceed the supported maximum.")
    with get_connection(database_path) as connection:
        cursor = connection.execute(
            "INSERT INTO actions (action_name, category, estimated_kg_co2, created_at) "
            "VALUES (?, ?, ?, ?)",
            (
                action_name.strip(),
                category.strip(),
                float(estimated_kg_co2),
                datetime.now().isoformat(timespec="minutes"),
            ),
        )
        return int(cursor.lastrowid)


def register_household(database_path: Path, participant_id: str) -> bool:
    participant_id = clean_text(participant_id, 100)
    if not participant_id:
        raise ValueError("Participant identifier is required.")
    with get_connection(database_path) as connection:
        cursor = connection.execute(
            "INSERT OR IGNORE INTO households (participant_id, created_at) VALUES (?, ?)",
            (participant_id.strip(), datetime.now().isoformat(timespec="minutes")),
        )
        return cursor.rowcount > 0


def get_community_stats(database_path: Path) -> CommunityStats:
    with get_connection(database_path) as connection:
        action_row = connection.execute(
            "SELECT COUNT(*) AS total_actions, "
            "COALESCE(SUM(estimated_kg_co2), 0) AS total_co2 "
            "FROM actions"
        ).fetchone()
        household_row = connection.execute(
            "SELECT COUNT(*) AS households FROM households"
        ).fetchone()
        popular_rows = connection.execute(
            "SELECT action_name, COUNT(*) AS count "
            "FROM actions GROUP BY action_name ORDER BY count DESC LIMIT 5"
        ).fetchall()
    return {
        "total_actions": int(action_row["total_actions"]),
        "households": int(household_row["households"]),
        "estimated_co2_kg": round(float(action_row["total_co2"]), 2),
        "popular": [
            {"action_name": str(row["action_name"]), "count": int(row["count"])}
            for row in popular_rows
        ],
    }
