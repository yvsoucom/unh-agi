# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

import unittest

from implementation_hub.domains.calligraphy.reference_domain import CalligraphyReferenceDomain
from implementation_hub.domains.calligraphy.task_adapter import CalligraphyTaskAdapter
from intelligence_hub.orchestration.general_intelligence import (
    GeneralIntelligenceHub, TaskAdapterError, TaskPlanningError,
)


class GeneralIntelligenceHubTests(unittest.TestCase):
    def setUp(self):
        self.domain = CalligraphyReferenceDomain()
        self.hub = GeneralIntelligenceHub(
            self.domain.registry, self.domain.gateway, [CalligraphyTaskAdapter()]
        )
        self.principal = {"allowed_domains": ["domain.calligraphy"]}

    def tearDown(self):
        self.domain.close()

    def test_capability_driven_plan_discovers_resources(self):
        result = self.hub.run({"domain": "calligraphy", "title": "静夜思", "style": "running"},
                              principal=self.principal, dry_run=True)
        self.assertTrue(result["success"])
        self.assertFalse(result["executed"])
        self.assertEqual([s["resource_id"] for s in result["plan"]],
                         ["calligraphy.knowledge", "calligraphy.composer",
                          "calligraphy.validator", "calligraphy.renderer"])

    def test_end_to_end_task_executes_through_gateway(self):
        result = self.hub.run({"domain": "calligraphy", "title": "静夜思"},
                              principal=self.principal)
        self.assertTrue(result["success"])
        self.assertEqual(len(result["trace"]), 4)
        self.assertEqual(result["outputs"]["render"]["media_type"], "image/svg+xml")
        self.assertTrue(result["evaluation"]["passed"])

    def test_unknown_title_fails_without_guessing(self):
        result = self.hub.run({"domain": "calligraphy", "title": "unknown poem"},
                              principal=self.principal)
        self.assertFalse(result["success"])
        self.assertEqual(result["failed_step"], "knowledge")
        self.assertEqual(result["status"], "failed")

    def test_missing_adapter_is_explicit(self):
        hub = GeneralIntelligenceHub(self.domain.registry, self.domain.gateway)
        with self.assertRaises(TaskAdapterError):
            hub.run("unrecognized request", principal=self.principal)

    def test_missing_capability_fails_during_planning(self):
        class BrokenAdapter(CalligraphyTaskAdapter):
            def plan(self, task):
                return [{"step_id": "missing", "required_capability": "capability.does.not.exist",
                         "operation": "missing_operation"}]
        hub = GeneralIntelligenceHub(self.domain.registry, self.domain.gateway, [BrokenAdapter()])
        with self.assertRaises(TaskPlanningError):
            hub.run({"domain": "calligraphy"}, principal=self.principal, dry_run=True)


if __name__ == "__main__":
    unittest.main()
