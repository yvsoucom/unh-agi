# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""Structured hypothesis generation and human-governed experiment design.

This module produces testable proposals from explicit evidence metadata. It does
not autonomously run experiments, assert discoveries, or modify system policy.
Copyright (c) 2026 Lican Huang. MIT License; see LICENSE.
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class ScientificDiscoveryError(ValueError):
    """A hypothesis or experiment specification is invalid."""


def _id(payload: Any) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _words(value: str) -> set[str]:
    return set(re.findall(r"[a-z0-9_]{2,}", value.lower()))


class ScientificDiscoveryWorkbench:
    """Generate falsifiable hypotheses and persist reviewable experiment protocols.

    Inputs are supplied by callers or retrieved from existing UNH-AGI memory.
    Generated hypotheses are candidate explanations, not verified facts.
    """

    def __init__(self, memory, database: str | Path = ":memory:"):
        self.memory = memory
        self.database = str(database)
        if self.database != ":memory:":
            Path(self.database).expanduser().resolve().parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._db = sqlite3.connect(self.database, check_same_thread=False)
        self._db.row_factory = sqlite3.Row
        with self._lock:
            self._db.execute("""
                CREATE TABLE IF NOT EXISTS experiments (
                    experiment_id TEXT PRIMARY KEY, created_at TEXT NOT NULL,
                    domain TEXT NOT NULL, hypothesis_json TEXT NOT NULL,
                    design_json TEXT NOT NULL, status TEXT NOT NULL,
                    review_json TEXT, result_json TEXT
                )
            """)
            self._db.commit()

    def generate_hypotheses(self, *, domain: str, research_question: str,
                            candidate_factors: list[str] | None = None,
                            minimum_samples: int = 3) -> list[dict[str, Any]]:
        """Produce transparent hypotheses from strategy outcome differences."""
        if not domain.strip() or not research_question.strip():
            raise ScientificDiscoveryError("domain and research_question are required")
        if minimum_samples < 2:
            raise ScientificDiscoveryError("minimum_samples must be at least 2")
        stats = [row for row in self.memory.strategy_statistics(domain=domain)
                 if row["samples"] >= minimum_samples]
        factors = [str(item).strip() for item in (candidate_factors or []) if str(item).strip()]
        hypotheses = []
        if len(stats) >= 2:
            ordered = sorted(stats, key=lambda row: (-row["success_rate"], -row["samples"], row["strategy"]))
            best, comparison = ordered[0], ordered[-1]
            if best["strategy"] != comparison["strategy"]:
                hypotheses.append({
                    "hypothesis_id": _id([domain, research_question, best, comparison])[:16],
                    "domain": domain,
                    "research_question": research_question,
                    "statement": (
                        f"On comparable {domain} tasks, strategy '{best['strategy']}' "
                        f"may achieve a higher success rate than '{comparison['strategy']}'."
                    ),
                    "null_hypothesis": "The two strategies have no practically meaningful difference.",
                    "alternative_hypothesis": (
                        f"'{best['strategy']}' improves the predeclared success metric "
                        f"relative to '{comparison['strategy']}'."
                    ),
                    "evidence": {"preferred": best, "comparison": comparison},
                    "observed_gap": round(best["success_rate"] - comparison["success_rate"], 4),
                    "confounders": [
                        "task difficulty and task mix", "provider availability and version",
                        "sample selection", "evaluation consistency",
                    ],
                    "status": "unvalidated_hypothesis",
                })
        for factor in factors:
            hypotheses.append({
                "hypothesis_id": _id([domain, research_question, factor])[:16],
                "domain": domain, "research_question": research_question,
                "statement": f"Changing '{factor}' may improve the outcome for this research question.",
                "null_hypothesis": f"Changing '{factor}' has no practically meaningful effect.",
                "alternative_hypothesis": f"The predeclared intervention on '{factor}' changes the selected outcome metric.",
                "evidence": {"basis": "user-supplied candidate factor; not independently verified"},
                "confounders": ["task difficulty", "measurement noise", "uncontrolled variables"],
                "status": "unvalidated_hypothesis",
            })
        return hypotheses

    def design_experiment(self, hypothesis: dict[str, Any], *,
                          control: str, treatment: str, metric: str,
                          success_criterion: str, sample_size_per_arm: int,
                          randomization: str = "random_assignment",
                          holdout: bool = True, safety_constraints: list[str] | None = None
                          ) -> dict[str, Any]:
        """Create a pre-registered comparison protocol; execution is external."""
        if not isinstance(hypothesis, dict) or not hypothesis.get("statement"):
            raise ScientificDiscoveryError("a hypothesis with a statement is required")
        required = {"control": control, "treatment": treatment, "metric": metric,
                    "success_criterion": success_criterion}
        if any(not isinstance(value, str) or not value.strip() for value in required.values()):
            raise ScientificDiscoveryError("control, treatment, metric and success_criterion are required")
        if control.strip() == treatment.strip():
            raise ScientificDiscoveryError("control and treatment must differ")
        if not isinstance(sample_size_per_arm, int) or sample_size_per_arm < 2:
            raise ScientificDiscoveryError("sample_size_per_arm must be an integer >= 2")
        if randomization not in {"random_assignment", "matched_pairs", "blocked_randomization"}:
            raise ScientificDiscoveryError("unsupported randomization strategy")
        constraints = [str(item).strip() for item in (safety_constraints or []) if str(item).strip()]
        protocol = {
            "control": control.strip(), "treatment": treatment.strip(),
            "primary_metric": metric.strip(),
            "success_criterion": success_criterion.strip(),
            "sample_size_per_arm": sample_size_per_arm,
            "planned_total_samples": sample_size_per_arm * 2,
            "allocation": randomization, "holdout_evaluation": bool(holdout),
            "safety_constraints": constraints,
            "analysis_plan": [
                "Freeze the hypothesis, metric, eligibility criteria and stopping rule before data collection.",
                "Use comparable tasks and preserve assignment records.",
                "Report effect size and uncertainty, not only a pass/fail result.",
                "Record exclusions, missing data and protocol deviations.",
                "Replicate on a separate holdout set before claiming generalization.",
            ],
            "execution_authorized": False,
        }
        experiment_id = _id([hypothesis, protocol, datetime.now(timezone.utc).isoformat()])
        with self._lock:
            self._db.execute("""
                INSERT INTO experiments
                (experiment_id,created_at,domain,hypothesis_json,design_json,status)
                VALUES (?,?,?,?,?,'draft')
            """, (experiment_id, datetime.now(timezone.utc).isoformat(),
                  str(hypothesis.get("domain", "general")),
                  json.dumps(hypothesis, sort_keys=True),
                  json.dumps(protocol, sort_keys=True)))
            self._db.commit()
        return {"experiment_id": experiment_id, "hypothesis": hypothesis,
                "protocol": protocol, "status": "draft"}

    def review_experiment(self, experiment_id: str, *, reviewer: str,
                          rationale: str, approve: bool) -> dict[str, Any]:
        if not reviewer.strip() or not rationale.strip():
            raise ScientificDiscoveryError("reviewer and rationale are required")
        status = "approved_for_external_execution" if approve else "rejected"
        review = {"reviewer": reviewer.strip()[:120], "rationale": rationale.strip()[:1000],
                  "decision": status, "reviewed_at": datetime.now(timezone.utc).isoformat()}
        with self._lock:
            cursor = self._db.execute("""
                UPDATE experiments SET status=?, review_json=?
                WHERE experiment_id=? AND status='draft'
            """, (status, json.dumps(review), experiment_id))
            self._db.commit()
            if cursor.rowcount != 1:
                raise KeyError("experiment not found or already reviewed")
            row = self._db.execute("SELECT * FROM experiments WHERE experiment_id=?",
                                   (experiment_id,)).fetchone()
        return self._public(row)

    def record_result(self, experiment_id: str, *, reviewer: str,
                      control_successes: int, control_total: int,
                      treatment_successes: int, treatment_total: int,
                      notes: str = "") -> dict[str, Any]:
        """Record aggregate outcomes; only reviewed protocols may accept results."""
        if not reviewer.strip():
            raise ScientificDiscoveryError("reviewer is required")
        for successes, total in ((control_successes, control_total),
                                 (treatment_successes, treatment_total)):
            if not isinstance(total, int) or total < 1 or not isinstance(successes, int) or not 0 <= successes <= total:
                raise ScientificDiscoveryError("success counts must satisfy 0 <= successes <= total and total >= 1")
        with self._lock:
            row = self._db.execute("SELECT * FROM experiments WHERE experiment_id=?",
                                   (experiment_id,)).fetchone()
            if row is None or row["status"] != "approved_for_external_execution":
                raise KeyError("experiment must be approved before results can be recorded")
            control_rate = control_successes / control_total
            treatment_rate = treatment_successes / treatment_total
            result = {
                "reviewer": reviewer.strip()[:120],
                "control": {"successes": control_successes, "total": control_total,
                            "success_rate": round(control_rate, 6)},
                "treatment": {"successes": treatment_successes, "total": treatment_total,
                              "success_rate": round(treatment_rate, 6)},
                "absolute_success_rate_difference": round(treatment_rate - control_rate, 6),
                "notes": notes.strip()[:2000],
                "interpretation": "descriptive_only_no_significance_or_causality_claim",
            }
            self._db.execute("UPDATE experiments SET status='results_recorded', result_json=? WHERE experiment_id=?",
                             (json.dumps(result, sort_keys=True), experiment_id))
            self._db.commit()
            updated = self._db.execute("SELECT * FROM experiments WHERE experiment_id=?",
                                       (experiment_id,)).fetchone()
        return self._public(updated)

    @staticmethod
    def _public(row):
        return {
            "experiment_id": row["experiment_id"], "domain": row["domain"],
            "hypothesis": json.loads(row["hypothesis_json"]),
            "protocol": json.loads(row["design_json"]), "status": row["status"],
            "review": json.loads(row["review_json"]) if row["review_json"] else None,
            "result": json.loads(row["result_json"]) if row["result_json"] else None,
            "created_at": row["created_at"],
        }

    def experiments(self, *, status: str | None = None) -> list[dict[str, Any]]:
        with self._lock:
            if status:
                rows = self._db.execute("SELECT * FROM experiments WHERE status=? ORDER BY created_at DESC",
                                        (status,)).fetchall()
            else:
                rows = self._db.execute("SELECT * FROM experiments ORDER BY created_at DESC").fetchall()
        return [self._public(row) for row in rows]

    def close(self):
        with self._lock:
            self._db.close()


__all__ = ["ScientificDiscoveryWorkbench", "ScientificDiscoveryError"]
