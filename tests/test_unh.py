# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""UNH-AGI research prototype. Copyright (c) 2026 Lican Huang. MIT License."""
import unittest
from unh_setup import build_system
from experiments.examples import calligraphy_document, music_document, map_calligraphy_to_music
from implementation_hub.domains.painting.notation import example_psr

class UNHTests(unittest.TestCase):
    def setUp(self): self.agent, self.hub = build_system()
    def test_registry_has_multiple_notations(self): self.assertGreaterEqual(len(self.hub.discover()), 4)
    def test_calligraphy_pipeline(self): self.assertTrue(self.agent.execute(calligraphy_document())["success"])
    def test_music_pipeline(self): self.assertTrue(self.agent.execute(music_document())["success"])
    def test_cross_domain_mapping(self):
        mapped = map_calligraphy_to_music(calligraphy_document())
        self.assertEqual(len(mapped["content"]["events"]), 3)
        self.assertTrue(self.agent.execute(mapped)["success"])
    def test_unimplemented_notation_is_registered_but_not_executable(self):
        ok, errors = self.hub.validate("psr", example_psr())
        self.assertTrue(ok)
        with self.assertRaises(LookupError): self.hub.resolve_pipeline("psr")

if __name__ == "__main__": unittest.main()
