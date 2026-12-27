# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

import unittest

from implementation_hub.domains.cross_domain.reference_environment import CrossDomainReferenceEnvironment
from intelligence_hub.planning.autonomous_planner import AutonomousTaskPlanner, AutonomousPlanningError


def semantic_decomposer(goal):
    return {
        "steps": [
            {"step_id": "lookup", "intent": "Resolve the requested source text",
             "required_capability": "calligraphy.text.lookup", "operation": "lookup_text",
             "domain_id": "domain.calligraphy", "depends_on": []},
            {"step_id": "compose", "intent": "Compose a structured calligraphy score",
             "required_capability": "calligraphy.score.compose", "operation": "compose_score",
             "domain_id": "domain.calligraphy", "depends_on": ["lookup"]},
            {"step_id": "validate", "intent": "Validate the score",
             "required_capability": "calligraphy.score.validate", "operation": "validate_score",
             "domain_id": "domain.calligraphy", "depends_on": ["compose"]},
            {"step_id": "render", "intent": "Render the validated score",
             "required_capability": "calligraphy.artifact.render", "operation": "render_svg",
             "domain_id": "domain.calligraphy", "depends_on": ["validate"]},
            {"step_id": "music", "intent": "Create symbolic accompaniment",
             "required_capability": "music.accompaniment.compose", "operation": "compose_accompaniment",
             "domain_id": "domain.music", "depends_on": ["lookup", "compose", "validate"]},
        ],
        "goal_checks": ["valid score", "rendered artifact", "symbolic accompaniment"],
    }


class AutonomousPlanningTests(unittest.TestCase):
    def setUp(self):
        self.env = CrossDomainReferenceEnvironment()
        self.planner = AutonomousTaskPlanner(self.env.registry, semantic_decomposer)

    def tearDown(self):
        self.env.close()

    def test_decomposes_goal_without_domain_adapter_and_resolves_capabilities(self):
        plan = self.planner.plan({"goal": "create calligraphy with symbolic music",
                                  "domain_ids": ["domain.calligraphy", "domain.music"]})
        self.assertEqual({s["step_id"] for s in plan["steps"]},
                         {"lookup", "compose", "validate", "render", "music"})
        self.assertEqual(plan["dependency_graph"]["parallel_ready_batches"][-1],
                         ["music", "render"])
        self.assertEqual(plan["steps"][0]["resource_id"], "calligraphy.knowledge")
        self.assertTrue(all("resource_id" in s for s in plan["steps"]))
        self.assertTrue(all(s["idempotent"] for s in plan["steps"]))

    def test_semantic_constraints_cannot_weaken_resource_validation_policy(self):
        def constrained(goal):
            return {"steps": [{"step_id": "lookup", "intent": "lookup",
                "required_capability": "calligraphy.text.lookup", "operation": "lookup_text",
                "domain_id": "domain.calligraphy",
                "constraints": {"allowed_statuses": ["testing"],
                                "required_validation_status": "failed"}}]}
        plan = AutonomousTaskPlanner(self.env.registry, constrained).plan({"goal": "lookup"})
        self.assertEqual(plan["steps"][0]["resource_id"], "calligraphy.knowledge")

    def test_decomposer_cannot_select_concrete_resource(self):
        def unsafe(goal):
            return {"steps": [{"step_id": "x", "intent": "do work",
                               "required_capability": "calligraphy.text.lookup",
                               "operation": "lookup_text", "resource_id": "untrusted"}]}
        with self.assertRaises(AutonomousPlanningError):
            AutonomousTaskPlanner(self.env.registry, unsafe).plan({"goal": "x"})

    def test_invalid_dependencies_are_rejected(self):
        def cyclic(goal):
            return {"steps": [
                {"step_id": "a", "intent": "a", "required_capability": "x",
                 "operation": "x", "depends_on": ["b"]},
                {"step_id": "b", "intent": "b", "required_capability": "x",
                 "operation": "x", "depends_on": ["a"]}]}
        with self.assertRaises(AutonomousPlanningError):
            AutonomousTaskPlanner(self.env.registry, cyclic).plan({"goal": "x"})

    def test_replan_feedback_is_passed_to_semantic_decomposer(self):
        seen = []
        def revised(goal):
            seen.append(goal)
            return semantic_decomposer(goal)
        planner = AutonomousTaskPlanner(self.env.registry, revised)
        old = planner.plan({"goal": "create calligraphy"})
        with self.assertRaises(AutonomousPlanningError):
            planner.replan({"goal": "create calligraphy"}, old,
                           {"failed_step": "lookup", "reason": "provider timeout"})
        self.assertEqual(seen[-1]["_planning_feedback"]["failed_step"], "lookup")
        self.assertIn("provider timeout", seen[-1]["_planning_feedback"]["failure_reason"])


if __name__ == "__main__":
    unittest.main()
