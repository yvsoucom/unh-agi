<!--
Copyright (c) 2026 Lican Huang
<!--
SPDX-License-Identifier: MIT
See the LICENSE file in the project root for the full license text.
-->

# UNH-AGI Invocation Gateway — Milestone 3

**Status:** Initial reference implementation  
**Layer boundary:** Layer 2 resource discovery/resolution → gateway policy boundary → Layer 3 transport/execution.

## Purpose

The gateway turns a validated invocation request into a controlled dispatch decision. It is intentionally separate from the Layer 2 registry: registry resolution supplies versioned route metadata but does not authorize a caller or execute a resource.

## Request lifecycle

1. Validate the request envelope and protocol version.
2. Require explicitly configured authorization and transport adapters; fail closed if either is absent.
3. Resolve an exact resource version (or require the registry's unambiguous single version).
4. Require the resource to be published and validation evidence to pass.
5. Confirm the requested operation is declared and any supplied input/output schema identifiers match the manifest.
6. Apply the resource's declared allowed-operation restriction.
7. Ask the injected authorizer to authorize the principal against the resource manifest.
8. Honor bounded timeout and optional timezone-aware deadline.
9. For dry-run requests, return accepted without dispatch.
10. Dispatch through the injected trusted transport and normalize execution status/errors.

## Security decisions

- No default network client, shell execution, plugin loading, or arbitrary endpoint fetch exists.
- Authorization is deny-by-default. A caller must inject an authorization provider.
- Dispatch is unavailable unless a trusted transport adapter is injected.
- Credentials are not accepted in request context; secrets belong in the trusted runtime/transport identity layer.
- The gateway passes the principal to the adapter only after authorization. Adapters remain responsible for secure credential resolution, TLS, endpoint allowlisting, and transport-level policy.
- The gateway does not treat a registry entry, passing validation status, or a published lifecycle state as proof of caller authorization.
- Dry-run checks authorization and routing but never calls the transport.
- The initial adapter contract is synchronous. Production adapters must implement real cancellation, network isolation, bounded resource use, idempotency, and audit logging.

## Response behavior

Responses retain protocol version, request ID, resource ID, selected resource version, and normalized status. Transport timeouts become `timed_out`; transport exceptions become a non-retryable `TRANSPORT_ERROR`; malformed adapter responses become `INVALID_TRANSPORT_RESPONSE`. A future increment should validate every response against the published JSON Schema and validate output payloads against operation output schemas.

## Deliberate limitations

- JSON Schema validation is not yet performed by this standard-library reference implementation. The gateway checks envelope structure and schema identifiers, not the full shape of arbitrary input/output payloads.
- Input/output schema references are compared with the operation manifest but are not dereferenced.
- The authorizer is an injected policy decision point, not a complete identity provider or policy engine.
- The transport is an injected adapter; no external network calls are made by this package.
- No async jobs, cancellation endpoint, retry orchestration, circuit breaker, federation, or artifact-store integration is implemented.
- The registry currently returns declared access policy as metadata; gateway enforcement here covers allowed operations plus the injected authorization decision.

## Tests

Run from the repository root:

```bash
python -m unittest tests.test_invocation_gateway -v
```

Tests use a mock transport and do not contact external endpoints. They cover deny-by-default authorization, authorized dispatch, operation/schema mismatch, secret-shaped context rejection, dry-run, unpublished resources, and timeout normalization.
