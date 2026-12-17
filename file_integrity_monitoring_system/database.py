"""SQLite persistence for monitored files and scan history."""
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

DEFAULT_DB = Path(__file__).resolve().parent / "fim.db"

def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

class Database:
    def __init__(self, db_path=DEFAULT_DB):
        self.db_path = str(db_path)
        self.initialize()

    def connect(self):
        connection = sqlite3.connect(self.db_path, timeout=15)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize(self):
        with self.connect() as con:
            con.execute("""
                CREATE TABLE IF NOT EXISTS baselines (
                    path TEXT PRIMARY KEY,
                    sha256 TEXT NOT NULL,
                    file_size INTEGER NOT NULL,
                    modified_time REAL NOT NULL,
                    first_seen TEXT NOT NULL,
                    last_seen TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'Unchanged'
                )
            """)
            con.execute("""
                CREATE TABLE IF NOT EXISTS scan_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    scan_time TEXT NOT NULL,
                    path TEXT NOT NULL,
                    event TEXT NOT NULL,
                    old_hash TEXT,
                    new_hash TEXT,
                    details TEXT
                )
            """)
            con.execute("CREATE INDEX IF NOT EXISTS idx_events_time ON scan_events(scan_time)")

    def get_baselines(self):
        with self.connect() as con:
            return {row["path"]: dict(row) for row in con.execute("SELECT * FROM baselines")}

    def upsert_baseline(self, path, sha256, file_size, modified_time, status="Unchanged"):
        now = utc_now()
        with self.connect() as con:
            con.execute("""
                INSERT INTO baselines(path, sha256, file_size, modified_time, first_seen, last_seen, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(path) DO UPDATE SET
                    sha256=excluded.sha256,
                    file_size=excluded.file_size,
                    modified_time=excluded.modified_time,
                    last_seen=excluded.last_seen,
                    status=excluded.status
            """, (path, sha256, file_size, modified_time, now, now, status))

    def set_status(self, path, status):
        with self.connect() as con:
            con.execute("UPDATE baselines SET status=?, last_seen=? WHERE path=?",
                        (status, utc_now(), path))

    def add_event(self, path, event, old_hash=None, new_hash=None, details=""):
        with self.connect() as con:
            con.execute("""
                INSERT INTO scan_events(scan_time, path, event, old_hash, new_hash, details)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (utc_now(), path, event, old_hash, new_hash, details))

    def get_events(self, limit=500):
        with self.connect() as con:
            rows = con.execute(
                "SELECT * FROM scan_events ORDER BY id DESC LIMIT ?", (int(limit),)
            ).fetchall()
            return [dict(row) for row in rows]

    def clear_history(self):
        with self.connect() as con:
            con.execute("DELETE FROM scan_events")

    def remove_baseline(self, path):
        with self.connect() as con:
            con.execute("DELETE FROM baselines WHERE path=?", (path,))
