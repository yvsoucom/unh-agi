# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

import unittest

from universal_notation_hub.registry.resource_registry import ResourceRegistry
from universal_notation_hub.gateway.invocation_gateway import (
    AuthorizationDenied, InvocationGateway, InvocationRejected,
)


def manifest(status="published", validation="passed"):
    return {
        "resource_id": "demo.renderer", "project_id": "project.demo",
        "resource_type": "implementation_engine", "name": "Demo renderer",
        "description": "Test resource", "domain_ids": ["domain.demo"],
        "version": "1.0.0", "lifecycle_status": status,
        "capabilities": ["render"],
        "operations": [{"operation_id": "render", "input_schema": "demo.in@1", "output_schema": "demo.out@1"}],
        "invocation": {"protocol": "mock", "endpoint_ref": "mock://renderer"},
        "provenance": {"publisher": "tests"},
        "validation": {"status": validation},
        "access_policy": {"visibility": "registered", "allowed_operations": ["render"]},
    }


def request(**changes):
    value = {"protocol_version": "1.0", "request_id": "req-1",
             "resource_id": "demo.renderer", "operation": "render",
             "input": {"text": "hello"}, "input_schema": "demo.in@1"}
    value.update(changes)
    return value


class InvocationGatewayTests(unittest.TestCase):
    def setUp(self):
        self.registry = ResourceRegistry()
        self.registry.register(manifest())
        self.calls = []
        def transport(**kwargs):
            self.calls.append(kwargs)
            return {"status": "succeeded", "output": {"artifact": "mock://result"}}
        self.gateway = InvocationGateway(
            self.registry, authorizer=lambda principal, resource: principal.get("can_render") is True,
            transport=transport,
        )

    def tearDown(self):
        self.registry.close()

    def test_authorized_invocation_uses_injected_transport(self):
        result = self.gateway.invoke(request(), principal={"can_render": True})
        self.assertEqual(result["status"], "succeeded")
        self.assertEqual(result["resource_version"], "1.0.0")
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(self.calls[0]["timeout_ms"], 10_000)

    def test_missing_authorizer_denies_by_default(self):
        gateway = InvocationGateway(self.registry, transport=lambda **kwargs: {"status": "succeeded"})
        with self.assertRaises(AuthorizationDenied):
            gateway.invoke(request())

    def test_unauthorized_principal_is_denied(self):
        with self.assertRaises(AuthorizationDenied):
            self.gateway.invoke(request(), principal={})
        self.assertEqual(self.calls, [])

    def test_unknown_operation_and_schema_mismatch_are_rejected(self):
        with self.assertRaises(InvocationRejected):
            self.gateway.invoke(request(operation="delete"), principal={"can_render": True})
        with self.assertRaises(InvocationRejected):
            self.gateway.invoke(request(input_schema="wrong@1"), principal={"can_render": True})

    def test_secrets_in_context_are_rejected(self):
        with self.assertRaises(InvocationRejected):
            self.gateway.invoke(request(context={"api_key": "secret"}), principal={"can_render": True})

    def test_dry_run_does_not_dispatch(self):
        result = self.gateway.invoke(request(constraints={"dry_run": True}), principal={"can_render": True})
        self.assertEqual(result["status"], "accepted")
        self.assertEqual(self.calls, [])

    def test_unpublished_resource_is_not_invoked(self):
        self.registry.register(manifest(status="testing"), replace=True)
        with self.assertRaises(InvocationRejected):
            self.gateway.invoke(request(), principal={"can_render": True})
        self.assertEqual(self.calls, [])

    def test_timeout_is_normalized(self):
        def timeout(**kwargs):
            raise TimeoutError("mock timeout")
        gateway = InvocationGateway(self.registry, authorizer=lambda p, r: True, transport=timeout)
        self.assertEqual(gateway.invoke(request())["status"], "timed_out")


if __name__ == "__main__":
    unittest.main()
