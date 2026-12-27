# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""Explainable task-to-notation and capability discovery.

Copyright (c) 2026 Lican Huang
Licensed under the MIT License. See LICENSE.
"""
import re

STOP = {"the", "a", "an", "to", "for", "with", "and", "or", "of", "in", "on", "create", "make", "process", "use"}

class CapabilityDiscovery:
    def __init__(self, notation_hub):
        self.hub = notation_hub

    @staticmethod
    def tokens(text):
        return {t for t in re.findall(r"[a-z0-9_]+", (text or "").lower()) if t not in STOP and len(t) > 1}

    def discover(self, task, domain=None):
        terms = self.tokens(task)
        ranked = []
        for spec in self.hub.discover(domain):
            caps = self.hub.discover_capabilities(spec.notation_id)
            description = " ".join([spec.name, spec.domain, spec.description, spec.notation_id])
            matched = sorted(terms & self.tokens(description))
            executable = bool(caps["interpreter"] and caps["implementation"])
            score = len(matched) + (2 if executable else 0)
            ranked.append({"notation_id": spec.notation_id, "name": spec.name,
                "domain": spec.domain, "score": score, "matched_terms": matched,
                "executable": executable,
                "missing": [k for k in ("interpreter", "implementation") if not caps[k]],
                "capabilities": {k: [c.capability_id for c in caps[k]] for k in caps}})
        return sorted(ranked, key=lambda x: (x["score"], x["executable"]), reverse=True)

    def discover_routes(self, source_notation, target_notation, weights=None):
        """Return the best available route and a transparent quality breakdown."""
        route = self.hub.mapping_graph.find_best_path(source_notation, target_notation, weights)
        if route is None:
            return {"available": False, "source": source_notation, "target": target_notation,
                    "reason": "No registered mapping route connects these notations."}
        executable = True
        missing_mappers = []
        for edge in route["path"]:
            try:
                self.hub.mapping_graph.get_handler(edge["mapper"])
            except LookupError:
                executable = False
                missing_mappers.append(edge["mapper"])
        return {"available": True, "executable": executable,
                "source": source_notation, "target": target_notation,
                "mapper_ids": [e["mapper"] for e in route["path"]],
                "cost": route["cost"], "metrics": route["metrics"],
                "missing_mappers": missing_mappers}
