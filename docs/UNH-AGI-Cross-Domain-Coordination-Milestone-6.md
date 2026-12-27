<!--
Copyright (c) 2026 Lican Huang
<!--
SPDX-License-Identifier: MIT
See the LICENSE file in the project root for the full license text.
-->

# UNH-AGI Milestone 6 — Cross-Domain Intelligence and Coordination

**Status:** Initial local reference integration  
**Branch:** `master`

## Objective

Demonstrate one Layer 1 task coordinated across two independently registered specialist domains. The example combines Calligraphy artwork with a symbolic Music accompaniment. The purpose is to test multi-domain decomposition, per-step capability discovery, cross-domain data handoff, gateway authorization, and integrated evaluation.

## Architecture changes

Layer 1 plan steps may now declare their own `domain_id`. The General Intelligence Hub uses that step-level domain constraint when querying Layer 2, falling back to the task-level domain for single-domain adapters. This preserves the single-domain behavior from Milestone 5 while allowing a composite task to span domains.

The domain adapter declares the task decomposition and data dependencies, but does not select resource IDs. Layer 1 independently resolves each required capability to a published, validated resource manifest. Each operation is invoked through the shared Layer 3 gateway.

## Reference workflow

1. Calligraphy knowledge resource resolves the poem text.
2. Calligraphy composer creates a CWSR-Lite score.
3. Calligraphy validator checks the score.
4. Calligraphy renderer produces an SVG artifact.
5. Music composer consumes the same source text and validated score metadata to produce a symbolic event sequence, with one event per calligraphy glyph.

The integrated evaluation checks that the calligraphy notation is valid, the SVG exists, symbolic music events were produced, the music event count matches the glyph count, and both domain outputs share the same source text.

## Authorization and safety

The shared reference environment requires the principal to be authorized for every domain declared by a resource. The Calligraphy and Music resources remain independently registered under `domain.calligraphy` and `domain.music`. Missing Music authorization causes the Music invocation to be rejected by the gateway; discovery alone does not grant permission.

The Music implementation is symbolic only. It does not synthesize audio, claim musical quality, or produce a performance. The example's one-event-per-glyph relationship is a transparent coordination heuristic, not a general theory of mapping poetry to music.

## Limitations and next research questions

- Task decomposition is supplied by a deterministic adapter, not autonomously inferred from arbitrary language.
- Steps execute sequentially; dependency DAG scheduling, parallelism, replanning, retry/compensation, and partial-result recovery are future work.
- Provider selection remains deterministic and metadata-based, not quality-calibrated.
- The integrated evaluator checks structural correspondence, not aesthetic quality or deep semantic equivalence.
- The environment is local/in-process and introduces no arbitrary network or shell execution.
- This milestone is evidence of cross-domain orchestration plumbing, not proof of AGI.

## Files

- `intelligence_hub/orchestration/general_intelligence.py` (step-level domain selection)
- `implementation_hub/domains/music/reference_resource.py`
- `implementation_hub/domains/cross_domain/reference_environment.py`
- `implementation_hub/domains/cross_domain/task_adapter.py`
- `tests/test_cross_domain_coordination.py`

## Verification status

Unit tests are committed but have not been executed in this milestone. No passing-test claim is made.
