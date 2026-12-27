<!--
Copyright (c) 2026 Lican Huang
<!--
SPDX-License-Identifier: MIT
See the LICENSE file in the project root for the full license text.
-->

# UNH-AGI Milestone 5 — General Intelligence Hub Integration

**Status:** Initial local orchestration implementation  
**Branch:** `master`

## Objective

Extend the existing Intelligence Hub prototype rather than replace it. This milestone adds a resource-oriented orchestration path that interprets tasks through domain adapters, discovers providers by capability, executes through the shared gateway, and evaluates outcomes.

## Responsibility boundaries

- **General Intelligence Hub:** adapter selection, plan resolution, provider discovery, ordered orchestration, trace capture, and final evaluation.
- **Domain task adapter:** domain-specific task interpretation and declarative capability requirements, operation names, schemas, input construction, output handling, and evaluation. It does not select concrete resource IDs.
- **Layer 2 ResourceRegistry:** filters providers by capability, domain, notation compatibility, lifecycle status, and validation status.
- **InvocationGateway:** independently checks resource version, operation, authorization, lifecycle/validation, and trusted transport.
- **Layer 3 specialist resources:** perform domain operations.

The core contains no Calligraphy resource IDs, poem knowledge, CWSR semantics, or renderer logic.

## Plan resolution and selection

Each plan step declares a required capability and operation, with optional schema IDs, notation constraints, allowed lifecycle statuses, and excluded resource IDs. The hub queries Layer 2, confirms operation and schema identifiers, then selects deterministically by resource ID and version. Selection rationale and candidate count are retained in the plan.

This baseline is explainable but not semantic ranking, empirically calibrated quality optimization, health-aware routing, or proof of provider trust. The gateway independently enforces authorization and route checks.

## Calligraphy reference demonstration

`CalligraphyTaskAdapter` demonstrates four steps:
1. `calligraphy.text.lookup` / `lookup_text`
2. `calligraphy.score.compose` / `compose_score`
3. `calligraphy.score.validate` / `validate_score`
4. `calligraphy.artifact.render` / `render_svg`

The hub discovers providers from registered manifests; the adapter declares capability needs but does not hardcode provider resource IDs. The run returns a resolved plan, step trace, intermediate outputs, and evaluation checks. An explicit principal must authorize `domain.calligraphy`.

The deterministic intake adapter accepts structured task dictionaries and a narrow text pattern for Calligraphy/书法 requests naming 静夜思 or “quiet moonlight”. It is not a general natural-language understanding model. Unknown titles are rejected unless exact user text is supplied.

## Safety and limitations

- Dry-run resolves a complete plan without invoking transport.
- Every real operation uses the existing gateway; no arbitrary network or shell execution is introduced.
- Gateway remains fail-closed without an authorizer and trusted transport.
- Provider selection is deterministic, not learned or quality-calibrated.
- Plans are ordered sequences; dependency graphs, parallel execution, replanning, retries, compensation, and long-running jobs remain future work.
- Adapter contract is pluggable, but autonomous adapter generation and AD-CDE are not implemented.
- Renderer still emits SVG text layout, not brush physics or PNG/PDF.
- This milestone does not establish AGI; it demonstrates an extensible orchestration seam between a domain-independent core and a specialist adapter.

## Files

- `intelligence_hub/orchestration/general_intelligence.py`
- `intelligence_hub/orchestration/__init__.py`
- `intelligence_hub/__init__.py`
- `implementation_hub/domains/calligraphy/task_adapter.py`
- `tests/test_general_intelligence_hub.py`

## Verification status

Unit tests are committed but have not been run as part of this milestone. No passing-test claim is made.
