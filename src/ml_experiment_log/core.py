"""Lightweight SQLite experiment tracker."""

from __future__ import annotations

import hashlib
import json
import sqlite3
import time
from pathlib import Path


def file_sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


class ExperimentLog:
    def __init__(self, db_path):
        self.db_path = str(db_path)
        if self.db_path != ":memory:":
            Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute(
            "CREATE TABLE IF NOT EXISTS runs ("
            " id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,"
            " params TEXT NOT NULL, metrics TEXT NOT NULL, tags TEXT NOT NULL,"
            " status TEXT NOT NULL, artifact_hash TEXT, created_at REAL NOT NULL)"
        )
        self.conn.commit()

    def close(self):
        self.conn.close()

    def log_run(
        self,
        name,
        params=None,
        metrics=None,
        tags=(),
        status="finished",
        artifact_path=None,
        now=None,
    ):
        artifact_hash = file_sha256(artifact_path) if artifact_path else None
        cursor = self.conn.execute(
            "INSERT INTO runs(name, params, metrics, tags, status, artifact_hash, created_at) "
            "VALUES(?, ?, ?, ?, ?, ?, ?)",
            (
                str(name),
                json.dumps(params or {}, sort_keys=True),
                json.dumps(metrics or {}, sort_keys=True),
                ",".join(tags),
                status,
                artifact_hash,
                time.time() if now is None else float(now),
            ),
        )
        self.conn.commit()
        return cursor.lastrowid

    def _to_dict(self, row):
        return {
            "id": row["id"],
            "name": row["name"],
            "params": json.loads(row["params"]),
            "metrics": json.loads(row["metrics"]),
            "tags": [t for t in row["tags"].split(",") if t],
            "status": row["status"],
            "artifact_hash": row["artifact_hash"],
            "created_at": row["created_at"],
        }

    def list_runs(self, status=None, tag=None):
        query = "SELECT * FROM runs"
        clauses, args = [], []
        if status:
            clauses.append("status = ?")
            args.append(status)
        if clauses:
            query += " WHERE " + " AND ".join(clauses)
        query += " ORDER BY id"
        rows = [self._to_dict(r) for r in self.conn.execute(query, args).fetchall()]
        if tag:
            rows = [r for r in rows if tag in r["tags"]]
        return rows

    def get(self, run_id):
        row = self.conn.execute("SELECT * FROM runs WHERE id = ?", (run_id,)).fetchone()
        return self._to_dict(row) if row else None

    def best_run(self, metric, mode="max"):
        candidates = [r for r in self.list_runs() if metric in r["metrics"]]
        if not candidates:
            return None

        def key(run):
            return run["metrics"][metric]

        return max(candidates, key=key) if mode == "max" else min(candidates, key=key)

    def compare(self, run_ids):
        return [self.get(i) for i in run_ids]
