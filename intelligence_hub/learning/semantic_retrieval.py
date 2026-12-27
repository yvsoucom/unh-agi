# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""Explainable lexical-semantic retrieval over approved knowledge and run metadata.

Uses a dependency-free token overlap score; this is not an embedding model.
Copyright (c) 2026 Lican Huang. MIT License; see LICENSE.
"""
from __future__ import annotations

import re
from typing import Any


def _tokens(value: str) -> set[str]:
    return {token for token in re.findall(r"[a-z0-9_]{2,}", value.lower())
            if token not in {"with", "from", "that", "this", "then", "into", "your"}}


def _score(query: set[str], fields: list[str]) -> float:
    if not query:
        return 0.0
    candidate = set().union(*(_tokens(field) for field in fields if field))
    if not candidate:
        return 0.0
    # Jaccard overlap is transparent and deterministic; no hidden model calls.
    return len(query & candidate) / len(query | candidate)


class SemanticExperienceRetriever:
    """Rank compact historical experiences by domain, strategy and explicit tags."""

    def __init__(self, memory):
        self.memory = memory

    def retrieve(self, query: str, *, domain: str | None = None,
                 successful_only: bool = True, limit: int = 10) -> list[dict[str, Any]]:
        if not isinstance(query, str) or not query.strip():
            raise ValueError("query must be a non-empty string")
        if not 1 <= limit <= 100:
            raise ValueError("limit must be between 1 and 100")
        terms = _tokens(query)
        rows = self.memory.query(domain=domain, success=True if successful_only else None, limit=1000)
        ranked = []
        for row in rows:
            score = _score(terms, [row["domain"], row["strategy"], *row["tags"]])
            if score > 0:
                ranked.append({**row, "relevance": round(score, 6),
                               "retrieval_basis": "domain/strategy/tag token overlap"})
        return sorted(ranked, key=lambda row: (-row["relevance"], not row["success"],
                                                row["experience_id"]))[:limit]


class SemanticKnowledgeRetriever:
    """Search approved knowledge only, preserving provenance in each result."""

    def __init__(self, knowledge):
        self.knowledge = knowledge

    def retrieve(self, query: str, *, domain: str | None = None, limit: int = 10):
        if not isinstance(query, str) or not query.strip():
            raise ValueError("query must be a non-empty string")
        if not 1 <= limit <= 100:
            raise ValueError("limit must be between 1 and 100")
        terms = _tokens(query)
        ranked = []
        for row in self.knowledge.search_approved(domain=domain, limit=500):
            score = _score(terms, [row["title"], row["content"], row["domain"], *row["tags"]])
            if score:
                ranked.append({**row, "relevance": round(score, 6),
                               "retrieval_basis": "approved-content token overlap"})
        return sorted(ranked, key=lambda row: (-row["relevance"], row["knowledge_id"]))[:limit]


__all__ = ["SemanticExperienceRetriever", "SemanticKnowledgeRetriever"]
