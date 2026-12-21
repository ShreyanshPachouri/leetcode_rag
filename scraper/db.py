import sqlite3
from pathlib import Path

from schema import SCHEMA

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "leetcode.db"


def connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA)
    return conn


if __name__ == "__main__":
    conn = connect()
    rows = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
    ).fetchall()
    print("DB:", DB_PATH)
    print("Tables:", [r[0] for r in rows])