import json
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_DB = Path("memory") / "research.sqlite3"


def objective_key(objective):
    return " ".join(objective.casefold().split())


def connect(db_path):
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.execute("""
        CREATE TABLE IF NOT EXISTS research_runs (
            id INTEGER PRIMARY KEY,
            objective TEXT NOT NULL,
            objective_key TEXT NOT NULL,
            created_at TEXT NOT NULL,
            evidence_json TEXT NOT NULL,
            queries_json TEXT NOT NULL,
            report_path TEXT NOT NULL
        )
    """)
    return connection


def save_run(result, report_path, db_path=DEFAULT_DB):
    with closing(connect(db_path)) as connection, connection:
        cursor = connection.execute(
            """INSERT INTO research_runs
               (objective, objective_key, created_at, evidence_json,
                queries_json, report_path)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (
                result["objective"],
                objective_key(result["objective"]),
                datetime.now(timezone.utc).isoformat(),
                json.dumps(result["evidence"]),
                json.dumps(result["completed_queries"]),
                str(report_path),
            ),
        )
        return cursor.lastrowid


def load_latest_run(objective, db_path=DEFAULT_DB):
    with closing(connect(db_path)) as connection:
        row = connection.execute(
            """SELECT evidence_json, queries_json, report_path
               FROM research_runs WHERE objective_key = ?
               ORDER BY id DESC LIMIT 1""",
            (objective_key(objective),),
        ).fetchone()
    if row is None:
        return None
    return {
        "evidence": json.loads(row[0]),
        "completed_queries": json.loads(row[1]),
        "report_path": row[2],
    }


def list_recent_runs(db_path=DEFAULT_DB, limit=20):
    if not Path(db_path).is_file():
        return []
    with closing(connect(db_path)) as connection:
        rows = connection.execute(
            """SELECT id, objective, created_at, report_path
               FROM research_runs ORDER BY id DESC LIMIT ?""",
            (limit,),
        ).fetchall()
    return [
        {"id": row[0], "objective": row[1], "created_at": row[2],
         "report_path": row[3]}
        for row in rows
    ]
