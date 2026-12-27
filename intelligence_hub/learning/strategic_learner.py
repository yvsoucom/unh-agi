# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""Evidence-based strategic improvement proposals; never self-modifies policy.

Copyright (c) 2026 Lican Huang. MIT License; see LICENSE.
"""
from __future__ import annotations

from typing import Any
from intelligence_hub.learning.experience_memory import ExperienceMemory


class StrategicLearner:
    """Convert historical outcomes into reviewable, non-executing proposals.

    This component reports associations, not causal conclusions. It never edits
    planners, executors, manifests, permissions, or runtime policy.
    """

    def __init__(self, memory: ExperienceMemory, *, min_samples: int = 5,
                 minimum_success_gap: float = 0.2):
        if min_samples < 2:
            raise ValueError("min_samples must be at least 2")
        if not 0 < minimum_success_gap <= 1:
            raise ValueError("minimum_success_gap must be in (0, 1]")
        self.memory = memory
        self.min_samples = min_samples
        self.minimum_success_gap = minimum_success_gap

    def analyze(self, *, domain: str) -> dict[str, Any]:
        """Summarize evidence and optionally persist a human-review proposal."""
        stats = self.memory.strategy_statistics(domain=domain)
        eligible = [item for item in stats if item["samples"] >= self.min_samples]
        result = {
            "domain": domain,
            "strategies": stats,
            "eligible_strategies": len(eligible),
            "proposal": None,
            "limitations": [
                "Observed success rates are descriptive associations, not causal effects.",
                "Strategy metadata may be incomplete or confounded by task difficulty.",
                "No planner, executor, provider ranking, or policy is changed automatically.",
            ],
        }
        if len(eligible) < 2:
            result["status"] = "insufficient_evidence"
            return result
        best = max(eligible, key=lambda item: (item["success_rate"], item["samples"], item["strategy"]))
        worst = min(eligible, key=lambda item: (item["success_rate"], -item["samples"], item["strategy"]))
        gap = best["success_rate"] - worst["success_rate"]
        if best["strategy"] == worst["strategy"] or gap < self.minimum_success_gap:
            result["status"] = "no_material_observed_difference"
            return result
        recommendation = {
            "type": "controlled_strategy_trial",
            "preferred_candidate": best["strategy"],
            "comparison_candidate": worst["strategy"],
            "observed_success_rate_gap": round(gap, 4),
            "evidence": {"preferred": best, "comparison": worst},
            "suggested_action": (
                "Run a bounded, matched evaluation on held-out tasks before considering "
                "any planner configuration change."
            ),
            "requires_human_review": True,
            "automatic_policy_change": False,
        }
        proposal_id = self.memory.save_proposal(domain, recommendation)
        result.update({"status": "proposal_created", "proposal_id": proposal_id,
                       "proposal": recommendation})
        return result

    def review(self, proposal_id: str, *, reviewer: str, rationale: str,
               approve: bool) -> dict[str, Any]:
        """Record a human decision; approval is not automatic policy deployment."""
        return self.memory.review_proposal(
            proposal_id, reviewer=reviewer, rationale=rationale, approve=approve
        )


__all__ = ["StrategicLearner"]
