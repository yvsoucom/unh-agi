# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""Policy-enforcing invocation gateway between Layer 2 and Layer 3.

No network transport or credentials are provided by default. Callers must inject
an authorizer and a trusted transport adapter explicitly.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Callable, Optional

from universal_notation_hub.registry.resource_registry import (
    RegistryError, ResourceRegistry,
)


class InvocationError(ValueError):
    """Base gateway error."""


class InvocationRejected(InvocationError):
    """Request failed validation or policy checks."""


class AuthorizationDenied(InvocationRejected):
    """Caller is not authorized for the requested operation."""


class InvocationGateway:
    def __init__(
        self,
        registry: ResourceRegistry,
        *,
        authorizer: Optional[Callable[[dict[str, Any], dict[str, Any]], bool]] = None,
        transport: Optional[Callable[..., dict[str, Any]]] = None,
        default_timeout_ms: int = 10_000,
        max_timeout_ms: int = 120_000,
    ):
        if default_timeout_ms < 1 or max_timeout_ms < default_timeout_ms:
            raise ValueError("Invalid gateway timeout configuration")
        self.registry = registry
        self.authorizer = authorizer
        self.transport = transport
        self.default_timeout_ms = default_timeout_ms
        self.max_timeout_ms = max_timeout_ms

    @staticmethod
    def _validate_request(request: dict[str, Any]) -> None:
        if not isinstance(request, dict):
            raise InvocationRejected("Request must be a JSON object")
        required = ("protocol_version", "request_id", "resource_id", "operation", "input")
        missing = [key for key in required if key not in request]
        if missing:
            raise InvocationRejected("Missing request fields: " + ", ".join(missing))
        if request["protocol_version"] != "1.0":
            raise InvocationRejected("Unsupported protocol_version")
        for key in ("request_id", "resource_id", "operation"):
            if not isinstance(request[key], str) or not request[key].strip():
                raise InvocationRejected(key + " must be a non-empty string")
        if not isinstance(request.get("constraints", {}), dict):
            raise InvocationRejected("constraints must be an object")
        if not isinstance(request.get("context", {}), dict):
            raise InvocationRejected("context must be an object")
        if not isinstance(request.get("trace", {}), dict):
            raise InvocationRejected("trace must be an object")
        timeout = request.get("constraints", {}).get("timeout_ms")
        if timeout is not None and (not isinstance(timeout, int) or isinstance(timeout, bool) or timeout < 1):
            raise InvocationRejected("timeout_ms must be a positive integer")
        # Context is deliberately non-secret. Reject common credential-shaped keys.
        secret_names = {"authorization", "access_token", "refresh_token", "password", "secret", "api_key", "client_secret"}
        def inspect(value: Any) -> bool:
            if isinstance(value, dict):
                return any(str(k).lower() in secret_names or inspect(v) for k, v in value.items())
            if isinstance(value, list):
                return any(inspect(v) for v in value)
            return False
        if inspect(request.get("context", {})):
            raise InvocationRejected("Credentials and secret material must not appear in request context")

    @staticmethod
    def _response(request: dict[str, Any], status: str, *, version: str | None = None,
                  output: Any = None, error: dict[str, Any] | None = None,
                  warnings: list[str] | None = None) -> dict[str, Any]:
        result = {
            "protocol_version": "1.0",
            "request_id": request["request_id"],
            "resource_id": request["resource_id"],
            "status": status,
        }
        if version is not None:
            result["resource_version"] = version
        if output is not None:
            result["output"] = output
        if error is not None:
            result["error"] = error
        if warnings:
            result["warnings"] = warnings
        return result

    def invoke(self, request: dict[str, Any], *, principal: dict[str, Any] | None = None) -> dict[str, Any]:
        self._validate_request(request)
        if self.authorizer is None:
            raise AuthorizationDenied("No authorization provider is configured; invocation is denied")
        if self.transport is None:
            raise InvocationRejected("No trusted transport adapter is configured")

        constraints = request.get("constraints", {})
        timeout_ms = constraints.get("timeout_ms", self.default_timeout_ms)
        if timeout_ms > self.max_timeout_ms:
            raise InvocationRejected("Requested timeout exceeds gateway maximum")
        if constraints.get("deadline"):
            try:
                deadline = datetime.fromisoformat(constraints["deadline"].replace("Z", "+00:00"))
                if deadline.tzinfo is None or deadline <= datetime.now(timezone.utc):
                    raise InvocationRejected("Invocation deadline is invalid or has expired")
            except (TypeError, ValueError):
                raise InvocationRejected("deadline must be an ISO-8601 timezone-aware timestamp")

        try:
            manifest = self.registry.get(
                request["resource_id"], request.get("resource_version_constraint")
            )
            route = self.registry.resolve(
                request["resource_id"], manifest["version"],
                allowed_statuses=("published",), require_validated=True,
            )
        except (RegistryError, LookupError) as exc:
            raise InvocationRejected(str(exc)) from exc

        operation = next(
            (op for op in manifest["operations"]
             if op.get("operation_id") == request["operation"]), None
        )
        if operation is None:
            raise InvocationRejected("Operation is not declared by the selected resource")
        if request.get("input_schema") and request["input_schema"] != operation.get("input_schema"):
            raise InvocationRejected("Request input_schema does not match the registered operation")
        if request.get("expected_output_schema") and request["expected_output_schema"] != operation.get("output_schema"):
            raise InvocationRejected("Expected output schema does not match the registered operation")

        policy = manifest.get("access_policy", {})
        allowed = policy.get("allowed_operations")
        if allowed is not None and request["operation"] not in allowed:
            raise AuthorizationDenied("Operation is not allowed by the resource access policy")
        if not self.authorizer(principal or {}, manifest):
            raise AuthorizationDenied("Caller is not authorized for this resource")
        if constraints.get("dry_run"):
            return self._response(request, "accepted", version=manifest["version"],
                                  warnings=["Dry run: transport was not invoked"])

        try:
            raw = self.transport(
                route=route, operation=operation, request=request,
                principal=principal or {}, timeout_ms=timeout_ms,
            )
        except TimeoutError as exc:
            return self._response(
                request, "timed_out", version=manifest["version"],
                error={"code": "EXECUTION_TIMEOUT", "message": str(exc) or "Execution timed out", "retryable": True},
            )
        except Exception as exc:
            return self._response(
                request, "failed", version=manifest["version"],
                error={"code": "TRANSPORT_ERROR", "message": str(exc), "retryable": False},
            )

        if not isinstance(raw, dict) or raw.get("status") not in {"succeeded", "failed", "running", "accepted", "cancelled"}:
            return self._response(
                request, "failed", version=manifest["version"],
                error={"code": "INVALID_TRANSPORT_RESPONSE", "message": "Transport returned an invalid response", "retryable": False},
            )
        status = raw["status"]
        return self._response(
            request, status, version=manifest["version"], output=raw.get("output"),
            error=raw.get("error"), warnings=raw.get("warnings"),
        )
