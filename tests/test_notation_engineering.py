# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""UNH-AGI research prototype. Copyright (c) 2026 Lican Huang. MIT License."""
import unittest
from unh_setup import build_system

class NotationEngineeringTests(unittest.TestCase):
    def setUp(self):
        self.agent, self.hub = build_system()

    def make_blueprint(self, operation="summarize_numeric_series"):
        return self.agent.notation_engineer.propose(
            notation_id="unh.test.series", name="Test Series", domain="test",
            description="Test notation", content_field="values", operation=operation,
            semantics={"values": "Ordered numeric values"})

    def test_proposal_requires_approval(self):
        result = self.agent.notation_engineer.install(self.make_blueprint(), approved=False)
        self.assertTrue(result["requires_approval"])
        with self.assertRaises(KeyError):
            self.hub.registry.get_notation("unh.test.series")

    def test_approved_blueprint_becomes_executable(self):
        bp = self.make_blueprint()
        self.agent.notation_engineer.install(bp, approved=True)
        result = self.agent.execute({"notation": "unh.test.series", "version": "0.1",
                                     "content": {"values": [2, 4, 6]}})
        self.assertTrue(result["success"])
        self.assertEqual(result["result"]["mean"], 4.0)

    def test_arbitrary_code_operation_rejected(self):
        with self.assertRaises(ValueError):
            self.make_blueprint(operation="execute_python")

    def test_feedback_records_successful_capability_use(self):
        bp = self.make_blueprint()
        self.agent.notation_engineer.install(bp, approved=True)
        self.agent.execute({"notation": "unh.test.series", "version": "0.1",
                            "content": {"values": [1, 3]}})
        caps = self.hub.registry.capabilities(input_notation="unh.test.series")
        self.assertTrue(all(c.evidence.get("successful_runs") == 1 for c in caps))

if __name__ == "__main__": unittest.main()
