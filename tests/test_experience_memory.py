# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

import unittest

from intelligence_hub.learning import ExperienceMemory, StrategicLearner


class ExperienceMemoryTests(unittest.TestCase):
    def setUp(self):
        self.memory = ExperienceMemory()

    def tearDown(self):
        self.memory.close()

    def test_records_only_fingerprints_and_compact_outcomes(self):
        secret_goal = {"domain_id": "math", "prompt": "private user prompt"}
        self.memory.record(secret_goal, {"strategy": "direct", "steps": [{"step_id": "a"}]},
                           {"success": True, "outputs": {"secret": "private output"}},
                           tags=["math", "reasoning"])
        rows = self.memory.query(domain="math")
        self.assertEqual(len(rows), 1)
        self.assertTrue(rows[0]["success"])
        self.assertEqual(rows[0]["tags"], ["math", "reasoning"])
        self.assertNotIn("private user prompt", str(rows))
        self.assertNotIn("private output", str(rows))
        self.assertNotIn("outputs", str(rows))

    def test_strategy_statistics_and_reviewable_proposal(self):
        for _ in range(4):
            self.memory.record({"domain_id": "math"}, {"strategy": "careful", "steps": []},
                               {"success": True, "replans": 0})
            self.memory.record({"domain_id": "math"}, {"strategy": "guess", "steps": []},
                               {"success": False, "replans": 2})
        learner = StrategicLearner(self.memory, min_samples=3, minimum_success_gap=0.2)
        analysis = learner.analyze(domain="math")
        self.assertEqual(analysis["status"], "proposal_created")
        self.assertTrue(analysis["proposal"]["requires_human_review"])
        self.assertFalse(analysis["proposal"]["automatic_policy_change"])
        reviewed = learner.review(
            analysis["proposal_id"], reviewer="researcher",
            rationale="Will validate on a held-out matched task set.", approve=True
        )
        self.assertEqual(reviewed["status"], "approved")
        self.assertEqual(len(self.memory.proposals(status="approved")), 1)
        with self.assertRaises(KeyError):
            learner.review(analysis["proposal_id"], reviewer="researcher",
                           rationale="duplicate decision", approve=True)

    def test_insufficient_evidence_does_not_create_proposal(self):
        self.memory.record({"domain_id": "art"}, {"strategy": "s1", "steps": []}, {"success": True})
        self.memory.record({"domain_id": "art"}, {"strategy": "s2", "steps": []}, {"success": False})
        result = StrategicLearner(self.memory, min_samples=3).analyze(domain="art")
        self.assertEqual(result["status"], "insufficient_evidence")
        self.assertEqual(self.memory.proposals(), [])

    def test_memory_is_thread_safe_for_concurrent_records(self):
        from concurrent.futures import ThreadPoolExecutor
        def write(index):
            return self.memory.record({"domain_id": "concurrent", "index": index},
                                      {"strategy": "parallel", "steps": []},
                                      {"success": index % 2 == 0})
        with ThreadPoolExecutor(max_workers=8) as pool:
            ids = list(pool.map(write, range(24)))
        self.assertEqual(len(set(ids)), 24)
        self.assertEqual(len(self.memory.query(domain="concurrent", limit=100)), 24)


if __name__ == "__main__":
    unittest.main()
