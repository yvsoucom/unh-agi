# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""Cost-aware notation mapping graph.

Copyright (c) 2026 Lican Huang
Licensed under the MIT License. See LICENSE.
"""
import heapq
import math


class NotationMappingGraph:
    """Directed graph supporting explainable, quality-aware route selection.

    Edge confidence is treated as a reliability estimate supplied by the
    integrator, not as a statistically calibrated probability. Semantic loss
    and execution cost are likewise declared metadata until empirically measured.
    """
    def __init__(self):
        self._edges = {}
        self._handlers = {}

    def add_mapping(self, source, target, mapper_id, description="", confidence=1.0,
                    handler=None, semantic_loss=0.0, execution_cost=1.0, tags=None):
        confidence = float(confidence)
        semantic_loss = float(semantic_loss)
        execution_cost = float(execution_cost)
        if not 0.0 < confidence <= 1.0:
            raise ValueError("confidence must be in (0, 1]")
        if not 0.0 <= semantic_loss <= 1.0:
            raise ValueError("semantic_loss must be in [0, 1]")
        if execution_cost < 0 or not math.isfinite(execution_cost):
            raise ValueError("execution_cost must be finite and non-negative")
        edge = {"source": source, "target": target, "mapper": mapper_id,
                "description": description, "confidence": confidence,
                "semantic_loss": semantic_loss, "execution_cost": execution_cost,
                "tags": list(tags or [])}
        self._edges.setdefault(source, []).append(edge)
        if handler is not None:
            self._handlers[mapper_id] = handler
        return edge

    def get_handler(self, mapper_id):
        if mapper_id not in self._handlers:
            raise LookupError(f"No executable mapper registered: {mapper_id}")
        return self._handlers[mapper_id]

    @staticmethod
    def edge_cost(edge, weights=None):
        weights = weights or {}
        # -log(confidence) makes reliability costs additive across a path.
        return (weights.get("reliability", 1.0) * -math.log(edge["confidence"])
                + weights.get("semantic_loss", 3.0) * edge["semantic_loss"]
                + weights.get("execution_cost", 0.1) * edge["execution_cost"])

    def find_path(self, source, target, weights=None):
        """Return the lowest-cost route, preserving the legacy list-of-edges API."""
        result = self.find_best_path(source, target, weights)
        return None if result is None else result["path"]

    def find_best_path(self, source, target, weights=None):
        if source == target:
            return {"path": [], "cost": 0.0, "metrics": self._path_metrics([])}
        queue = [(0.0, 0, source, [])]
        best = {source: 0.0}
        serial = 0
        while queue:
            cost, _, node, path = heapq.heappop(queue)
            if cost > best.get(node, float("inf")):
                continue
            if node == target:
                return {"path": path, "cost": cost, "metrics": self._path_metrics(path)}
            for edge in self._edges.get(node, []):
                nxt = edge["target"]
                candidate = cost + self.edge_cost(edge, weights)
                if candidate < best.get(nxt, float("inf")):
                    best[nxt] = candidate
                    serial += 1
                    heapq.heappush(queue, (candidate, serial, nxt, path + [edge]))
        return None

    @staticmethod
    def _path_metrics(path):
        reliability = 1.0
        semantic_loss = 0.0
        execution_cost = 0.0
        for edge in path:
            reliability *= edge["confidence"]
            semantic_loss = 1.0 - (1.0 - semantic_loss) * (1.0 - edge["semantic_loss"])
            execution_cost += edge["execution_cost"]
        return {"declared_reliability": reliability,
                "combined_semantic_loss_estimate": semantic_loss,
                "declared_execution_cost": execution_cost,
                "steps": len(path)}

    def edges(self):
        return [(src, edge.copy()) for src, edges in self._edges.items() for edge in edges]
