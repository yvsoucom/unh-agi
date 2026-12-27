# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

import tempfile
from concurrent.futures import ThreadPoolExecutor
import unittest
from pathlib import Path

from universal_notation_hub.registry.resource_registry import (
    AmbiguousResourceError, RegistryError, ResourceRegistry,
)


def manifest(version="1.0.0", status="published", validation="passed", endpoint="https://service.example/run"):
    return {
        "resource_id": "demo.renderer",
        "project_id": "project.demo",
        "resource_type": "implementation_engine",
        "name": "Demo renderer",
        "description": "Renders demo notation",
        "domain_ids": ["domain.demo"],
        "version": version,
        "lifecycle_status": status,
        "capabilities": ["render"],
        "operations": [{"operation_id": "render", "input_schema": "demo.in@1", "output_schema": "demo.out@1"}],
        "notation_support": [{"notation_system_id": "notation.demo", "versions": ["1.0.0"], "role": "consumer"}],
        "invocation": {"protocol": "https-json", "endpoint_ref": endpoint},
        "provenance": {"publisher": "UNH-AGI tests"},
        "validation": {"status": validation, "evidence_refs": ["test:evidence"]},
        "access_policy": {"visibility": "registered", "authentication_profile": "test"},
    }


class ResourceRegistryTests(unittest.TestCase):
    def test_register_search_and_resolve(self):
        with ResourceRegistry() as registry:
            registry.register(manifest())
            found = registry.search({
                "query_id": "q1", "required_capabilities": ["render"],
                "domain_ids": ["domain.demo"],
            })
            self.assertEqual(len(found), 1)
            route = registry.resolve("demo.renderer", "1.0.0")
            self.assertEqual(route["endpoint_ref"], "https://service.example/run")
            self.assertEqual(route["operations"], ["render"])

    def test_persistence_across_connections(self):
        with tempfile.TemporaryDirectory() as directory:
            db = Path(directory) / "registry.sqlite3"
            with ResourceRegistry(db) as first:
                first.register(manifest())
            with ResourceRegistry(db) as second:
                self.assertEqual(second.get("demo.renderer")["version"], "1.0.0")

    def test_versions_require_explicit_selection(self):
        with ResourceRegistry() as registry:
            registry.register(manifest("1.0.0"))
            registry.register(manifest("1.1.0"))
            with self.assertRaises(AmbiguousResourceError):
                registry.get("demo.renderer")
            self.assertEqual(registry.get("demo.renderer", "1.1.0")["version"], "1.1.0")

    def test_unvalidated_or_unpublished_resources_are_not_resolved(self):
        with ResourceRegistry() as registry:
            registry.register(manifest(status="testing"))
            with self.assertRaises(RegistryError):
                registry.resolve("demo.renderer", "1.0.0")
            self.assertEqual(registry.search({
                "query_id": "q", "required_capabilities": ["render"]
            }), [])

    def test_credentials_in_endpoint_are_rejected(self):
        with ResourceRegistry() as registry:
            with self.assertRaises(RegistryError):
                registry.register(manifest(endpoint="https://user:secret@service.example/run"))

    def test_concurrent_registry_reads_are_thread_safe(self):
        with ResourceRegistry() as registry:
            registry.register(manifest())
            def read(index):
                if index % 3 == 0:
                    return registry.get("demo.renderer", "1.0.0")["resource_id"]
                if index % 3 == 1:
                    return registry.resolve("demo.renderer", "1.0.0")["operations"][0]
                return len(registry.search({"required_capabilities": ["render"]}))
            with ThreadPoolExecutor(max_workers=8) as pool:
                results = list(pool.map(read, range(64)))
            self.assertEqual(results[0], "demo.renderer")
            self.assertEqual(results[1], "render")
            self.assertEqual(results[2], 1)

    def test_conflicting_duplicate_requires_explicit_replace(self):
        with ResourceRegistry() as registry:
            registry.register(manifest())
            changed = manifest()
            changed["description"] = "Changed description"
            with self.assertRaises(RegistryError):
                registry.register(changed)
            registry.register(changed, replace=True)
            self.assertEqual(registry.get("demo.renderer")["description"], "Changed description")


if __name__ == "__main__":
    unittest.main()
