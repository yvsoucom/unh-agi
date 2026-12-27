# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""Privacy-conscious, append-only experience memory for UNH-AGI.

Only compact run metadata and outcome evidence are stored. Raw goals, prompts,
operation inputs, outputs, credentials, and artifacts are never persisted.
Copyright (c) 2026 Lican Huang. MIT License; see LICENSE.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), default=str)


def _digest(value: Any) -> str:
    return hashlib.sha256(_canonical(value).encode("utf-8")).hexdigest()


def _clean_tags(tags) -> list[str]:
    if tags is None:
        return []
    if not isinstance(tags, (list, tuple, set)):
        raise TypeError("tags must be a list, tuple, set, or None")
    cleaned = sorted({str(tag).strip().lower()[:80] for tag in tags if str(tag).strip()})
    if len(cleaned) > 32:
        raise ValueError("at most 32 tags may be recorded")
    return cleaned


class ExperienceMemory:
    """Local SQLite experience store with thread-safe, append-only run records.

    A goal fingerprint is stored instead of goal text. Plan/output payloads are
    never persisted. Callers explicitly provide non-sensitive domain tags.
    """

    def __init__(self, database: str | Path = ":memory:"):
        self.database = str(database)
        if self.database != ":memory:":
            Path(self.database).expanduser().resolve().parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._connection = sqlite3.connect(self.database, check_same_thread=False)
        self._connection.row_factory = sqlite3.Row
        with self._lock:
            self._connection.execute("""
                CREATE TABLE IF NOT EXISTS experiences (
                    experience_id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL,
                    goal_fingerprint TEXT NOT NULL,
                    plan_fingerprint TEXT NOT NULL,
                    strategy TEXT NOT NULL,
                    domain TEXT NOT NULL,
                    tags_json TEXT NOT NULL,
                    success INTEGER NOT NULL,
                    evaluation_passed INTEGER,
                    step_count INTEGER NOT NULL,
                    replans INTEGER NOT NULL
                )
            """)
            self._connection.execute("""
                CREATE INDEX IF NOT EXISTS idx_experience_domain_strategy
                ON experiences(domain, strategy)
            """)
            self._connection.execute("""
                CREATE TABLE IF NOT EXISTS improvement_proposals (
                    proposal_id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL,
                    domain TEXT NOT NULL,
                    recommendation_json TEXT NOT NULL,
                    status TEXT NOT NULL,
                    reviewer TEXT,
                    rationale TEXT
                )
            """)
            self._connection.commit()

    def record(self, goal: dict[str, Any], plan: dict[str, Any],
               result: dict[str, Any], *, tags=None, domain: str | None = None,
               strategy: str | None = None) -> str:
        """Record outcome metadata only; never persist raw goal/plan/result data."""
        if not all(isinstance(value, dict) for value in (goal, plan, result)):
            raise TypeError("goal, plan, and result must be dictionaries")
        steps = plan.get("steps", [])
        if not isinstance(steps, list):
            raise ValueError("plan.steps must be a list")
        normalized_tags = _clean_tags(tags)
        selected_domain = str(domain or goal.get("domain_id") or
                              (normalized_tags[0] if normalized_tags else "general")).strip().lower()[:80]
        selected_strategy = str(strategy or plan.get("strategy_id") or
                                plan.get("strategy") or "unspecified").strip()[:120]
        if not selected_domain or not selected_strategy:
            raise ValueError("domain and strategy must not be empty")
        evaluation = result.get("evaluation")
        evaluation_passed = (int(evaluation.get("passed") is True)
                             if isinstance(evaluation, dict) and "passed" in evaluation else None)
        experience_id = _digest({
            "goal": _digest(goal), "plan": _digest(plan),
            "created": datetime.now(timezone.utc).isoformat(),
            "thread": threading.get_ident(),
        })
        row = (
            experience_id, datetime.now(timezone.utc).isoformat(),
            _digest(goal), _digest(plan), selected_strategy, selected_domain,
            _canonical(normalized_tags), int(result.get("success") is True),
            evaluation_passed, len(steps), max(0, int(result.get("replans", 0) or 0)),
        )
        with self._lock:
            self._connection.execute("""
                INSERT INTO experiences VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, row)
            self._connection.commit()
        return experience_id

    def query(self, *, domain: str | None = None, strategy: str | None = None,
              success: bool | None = None, limit: int = 100) -> list[dict[str, Any]]:
        if not 1 <= limit <= 1000:
            raise ValueError("limit must be between 1 and 1000")
        clauses, values = [], []
        if domain is not None:
            clauses.append("domain = ?")
            values.append(str(domain).strip().lower())
        if strategy is not None:
            clauses.append("strategy = ?")
            values.append(str(strategy).strip())
        if success is not None:
            clauses.append("success = ?")
            values.append(int(success))
        where = (" WHERE " + " AND ".join(clauses)) if clauses else ""
        with self._lock:
            rows = self._connection.execute(
                "SELECT * FROM experiences" + where + " ORDER BY created_at DESC LIMIT ?",
                (*values, limit),
            ).fetchall()
        return [{
            "experience_id": row["experience_id"], "created_at": row["created_at"],
            "goal_fingerprint": row["goal_fingerprint"], "plan_fingerprint": row["plan_fingerprint"],
            "strategy": row["strategy"], "domain": row["domain"],
            "tags": json.loads(row["tags_json"]), "success": bool(row["success"]),
            "evaluation_passed": (None if row["evaluation_passed"] is None
                                  else bool(row["evaluation_passed"])),
            "step_count": row["step_count"], "replans": row["replans"],
        } for row in rows]

    def strategy_statistics(self, *, domain: str | None = None) -> list[dict[str, Any]]:
        sql = """SELECT strategy, COUNT(*) AS samples, AVG(success) AS success_rate,
                        SUM(replans) AS total_replans
                 FROM experiences"""
        values = ()
        if domain is not None:
            sql += " WHERE domain = ?"
            values = (str(domain).strip().lower(),)
        sql += " GROUP BY strategy ORDER BY success_rate DESC, samples DESC, strategy"
        with self._lock:
            rows = self._connection.execute(sql, values).fetchall()
        return [{"strategy": row["strategy"], "samples": row["samples"],
                 "success_rate": float(row["success_rate"]),
                 "total_replans": row["total_replans"]} for row in rows]

    def save_proposal(self, domain: str, recommendation: dict[str, Any]) -> str:
        if not isinstance(recommendation, dict) or not recommendation:
            raise ValueError("recommendation must be a non-empty dictionary")
        proposal_id = _digest({"domain": domain, "recommendation": recommendation,
                               "created": datetime.now(timezone.utc).isoformat()})
        with self._lock:
            self._connection.execute("""
                INSERT INTO improvement_proposals
                (proposal_id, created_at, domain, recommendation_json, status)
                VALUES (?, ?, ?, ?, 'proposed')
            """, (proposal_id, datetime.now(timezone.utc).isoformat(),
                  str(domain).strip().lower(), _canonical(recommendation)))
            self._connection.commit()
        return proposal_id

    def review_proposal(self, proposal_id: str, *, reviewer: str, rationale: str,
                        approve: bool) -> dict[str, Any]:
        if not reviewer.strip() or not rationale.strip():
            raise ValueError("reviewer and rationale are required")
        status = "approved" if approve else "rejected"
        with self._lock:
            cursor = self._connection.execute("""
                UPDATE improvement_proposals
                SET status = ?, reviewer = ?, rationale = ?
                WHERE proposal_id = ? AND status = 'proposed'
            """, (status, reviewer.strip()[:120], rationale.strip()[:1000], proposal_id))
            self._connection.commit()
            if cursor.rowcount != 1:
                raise KeyError("proposal not found or already reviewed")
            row = self._connection.execute(
                "SELECT * FROM improvement_proposals WHERE proposal_id = ?", (proposal_id,)
            ).fetchone()
        return {"proposal_id": row["proposal_id"], "domain": row["domain"],
                "recommendation": json.loads(row["recommendation_json"]),
                "status": row["status"], "reviewer": row["reviewer"],
                "rationale": row["rationale"]}

    def proposals(self, *, status: str | None = None) -> list[dict[str, Any]]:
        with self._lock:
            if status is None:
                rows = self._connection.execute(
                    "SELECT * FROM improvement_proposals ORDER BY created_at DESC").fetchall()
            else:
                rows = self._connection.execute(
                    "SELECT * FROM improvement_proposals WHERE status = ? ORDER BY created_at DESC",
                    (status,)).fetchall()
        return [{"proposal_id": row["proposal_id"], "domain": row["domain"],
                 "recommendation": json.loads(row["recommendation_json"]),
                 "status": row["status"], "reviewer": row["reviewer"],
                 "rationale": row["rationale"]} for row in rows]

    def close(self):
        with self._lock:
            self._connection.close()


__all__ = ["ExperienceMemory"]
