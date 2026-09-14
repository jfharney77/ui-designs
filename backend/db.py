"""SQLite storage for the intake service. stdlib sqlite3 keeps the dependency set small."""
import json
import os
import sqlite3
import uuid
from datetime import datetime, timezone

DB_PATH = os.environ.get("INTAKE_DB", os.path.join(os.path.dirname(__file__), "intakes.db"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS intakes (
  id TEXT PRIMARY KEY,
  title TEXT NOT NULL,
  created_at TEXT NOT NULL,
  completed_at TEXT,
  status TEXT NOT NULL DEFAULT 'submitted',
  submitted_by TEXT NOT NULL DEFAULT 'dev',
  steps TEXT NOT NULL DEFAULT '[]',
  payload TEXT NOT NULL DEFAULT '{}'
);
CREATE TABLE IF NOT EXISTS contracts (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  intake_id TEXT NOT NULL REFERENCES intakes(id),
  name TEXT NOT NULL,
  description TEXT NOT NULL,
  latency_ms REAL NOT NULL,
  ucr REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS audit_events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  intake_id TEXT NOT NULL REFERENCES intakes(id),
  at TEXT NOT NULL,
  actor TEXT NOT NULL,
  action TEXT NOT NULL,
  detail TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS notification_targets (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  kind TEXT NOT NULL CHECK (kind IN ('email','webhook')),
  address TEXT NOT NULL,
  secret TEXT NOT NULL DEFAULT '',
  active INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS notification_jobs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  intake_id TEXT NOT NULL REFERENCES intakes(id),
  target_id INTEGER NOT NULL REFERENCES notification_targets(id),
  event TEXT NOT NULL DEFAULT 'intake.submitted',
  state TEXT NOT NULL DEFAULT 'pending',
  attempts INTEGER NOT NULL DEFAULT 0,
  last_error TEXT NOT NULL DEFAULT '',
  next_attempt_at TEXT NOT NULL,
  created_at TEXT NOT NULL
);
"""


def now_iso():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# Columns added after the first schema shipped: (table, column, DDL).
MIGRATIONS = [
    ("intakes", "payload", "ALTER TABLE intakes ADD COLUMN payload TEXT NOT NULL DEFAULT '{}'"),
]

# Top-level keys of the wizard payload that live in their own columns/tables;
# everything else (ideation, stakeholders, signoff, pathdecision, comments,
# intake_type, and any extra keys) is kept verbatim in intakes.payload.
_COLUMN_KEYS = {"completedAt", "steps", "contracts", "title"}


def init_db():
    with connect() as conn:
        conn.executescript(SCHEMA)
        for table, column, ddl in MIGRATIONS:
            existing = {r["name"] for r in conn.execute(f"PRAGMA table_info({table})")}
            if column not in existing:
                conn.execute(ddl)


def create_intake(payload: dict, submitted_by: str) -> dict:
    intake_id = str(uuid.uuid4())
    contracts = payload.get("contracts", [])
    title = payload.get("title") or (contracts[0]["name"] if contracts else "Untitled intake")
    with connect() as conn:
        conn.execute(
            "INSERT INTO intakes (id, title, created_at, completed_at, status, submitted_by, steps, payload)"
            " VALUES (?,?,?,?,?,?,?,?)",
            (intake_id, title, now_iso(), payload.get("completedAt"), "submitted",
             submitted_by, json.dumps(payload.get("steps", [])),
             json.dumps({k: v for k, v in payload.items() if k not in _COLUMN_KEYS})),
        )
        for c in contracts:
            conn.execute(
                "INSERT INTO contracts (intake_id, name, description, latency_ms, ucr) VALUES (?,?,?,?,?)",
                (intake_id, c["name"], c["description"], c["latency_ms"], c["ucr"]),
            )
        conn.execute(
            "INSERT INTO audit_events (intake_id, at, actor, action, detail) VALUES (?,?,?,?,?)",
            (intake_id, now_iso(), submitted_by, "created", "intake submitted"),
        )
    return get_intake(intake_id)


def _intake_row_to_dict(conn, row) -> dict:
    contracts = [dict(c) for c in conn.execute(
        "SELECT name, description, latency_ms, ucr FROM contracts WHERE intake_id = ? ORDER BY id", (row["id"],))]
    return {
        **json.loads(row["payload"] or "{}"),
        "id": row["id"],
        "title": row["title"],
        "submitted_at": row["created_at"],
        "completed_at": row["completed_at"],
        "status": row["status"],
        "submitted_by": row["submitted_by"],
        "steps": json.loads(row["steps"]),
        "contracts": contracts,
    }


def list_intakes(limit: int = 50, offset: int = 0, include_archived: bool = False) -> list:
    q = "SELECT * FROM intakes"
    if not include_archived:
        q += " WHERE status != 'archived'"
    q += " ORDER BY created_at DESC LIMIT ? OFFSET ?"
    with connect() as conn:
        return [_intake_row_to_dict(conn, r) for r in conn.execute(q, (limit, offset))]


def get_intake(intake_id: str):
    with connect() as conn:
        row = conn.execute("SELECT * FROM intakes WHERE id = ?", (intake_id,)).fetchone()
        if row is None:
            return None
        record = _intake_row_to_dict(conn, row)
        record["audit"] = [dict(e) for e in conn.execute(
            "SELECT at, actor, action, detail FROM audit_events WHERE intake_id = ? ORDER BY id", (intake_id,))]
        return record


def set_status(intake_id: str, status: str):
    with connect() as conn:
        conn.execute("UPDATE intakes SET status = ? WHERE id = ?", (status, intake_id))


def add_audit(intake_id: str, actor: str, action: str, detail: str = ""):
    with connect() as conn:
        conn.execute(
            "INSERT INTO audit_events (intake_id, at, actor, action, detail) VALUES (?,?,?,?,?)",
            (intake_id, now_iso(), actor, action, detail),
        )
