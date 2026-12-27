<!--
Copyright (c) 2026 Lican Huang
<!--
SPDX-License-Identifier: MIT
See the LICENSE file in the project root for the full license text.
-->

# UNH-AGI Contract Schemas — v1

This directory contains the initial JSON Schema Draft 2020-12 contracts for Milestone 1 (Contract Baseline) of the UNH-AGI Technical Architecture Specification v1.0.

## Files

- `resource-manifest.schema.json`: registration metadata for invokable resources.
- `capability-query.schema.json`: Layer 1 capability-discovery request.
- `invocation-request.schema.json`: common resource invocation envelope.
- `invocation-response.schema.json`: synchronous/asynchronous result envelope.
- `notation-manifest.schema.json`: versioned notation-system description.

## Conventions

- Schema dialect: JSON Schema Draft 2020-12.
- Resource and notation versions use Semantic Versioning syntax.
- Stable IDs identify resources and notation systems independently of endpoints.
- Credentials MUST NOT appear in manifests or request payloads; supply them through secure transport or runtime identity.
- A discoverable resource is not automatically trusted or authorized. Lifecycle, validation, trust, and invocation authorization remain separate checks.
- The schemas validate structural contracts. They do not by themselves establish semantic correctness, trustworthiness, safe execution, or outcome quality.

## Scope and status

These are the first contract-baseline schemas, not a complete implementation of every field described in the architecture specification. Capability-query responses, structured error catalogs, composer-specific payloads, interpreter-specific payloads, and notation-instance envelopes will be specified in subsequent iterations. Schema changes should be versioned and covered by positive, negative, boundary, and compatibility tests.

See [Technical Architecture Specification v1.0](../../docs/UNH-AGI-Technical-Architecture-Specification-v1.0.md), especially Sections 4–10 and Milestone 1.
