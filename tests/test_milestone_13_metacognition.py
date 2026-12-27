# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

import unittest

from intelligence_hub.metacognition import CognitiveArchitecture, MetaReasoningError


class CognitiveArchitectureTests(unittest.TestCase):
    def setUp(self):
        self.cognition = CognitiveArchitecture()

    def tearDown(self):
        self.cognition.close()

    def test_assesses_valid_successful_episode(self):
        result = self.cognition.assess(
            {"domain_id": "planning"},
            {"steps": [
                {"step_id": "a", "depends_on": []},
                {"step_id": "b", "depends_on": ["a"]},
            ]},
            {"success": True, "replans": 0,
             "trace": [{"step_id": "a", "status": "succeeded"},
                       {"step_id": "b", "status": "succeeded"}],
             "evaluation": {"passed": True}},
            task_tags=["dependency-graph"],
        )
        self.assertEqual(result["status"], "strong")
        self.assertGreaterEqual(result["score"], 0.85)
        self.assertFalse(result["reflection"]["autonomous_change_performed"])
        self.assertEqual(len(self.cognition.history(domain="planning")), 1)

    def test_detects_cycles_and_missing_evaluation(self):
        result = self.cognition.assess(
            {"domain_id": "planning"},
            {"steps": [{"step_id": "a", "depends_on": ["b"]},
                       {"step_id": "b", "depends_on": ["a"]}]},
            {"success": False, "trace": [{"status": "failed"}], "replans": 2},
        )
        self.assertEqual(result["status"], "weak")
        self.assertTrue(any("cycle" in item for item in result["findings"]))
        self.assertTrue(any("evaluator" in item for item in result["recommendations"]))

    def test_rejects_invalid_episode_shapes(self):
        with self.assertRaises(MetaReasoningError):
            self.cognition.assess({}, {"steps": "bad"}, {})

    def test_history_persists_only_fingerprints_and_compact_diagnostics(self):
        self.cognition.assess(
            {"domain_id": "private", "prompt": "sensitive raw prompt"},
            {"steps": []},
            {"success": False, "trace": [], "evaluation": {"passed": False}},
        )
        history = self.cognition.history()
        self.assertNotIn("sensitive raw prompt", str(history))
        self.assertIn("goal_fingerprint", history[0])
        self.assertNotIn("goal", history[0])


if __name__ == "__main__":
    unittest.main()
