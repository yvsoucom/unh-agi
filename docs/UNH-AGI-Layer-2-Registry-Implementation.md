<!--
Copyright (c) 2026 Lican Huang
<!--
SPDX-License-Identifier: MIT
See the LICENSE file in the project root for the full license text.
-->

# Layer 2 Resource Registry and Capability Resolver — Implementation Note

**Status:** Initial local implementation  
**Architecture baseline:** UNH-AGI Technical Architecture Specification v1.0  
**Scope:** Milestone 2 foundation; no remote federation or network invocation yet.

## What was added

The existing notation registry remains in place. A complementary `ResourceRegistry` stores versioned resource manifests in SQLite, supports capability queries, and resolves stable resource IDs to route metadata.

- SQLite persistence with an in-memory mode for tests.
- Composite identity `(resource_id, version)`; conflicting duplicate registrations are rejected unless an explicit replacement is requested.
- Capability matching requires all requested capabilities to be declared by the resource's capability tags or operation IDs.
- Domain, lifecycle, validation, notation-version, and exclusion filters.
- Exact-version lookup; ambiguous unversioned lookup is rejected when multiple versions exist.
- Route resolution returns protocol and non-secret endpoint reference only.
- Resolution defaults to published resources with passing validation evidence.
- Credential-bearing endpoint URLs are rejected.

## Security and trust boundaries

Registration and discovery do not authenticate a caller, authorize execution, verify publisher signatures, or prove that a resource is safe. The returned endpoint reference is route metadata, not an invocation token. Layer 3's invocation gateway must perform identity, authorization, secret resolution, sandboxing, and side-effect policy checks before execution.

## Deliberate limitations

- Local SQLite registry only; federation and remote registry adapters remain future work.
- Capability matching is exact set inclusion, not semantic search.
- No endpoint health checks or active route probing.
- No network invocation is performed by the resolver.
- The module validates core invariants but full JSON Schema validation and conformance tooling remain to be integrated.

## Test coverage

Unit tests cover registration, capability discovery, route resolution, persistence, multi-version ambiguity, lifecycle/validation filtering, credential rejection, and explicit replacement.

Run with:

```bash
python -m unittest tests.test_resource_registry -v
python -m unittest discover -s tests -v
```
