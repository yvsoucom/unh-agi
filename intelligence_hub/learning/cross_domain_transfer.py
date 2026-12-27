# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""Evidence-gated cross-domain strategy transfer recommendations.

Transfer is a candidate for evaluation, never an automatic planner mutation.
Copyright (c) 2026 Lican Huang. MIT License; see LICENSE.
"""
from __future__ import annotations

from typing import Any


class CrossDomainTransferLearner:
    """Suggest source-domain strategies when explicit tags overlap target tasks."""

    def __init__(self, memory, *, min_samples: int = 5,
                 minimum_tag_overlap: float = 0.25,
                 minimum_success_rate: float = 0.7):
        if min_samples < 2:
            raise ValueError("min_samples must be at least 2")
        if not 0 < minimum_tag_overlap <= 1 or not 0 <= minimum_success_rate <= 1:
            raise ValueError("overlap must be in (0,1] and success rate in [0,1]")
        self.memory = memory
        self.min_samples = min_samples
        self.minimum_tag_overlap = minimum_tag_overlap
        self.minimum_success_rate = minimum_success_rate

    def recommend(self, *, target_domain: str, target_tags: list[str],
                  source_domains: list[str] | None = None) -> dict[str, Any]:
        target = {str(tag).strip().lower() for tag in target_tags if str(tag).strip()}
        if not target:
            raise ValueError("target_tags must contain at least one meaningful tag")
        domains = source_domains or sorted({row["domain"] for row in self.memory.query(limit=1000)})
        candidates = []
        for source in domains:
            if source.strip().lower() == target_domain.strip().lower():
                continue
            rows = self.memory.query(domain=source, success=True, limit=1000)
            grouped = {}
            for row in rows:
                if row["tags"]:
                    grouped.setdefault(row["strategy"], []).append(row)
            for strategy, evidence in grouped.items():
                samples = len(evidence)
                if samples < self.min_samples:
                    continue
                source_tags = {tag for row in evidence for tag in row["tags"]}
                overlap = len(target & source_tags) / len(target)
                success_rate = sum(row["success"] for row in evidence) / samples
                if overlap >= self.minimum_tag_overlap and success_rate >= self.minimum_success_rate:
                    candidates.append({
                        "source_domain": source, "target_domain": target_domain,
                        "strategy": strategy, "successful_samples": samples,
                        "observed_success_rate": round(success_rate, 4),
                        "tag_overlap": round(overlap, 4),
                        "shared_tags": sorted(target & source_tags),
                        "status": "candidate_requires_target_domain_validation",
                    })
        candidates.sort(key=lambda item: (-item["tag_overlap"], -item["observed_success_rate"],
                                          -item["successful_samples"], item["source_domain"], item["strategy"]))
        return {
            "target_domain": target_domain, "target_tags": sorted(target),
            "recommendations": candidates,
            "status": "candidates_found" if candidates else "no_supported_transfer",
            "limitations": [
                "Tag overlap is a heuristic for task relatedness, not proof of semantic equivalence.",
                "Source-domain success does not establish target-domain effectiveness.",
                "Evaluate on held-out target-domain tasks before adoption.",
                "No planner, provider, permission, or runtime policy is changed automatically.",
            ],
        }


__all__ = ["CrossDomainTransferLearner"]
