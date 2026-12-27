# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""Bounded meta-reasoning and self-evaluation for the UNH-AGI cognitive architecture.

This layer evaluates completed planning/execution episodes, records compact
reflection metadata, and proposes reviewable improvements. It never edits
plans, policies, resources, permissions, or model weights.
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


class MetaReasoningError(ValueError):
    """Invalid episode or reflection configuration."""


def _digest(value: Any) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _plan_integrity(steps: list[dict[str, Any]]) -> tuple[bool, list[str]]:
    issues = []
    ids = [step.get("step_id") for step in steps]
    if any(not isinstance(item, str) or not item for item in ids):
        issues.append("every plan step requires a non-empty step_id")
        return False, issues
    if len(ids) != len(set(ids)):
        issues.append("plan step identifiers must be unique")
        return False, issues
    known = set(ids)
    dependencies = {}
    for step in steps:
        deps = step.get("depends_on", [])
        if not isinstance(deps, list) or any(dep not in known for dep in deps):
            issues.append(f"step {step['step_id']} has invalid dependencies")
            continue
        if step["step_id"] in deps:
            issues.append(f"step {step['step_id']} depends on itself")
        dependencies[step["step_id"]] = set(deps)
    if issues:
        return False, issues
    remaining = {key: set(value) for key, value in dependencies.items()}
    completed = set()
    while remaining:
        ready = sorted(key for key, deps in remaining.items() if deps <= completed)
        if not ready:
            issues.append("plan dependency graph contains a cycle")
            break
        for key in ready:
            completed.add(key)
            remaining.pop(key)
    return not issues, issues


class CognitiveArchitecture:
    """A bounded meta-cognitive layer over existing UNH-AGI subsystems.

    Collaborators are optional and injected: experience_retriever,
    knowledge_retriever, strategic_learner, and discovery_workbench. The
    architecture consumes their read/recommendation interfaces only.
    """

    def __init__(self, database: str | Path = ":memory__", *,
                 experience_retriever=None, knowledge_retriever=None,
                 strategic_learner=None, discovery_workbench=None,
                 max_reflection_depth: int = 2):
        if not isinstance(max_reflection_depth, int) or not 0 <= max_reflection_depth <= 5:
            raise ValueError("max_reflection_depth must be between 0 and 5")
        self.database = str(database)
        if self.database != ":memory:":
            Path(self.database).expanduser().resolve().parent.mkdir(parents=True, exist_ok=True)
        self.experience_retriever = experience_retriever
        self.knowledge_retriever = knowledge_retriever
        self.strategic_learner = strategic_learner
        self.discovery_workbench = discovery_workbench
        self.max_reflection_depth = max_reflection_depth
        self._lock = threading.RLock()
        self._db = sqlite3.connect(self.database, check_same_thread=False)
        self._db.row_factory = sqlite3.Row
        with self._lock:
            self._db.execute("""
                CREATE TABLE IF NOT EXISTS cognitive_reviews (
                    review_id TEXT PRIMARY KEY, created_at TEXT NOT NULL,
                    domain TEXT NOT NULL, goal_fingerprint TEXT NOT NULL,
                    plan_fingerprint TEXT NOT NULL, execution_fingerprint TEXT NOT NULL,
                    score REAL, status TEXT NOT NULL, findings_json TEXT NOT NULL,
                    recommendations_json TEXT NOT NULL, reflection_depth INTEGER NOT NULL
                )
            """)
            self._db.execute("CREATE INDEX IF NOT EXISTS idx_cognitive_domain ON cognitive_reviews(domain, created_at)")
            self._db.commit()

    def assess(self, goal: dict[str, Any], plan: dict[str, Any],
               execution: dict[str, Any], *, domain: str | None = None,
               task_tags: list[str] | None = None) -> dict[str, Any]:
        """Evaluate one completed episode and persist fingerprints, not payloads."""
        if not all(isinstance(item, dict) for item in (goal, plan, execution)):
            raise MetaReasoningError("goal, plan and execution must be dictionaries")
        steps = plan.get("steps")
        if not isinstance(steps, list) or any(not isinstance(step, dict) for step in steps):
            raise MetaReasoningError("plan.steps must be a list of dictionaries")
        valid_plan, plan_issues = _plan_integrity(steps)
        trace = execution.get("trace", [])
        if not isinstance(trace, list):
            raise MetaReasoningError("execution.trace must be a list")
        statuses = [item.get("status") for item in trace if isinstance(item, dict)]
        attempted = len(statuses)
        succeeded = sum(status == "succeeded" for status in statuses)
        reliability = succeeded / attempted if attempted else None
        evaluation = execution.get("evaluation")
        goal_alignment = (1.0 if isinstance(evaluation, dict) and evaluation.get("passed") is True
                          else 0.0 if isinstance(evaluation, dict) and evaluation.get("passed") is False
                          else None)
        replans = max(0, int(execution.get("replans", 0) or 0))
        dimensions = {
            "plan_integrity": 1.0 if valid_plan else 0.0,
            "execution_reliability": reliability,
            "goal_alignment": goal_alignment,
            "adaptation_efficiency": 1.0 / (1.0 + replans),
            "evaluation_coverage": 1.0 if isinstance(evaluation, dict) and "passed" in evaluation else 0.0,
        }
        available = [value for value in dimensions.values() if value is not None]
        score = round(sum(available) / len(available), 4) if available else None
        findings = []
        if not valid_plan:
            findings.extend(plan_issues)
        if execution.get("success") is not True:
            findings.append("episode did not report successful completion")
        if evaluation is None:
            findings.append("goal evaluation evidence is missing")
        if attempted == 0:
            findings.append("execution trace is empty; reliability cannot be assessed")
        if replans > 1:
            findings.append("multiple replans indicate possible planning instability")
        if reliability is not None and reliability < 1:
            findings.append("one or more traced execution steps did not succeed")
        if not findings:
            findings.append("no structural issue detected by the configured checks")
        status = ("insufficient_evidence" if score is None or attempted == 0
                  else "strong" if score >= 0.85 and execution.get("success") is True
                  else "mixed" if score >= 0.6 else "weak")
        recommendation = []
        if not valid_plan:
            recommendation.append("repair dependency references and cycle structure before execution")
        if reliability is not None and reliability < 1:
            recommendation.append("inspect failed step traces and consider a bounded alternative plan")
        if evaluation is None:
            recommendation.append("add an explicit goal-level evaluator with observable acceptance criteria")
        if replans > 1:
            recommendation.append("review decomposition quality and constrain repeated replanning")
        if not recommendation:
            recommendation.append("retain the current approach provisionally and validate on held-out tasks")
        reflection_layers = [{
            "depth": 0, "focus": "episode_diagnosis",
            "findings": findings,
        }]
        for level in range(1, self.max_reflection_depth + 1):
            prior = reflection_layers[-1]
            checks = {
                "recommendations_present": bool(recommendation),
                "recommendations_traceable_to_findings": bool(findings),
                "recommendations_remain_advisory": True,
            }
            reflection_layers.append({
                "depth": level, "focus": "critique_of_prior_reflection",
                "checks": checks,
                "finding": ("reflection is bounded and recommendations remain advisory"
                            if all(checks.values()) else
                            "reflection needs stronger evidence or clearer recommendations"),
            })
            if all(checks.values()):
                break
        depth = reflection_layers[-1]["depth"]
        reflection = {
            "depth": depth, "max_depth": self.max_reflection_depth,
            "stopping_reason": "stable_advisory_reflection" if depth else "depth_limit_zero",
            "layers": reflection_layers,
            "critique": " ".join(findings),
            "recommendations": recommendation,
            "autonomous_change_performed": False,
        }
        selected_domain = str(domain or goal.get("domain_id") or "general").strip().lower()[:80]
        review_id = _digest({
            "goal": _digest(goal), "plan": _digest(plan), "execution": _digest(execution),
            "created": datetime.now(timezone.utc).isoformat(),
        })
        record = {
            "review_id": review_id, "domain": selected_domain, "status": status,
            "score": score, "dimensions": dimensions, "findings": findings,
            "recommendations": recommendation, "reflection": reflection,
            "evidence": {
                "goal_fingerprint": _digest(goal), "plan_fingerprint": _digest(plan),
                "execution_fingerprint": _digest(execution),
                "step_count": len(steps), "trace_count": attempted,
                "successful_trace_count": succeeded, "replans": replans,
            },
            "collaborator_insights": {},
            "limitations": [
                "Scores are deterministic heuristic diagnostics, not calibrated intelligence measures.",
                "A successful trace does not establish semantic correctness or user satisfaction.",
                "Historical associations and retrieved text may be incomplete or confounded.",
                "No plan, policy, code, permission, resource manifest or model weight is changed.",
            ],
        }
        query = " ".join([selected_domain, *(task_tags or [])])
        if self.experience_retriever is not None and query.strip():
            try:
                record["collaborator_insights"]["similar_experiences"] = [
                    {"experience_id": item["experience_id"], "relevance": item["relevance"]}
                    for item in self.experience_retriever.retrieve(query, limit=5)
                ]
            except Exception as exc:
                record["collaborator_insights"]["experience_retrieval_error"] = str(exc)[:200]
        if self.knowledge_retriever is not None and query.strip():
            try:
                record["collaborator_insights"]["approved_knowledge"] = [
                    {"knowledge_id": item["knowledge_id"], "title": item["title"],
                     "relevance": item["relevance"]}
                    for item in self.knowledge_retriever.retrieve(query, domain=selected_domain, limit=5)
                ]
            except Exception as exc:
                record["collaborator_insights"]["knowledge_retrieval_error"] = str(exc)[:200]
        if self.strategic_learner is not None:
            try:
                record["collaborator_insights"]["strategy_analysis"] = self.strategic_learner.analyze(domain=selected_domain)
            except Exception as exc:
                record["collaborator_insights"]["strategy_analysis_error"] = str(exc)[:200]
        if self.discovery_workbench is not None:
            try:
                record["collaborator_insights"]["hypotheses"] = self.discovery_workbench.generate_hypotheses(
                    domain=selected_domain, research_question="Which reasoning or planning choices improve evaluated outcomes?"
                )
            except Exception as exc:
                record["collaborator_insights"]["hypothesis_error"] = str(exc)[:200]
        with self._lock:
            self._db.execute("""
                INSERT INTO cognitive_reviews
                (review_id, created_at, domain, goal_fingerprint, plan_fingerprint,
                 execution_fingerprint, score, status, findings_json,
                 recommendations_json, reflection_depth)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (review_id, datetime.now(timezone.utc).isoformat(), selected_domain,
                  record["evidence"]["goal_fingerprint"], record["evidence"]["plan_fingerprint"],
                  record["evidence"]["execution_fingerprint"], score, status,
                  json.dumps(findings), json.dumps(recommendation), depth))
            self._db.commit()
        return record

    def history(self, *, domain: str | None = None, limit: int = 100) -> list[dict[str, Any]]:
        if not 1 <= limit <= 500:
            raise ValueError("limit must be between 1 and 500")
        sql = "SELECT * FROM cognitive_reviews"
        args = []
        if domain is not None:
            sql += " WHERE domain=?"
            args.append(domain.strip().lower())
        sql += " ORDER BY created_at DESC LIMIT ?"
        args.append(limit)
        with self._lock:
            rows = self._db.execute(sql, args).fetchall()
        return [{
            "review_id": row["review_id"], "created_at": row["created_at"],
            "domain": row["domain"], "score": row["score"], "status": row["status"],
            "goal_fingerprint": row["goal_fingerprint"],
            "plan_fingerprint": row["plan_fingerprint"],
            "execution_fingerprint": row["execution_fingerprint"],
            "findings": json.loads(row["findings_json"]),
            "recommendations": json.loads(row["recommendations_json"]),
            "reflection_depth": row["reflection_depth"],
        } for row in rows]

    def close(self):
        with self._lock:
            self._db.close()


__all__ = ["CognitiveArchitecture", "MetaReasoningError"]
