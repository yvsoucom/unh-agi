# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""UNH-AGI research prototype. Copyright (c) 2026 Lican Huang. MIT License."""
import unittest
from unh_setup import build_system
from experiments.examples import calligraphy_document
from universal_notation_hub.mappings.graph import NotationMappingGraph

class DiscoveryAndRouteTests(unittest.TestCase):
    def setUp(self): self.agent, self.hub = build_system()

    def test_discovery_ranks_executable_calligraphy(self):
        results = self.agent.discover_task("create calligraphy with brush strokes", "calligraphy")
        self.assertTrue(results)
        self.assertEqual(results[0]["notation_id"], "cwsr")
        self.assertTrue(results[0]["executable"])

    def test_unimplemented_domain_is_reported(self):
        results = self.agent.discover_task("paint a landscape", "painting")
        self.assertEqual(results[0]["notation_id"], "psr")
        self.assertFalse(results[0]["executable"])
        self.assertIn("interpreter", results[0]["missing"])

    def test_registered_mapping_path_executes(self):
        result = self.agent.transform(calligraphy_document(), "unh.music.events")
        self.assertTrue(result["success"], result)
        self.assertEqual(result["execution"]["result"]["render_status"], "symbolic")

    def test_route_planner_reports_quality_metadata(self):
        plan = self.agent.plan_transform("cwsr", "unh.music.events")
        self.assertTrue(plan["available"])
        self.assertTrue(plan["executable"])
        self.assertEqual(plan["mapper_ids"], ["calligraphy_music.mapper"])
        self.assertGreaterEqual(plan["metrics"]["combined_semantic_loss_estimate"], 0.0)

    def test_transform_returns_route_metrics(self):
        result = self.agent.transform(calligraphy_document(), "unh.music.events")
        self.assertTrue(result["success"], result)
        self.assertIn("route_cost", result)
        self.assertIn("route_metrics", result)

    def test_adaptive_route_prefers_lower_declared_cost(self):
        graph = NotationMappingGraph()
        graph.add_mapping("a", "b", "direct", confidence=0.2, semantic_loss=0.8)
        graph.add_mapping("a", "c", "step_one", confidence=0.95, semantic_loss=0.05)
        graph.add_mapping("c", "b", "step_two", confidence=0.95, semantic_loss=0.05)
        route = graph.find_best_path("a", "b")
        self.assertEqual([edge["mapper"] for edge in route["path"]], ["step_one", "step_two"])

    def test_missing_mapping_is_explicit(self):
        result = self.agent.transform(calligraphy_document(), "psr")
        self.assertFalse(result["success"])
        self.assertEqual(result["stage"], "discovery")

if __name__ == "__main__": unittest.main()
