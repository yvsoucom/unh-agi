# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

import unittest

from implementation_hub.domains.calligraphy.reference_domain import (
    CalligraphyReferenceDomain, compose_score, notation_manifest,
    resource_manifests, validate_score,
)
from universal_notation_hub.registry.resource_registry import ResourceRegistry


class CalligraphyReferenceDomainTests(unittest.TestCase):
    def setUp(self):
        self.domain = CalligraphyReferenceDomain()

    def tearDown(self):
        self.domain.close()

    def test_known_classical_poem_runs_end_to_end(self):
        result = self.domain.create({"title": "静夜思", "style": "regular"}, principal={
            "subject": "test-user", "allowed_domains": ["domain.calligraphy"]
        })
        self.assertTrue(result["validation"]["valid"])
        self.assertTrue(result["evaluation"]["passed"])
        self.assertEqual(result["artifact"]["media_type"], "image/svg+xml")
        self.assertIn("<svg", result["artifact"]["artifact"])
        self.assertEqual(result["artifact"]["glyph_count"], len(result["score"]["glyphs"]))

    def test_user_supplied_text_is_supported(self):
        result = self.domain.create({"title": "Test", "text": "春眠不觉晓。"},
                                    principal={"allowed_domains": ["domain.calligraphy"]})
        self.assertTrue(result["evaluation"]["passed"])

    def test_unknown_title_requires_text(self):
        with self.assertRaises(RuntimeError):
            self.domain.create({"title": "not in corpus"},
                               principal={"allowed_domains": ["domain.calligraphy"]})

    def test_domain_authorization_is_required(self):
        with self.assertRaises(Exception):
            self.domain.create({"title": "静夜思"}, principal={"allowed_domains": []})

    def test_validator_detects_glyph_sequence_mismatch(self):
        score = compose_score({"text": "明月", "title": "test"})
        score["glyphs"][0]["character"] = "日"
        result = validate_score({"score": score})
        self.assertFalse(result["valid"])
        self.assertTrue(any("glyph sequence" in issue for issue in result["issues"]))

    def test_manifest_and_resource_set_are_consistent(self):
        self.assertEqual(len(resource_manifests()), 4)
        self.assertEqual(notation_manifest()["notation_system_id"], "notation.cwsr-lite")
        with ResourceRegistry() as registry:
            for item in resource_manifests():
                registry.register(item)
            found = registry.search({"required_capabilities": ["calligraphy.score.compose"],
                                     "domain_ids": ["domain.calligraphy"]})
            self.assertEqual([item["resource_id"] for item in found], ["calligraphy.composer"])


if __name__ == "__main__":
    unittest.main()
