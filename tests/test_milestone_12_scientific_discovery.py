# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

import unittest

from intelligence_hub.learning import ExperienceMemory
from intelligence_hub.reasoning import ScientificDiscoveryError, ScientificDiscoveryWorkbench


class ScientificDiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.memory = ExperienceMemory()
        self.workbench = ScientificDiscoveryWorkbench(self.memory)

    def tearDown(self):
        self.workbench.close()
        self.memory.close()

    def test_hypothesis_generation_is_evidence_based_and_caveated(self):
        for _ in range(4):
            self.memory.record({"domain_id": "planning"}, {"strategy": "graph_first", "steps": []}, {"success": True})
            self.memory.record({"domain_id": "planning"}, {"strategy": "linear", "steps": []}, {"success": False})
        hypotheses = self.workbench.generate_hypotheses(
            domain="planning", research_question="Which planning strategy is more reliable?"
        )
        self.assertEqual(len(hypotheses), 1)
        self.assertEqual(hypotheses[0]["status"], "unvalidated_hypothesis")
        self.assertTrue(hypotheses[0]["confounders"])

    def test_design_requires_falsifiable_protocol_fields(self):
        hypothesis = {"domain": "planning", "statement": "Treatment improves completion rate."}
        with self.assertRaises(ScientificDiscoveryError):
            self.workbench.design_experiment(hypothesis, control="A", treatment="A", metric="success",
                                             success_criterion="higher", sample_size_per_arm=10)
        draft = self.workbench.design_experiment(
            hypothesis, control="linear", treatment="graph_first", metric="completion_rate",
            success_criterion="treatment exceeds control by at least 0.05",
            sample_size_per_arm=20, randomization="matched_pairs")
        self.assertEqual(draft["status"], "draft")
        self.assertFalse(draft["protocol"]["execution_authorized"])
        self.assertEqual(draft["protocol"]["planned_total_samples"], 40)

    def test_results_require_human_approval_and_are_descriptive(self):
        draft = self.workbench.design_experiment(
            {"domain": "planning", "statement": "A differs from B."},
            control="A", treatment="B", metric="success", success_criterion="B better",
            sample_size_per_arm=5)
        with self.assertRaises(KeyError):
            self.workbench.record_result(draft["experiment_id"], reviewer="analyst",
                                         control_successes=2, control_total=5,
                                         treatment_successes=4, treatment_total=5)
        self.workbench.review_experiment(draft["experiment_id"], reviewer="reviewer",
                                         rationale="Protocol and safeguards checked.", approve=True)
        result = self.workbench.record_result(draft["experiment_id"], reviewer="analyst",
                                              control_successes=2, control_total=5,
                                              treatment_successes=4, treatment_total=5)
        self.assertEqual(result["status"], "results_recorded")
        self.assertEqual(result["result"]["absolute_success_rate_difference"], 0.4)
        self.assertIn("descriptive_only", result["result"]["interpretation"])

    def test_results_validate_counts(self):
        draft = self.workbench.design_experiment(
            {"domain": "science", "statement": "A testable claim."},
            control="baseline", treatment="variant", metric="accuracy",
            success_criterion="improvement", sample_size_per_arm=3)
        self.workbench.review_experiment(draft["experiment_id"], reviewer="r",
                                         rationale="safe", approve=True)
        with self.assertRaises(ScientificDiscoveryError):
            self.workbench.record_result(draft["experiment_id"], reviewer="r",
                                         control_successes=4, control_total=3,
                                         treatment_successes=1, treatment_total=3)


if __name__ == "__main__":
    unittest.main()
