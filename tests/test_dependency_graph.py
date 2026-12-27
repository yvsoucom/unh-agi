# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

import unittest
from intelligence_hub.orchestration.dependency_graph import DependencyGraph, DependencyGraphError

class DependencyGraphTests(unittest.TestCase):
    def test_legacy_plan_remains_sequential(self):
        graph = DependencyGraph([{"step_id": "a"}, {"step_id": "b"}, {"step_id": "c"}])
        self.assertEqual(graph.schedule.batches, (("a",), ("b",), ("c",)))

    def test_independent_ready_nodes_are_grouped(self):
        graph = DependencyGraph([
            {"step_id": "knowledge", "depends_on": []},
            {"step_id": "compose", "depends_on": ["knowledge"]},
            {"step_id": "validate", "depends_on": ["compose"]},
            {"step_id": "render", "depends_on": ["validate"]},
            {"step_id": "music", "depends_on": ["knowledge", "compose", "validate"]},
        ])
        self.assertEqual(graph.schedule.batches,
                         (("knowledge",), ("compose",), ("validate",), ("render", "music")))

    def test_unknown_dependency_rejected(self):
        with self.assertRaises(DependencyGraphError):
            DependencyGraph([{"step_id": "a", "depends_on": ["missing"]}])

    def test_cycle_rejected(self):
        with self.assertRaises(DependencyGraphError):
            DependencyGraph([{"step_id": "a", "depends_on": ["b"]},
                             {"step_id": "b", "depends_on": ["a"]}])

    def test_duplicate_ids_rejected(self):
        with self.assertRaises(DependencyGraphError):
            DependencyGraph([{"step_id": "a"}, {"step_id": "a"}])

if __name__ == "__main__":
    unittest.main()
