from pathlib import Path
import sqlite3


def get_db_connection() -> sqlite3.Connection:
    db_path = Path(__file__).resolve().parent.parent / "database" / "nutrition.db"
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn
