# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

import unittest

from intelligence_hub.execution.autonomous_executor import AutonomousPlanExecutor
from intelligence_hub.learning import ExperienceMemory


class SuccessfulGateway:
    def invoke(self, request, *, principal):
        return {"status": "succeeded", "output": {"answer": 42}}


class ExecutorLearningIntegrationTests(unittest.TestCase):
    def test_executor_records_compact_success_evidence_when_enabled(self):
        memory = ExperienceMemory()
        try:
            executor = AutonomousPlanExecutor(SuccessfulGateway(), experience_memory=memory)
            plan = {"strategy": "dependency_first", "steps": [{
                "step_id": "solve", "intent": "solve the task", "depends_on": [],
                "resource_id": "math-resource", "resource_version": "1.0",
                "operation": "solve", "idempotent": True,
            }]}
            result = executor.execute(
                plan, {"domain_id": "math", "prompt": "do not store this"},
                principal={}, build_input=lambda step, goal, outputs: {"question": "2+2"}
            )
            self.assertTrue(result["success"])
            self.assertTrue(result["learning_recorded"])
            rows = memory.query(domain="math")
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["strategy"], "dependency_first")
            self.assertTrue(rows[0]["success"])
            self.assertNotIn("do not store this", str(rows))
            self.assertNotIn("answer", str(rows))
        finally:
            memory.close()


if __name__ == "__main__":
    unittest.main()
