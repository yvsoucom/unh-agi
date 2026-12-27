# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

import unittest

from implementation_hub.domains.cross_domain.reference_environment import CrossDomainReferenceEnvironment
from implementation_hub.domains.cross_domain.task_adapter import CalligraphyMusicTaskAdapter
from intelligence_hub.orchestration.general_intelligence import GeneralIntelligenceHub
from universal_notation_hub.gateway.invocation_gateway import AuthorizationDenied


class CrossDomainCoordinationTests(unittest.TestCase):
    def setUp(self):
        self.environment = CrossDomainReferenceEnvironment()
        self.hub = GeneralIntelligenceHub(
            self.environment.registry, self.environment.gateway,
            [CalligraphyMusicTaskAdapter()],
        )
        self.principal = {"allowed_domains": ["domain.calligraphy", "domain.music"]}

    def tearDown(self):
        self.environment.close()

    def test_dry_run_discovers_providers_in_two_domains(self):
        result = self.hub.run({
            "task_type": "calligraphy_with_music", "title": "静夜思",
        }, principal=self.principal, dry_run=True)
        self.assertTrue(result["success"])
        domains = {step["selection_reason"]["domain_match"] for step in result["plan"]}
        self.assertEqual(domains, {"domain.calligraphy", "domain.music"})
        self.assertEqual(result["plan"][-1]["resource_id"], "music.accompaniment.composer")
        self.assertEqual(result["dependency_graph"]["parallel_ready_batches"][-1], ["render", "music"])

    def test_cross_domain_execution_coordinates_outputs(self):
        result = self.hub.run({
            "task_type": "calligraphy_with_music", "title": "静夜思",
            "style": "running",
        }, principal=self.principal)
        self.assertTrue(result["success"])
        self.assertEqual(len(result["trace"]), 5)
        self.assertTrue(result["evaluation"]["passed"])
        integrated = result["evaluation"]["integrated_artifact"]
        self.assertIn("<svg", integrated["calligraphy_svg"])
        self.assertEqual(len(integrated["music_events"]), result["outputs"]["music"]["event_count"])
        self.assertEqual(result["outputs"]["music"]["source_text"], result["outputs"]["knowledge"]["text"])

    def test_missing_music_authorization_is_denied_by_gateway(self):
        with self.assertRaises(AuthorizationDenied):
            self.hub.run({
                "task_type": "calligraphy_with_music", "title": "静夜思",
            }, principal={"allowed_domains": ["domain.calligraphy"]})


if __name__ == "__main__":
    unittest.main()
