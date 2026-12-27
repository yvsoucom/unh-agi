# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""Provenance-first knowledge intake with quarantine and explicit review.

The component accepts material supplied by an approved caller; it does not crawl
the network, execute retrieved instructions, or treat unreviewed material as truth.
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


class KnowledgeAcquisitionError(ValueError):
    """Knowledge candidate is incomplete or violates intake requirements."""


class KnowledgeAcquisition:
    """Local provenance ledger for externally supplied knowledge candidates."""

    def __init__(self, database: str | Path = ":memory:"):
        self.database = str(database)
        if self.database != ":memory:":
            Path(self.database).expanduser().resolve().parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._db = sqlite3.connect(self.database, check_same_thread=False)
        self._db.row_factory = sqlite3.Row
        with self._lock:
            self._db.execute("""
                CREATE TABLE IF NOT EXISTS knowledge (
                    knowledge_id TEXT PRIMARY KEY, title TEXT NOT NULL,
                    content TEXT NOT NULL, source_uri TEXT NOT NULL,
                    source_type TEXT NOT NULL, license TEXT NOT NULL,
                    content_hash TEXT NOT NULL, domain TEXT NOT NULL,
                    tags_json TEXT NOT NULL, status TEXT NOT NULL,
                    reviewer TEXT, rationale TEXT, created_at TEXT NOT NULL
                )
            """)
            self._db.execute("CREATE INDEX IF NOT EXISTS idx_knowledge_status_domain ON knowledge(status, domain)")
            self._db.commit()

    def acquire(self, candidate: dict[str, Any]) -> dict[str, Any]:
        """Quarantine a candidate. Required provenance is never inferred."""
        required = ("title", "content", "source_uri", "source_type", "license")
        if not isinstance(candidate, dict) or any(
            not isinstance(candidate.get(key), str) or not candidate[key].strip()
            for key in required
        ):
            raise KnowledgeAcquisitionError(
                "candidate requires non-empty title, content, source_uri, source_type, and license"
            )
        content = candidate["content"].strip()
        if len(content) > 200_000:
            raise KnowledgeAcquisitionError("knowledge content exceeds 200000 characters")
        tags = candidate.get("tags", [])
        if not isinstance(tags, (list, tuple)) or len(tags) > 32:
            raise KnowledgeAcquisitionError("tags must be a list or tuple of at most 32 items")
        clean_tags = sorted({str(tag).strip().lower()[:80] for tag in tags if str(tag).strip()})
        domain = str(candidate.get("domain", "general")).strip().lower()[:80]
        if not domain:
            raise KnowledgeAcquisitionError("domain must not be empty")
        digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
        identity = hashlib.sha256(
            (candidate["source_uri"].strip() + digest).encode("utf-8")
        ).hexdigest()
        with self._lock:
            self._db.execute("""
                INSERT OR IGNORE INTO knowledge
                (knowledge_id,title,content,source_uri,source_type,license,content_hash,
                 domain,tags_json,status,created_at)
                VALUES (?,?,?,?,?,?,?,?,?,'pending_review',?)
            """, (identity, candidate["title"].strip()[:240], content,
                  candidate["source_uri"].strip()[:2000], candidate["source_type"].strip()[:80],
                  candidate["license"].strip()[:160], digest, domain,
                  json.dumps(clean_tags), datetime.now(timezone.utc).isoformat()))
            self._db.commit()
            row = self._db.execute("SELECT * FROM knowledge WHERE knowledge_id=?", (identity,)).fetchone()
        return self._public(row)

    @staticmethod
    def _public(row):
        return {key: row[key] for key in (
            "knowledge_id", "title", "source_uri", "source_type", "license",
            "content_hash", "domain", "status", "reviewer", "rationale", "created_at"
        )} | {"tags": json.loads(row["tags_json"])}

    def review(self, knowledge_id: str, *, reviewer: str, rationale: str,
               approve: bool) -> dict[str, Any]:
        if not reviewer.strip() or not rationale.strip():
            raise KnowledgeAcquisitionError("reviewer and rationale are required")
        status = "approved" if approve else "rejected"
        with self._lock:
            cursor = self._db.execute("""
                UPDATE knowledge SET status=?, reviewer=?, rationale=?
                WHERE knowledge_id=? AND status='pending_review'
            """, (status, reviewer.strip()[:120], rationale.strip()[:1000], knowledge_id))
            self._db.commit()
            if cursor.rowcount != 1:
                raise KeyError("knowledge item not found or already reviewed")
            row = self._db.execute("SELECT * FROM knowledge WHERE knowledge_id=?", (knowledge_id,)).fetchone()
        return self._public(row)

    def search_approved(self, *, domain: str | None = None, limit: int = 100):
        if not 1 <= limit <= 500:
            raise ValueError("limit must be between 1 and 500")
        sql, args = "SELECT * FROM knowledge WHERE status='approved'", []
        if domain is not None:
            sql += " AND domain=?"
            args.append(domain.strip().lower())
        sql += " ORDER BY created_at DESC LIMIT ?"
        args.append(limit)
        with self._lock:
            rows = self._db.execute(sql, args).fetchall()
        return [{**self._public(row), "content": row["content"]} for row in rows]

    def close(self):
        with self._lock:
            self._db.close()


__all__ = ["KnowledgeAcquisition", "KnowledgeAcquisitionError"]
