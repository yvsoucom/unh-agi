# UNH-AGI v0.6.1

**Author:** Lican Huang  
**License:** MIT  
**Copyright:** (c) 2026 Lican Huang

UNH-AGI is a local research prototype for investigating the **Universal Notation Hypothesis**: whether a general intelligence architecture can coordinate knowledge, notations, interpreters, implementations, and tools through explicit, validated representations.

The current repository contains a three-layer architecture, local reference workflows, and a growing set of planning, execution, learning, reasoning, and meta-evaluation components. It is a research prototype—not a claim that AGI has been achieved.

> **Current development priority:** make the existing system work as one integrated, reproducible application; verify it end to end; only then add further intelligence capabilities.

## Architecture

UNH-AGI is one system containing three principal functional layers. The project itself can provide capabilities across all three layers; they are not three external hubs that UNH-AGI must depend on. The layers may be implemented internally, while hub interfaces provide a way to discover and invoke capabilities offered by other independent projects.

1. **Layer 1 — General Intelligence: User Task Understanding, Notation System Development and Reasoning:** understands the user's request, intent, goals, requirements, and constraints; formalizes tasks; identifies relevant domains; discovers, evaluates, and matches domain-specific notation systems; authors task-specific notation instances; develops or evolves notation systems when representational gaps exist; reasons about tasks, decomposes them, plans dependencies, coordinates execution, and evaluates outcomes against the user's intent.
2. **Layer 2 — Universal Notation and Resource Infrastructure:** provides shared infrastructure for notation-system definitions and versions, notation instances and references, knowledge, resource manifests, capability descriptions, mappings, compatibility, validation, provenance, lifecycle management, and route resolution.
3. **Layer 3 — Interpretation and Implementation:** interprets and implements validated notation representations through specialist composers, interpreters, runtimes, tools, and services to produce outputs and real or computational outcomes.

**Important distinction:** task-specific notation authoring creates an instance using an existing notation system. Notation-system development creates, extends, or evolves the representational system itself. Layer 1 performs the intellectual work and proposes changes; Layer 2 provides controlled registration, validation, versioning, discovery, and publication; Layer 3 supplies compatible interpretation and implementation. UNH-AGI can use its own internal resources or discover and invoke resources from other projects through hub interfaces and the controlled Invocation Gateway.

The layers have distinct responsibilities but do not have to be separate servers, services, or projects. A hub is an integration/discovery interface for connecting projects and resources; it is not another architectural layer and does not mean the three layers must be outsourced. Layer 2 discovery is not authorization, and a valid notation or successful invocation is not proof that the user's goal was achieved.

## Current implementation

### Core architecture and reference workflows

- **Layer 2 resource registry:** local SQLite-backed, versioned resource manifests; capability/domain/notation filtering; lifecycle and validation constraints; exact-version resolution. Discovery returns route metadata and does not execute resources.
- **Layer 3 Invocation Gateway:** checks request structure, resource and operation eligibility, schema identifiers, and caller authorization. It fails closed when an authorizer or trusted transport is not configured. Transport is injected; the repository does not provide a general-purpose network client.
- **Calligraphy reference domain:** a local CWSR-Lite pipeline for text lookup, score composition, validation, and SVG text-layout rendering.
- **Cross-domain reference workflow:** coordinates Calligraphy with symbolic Music events through separately registered resources and the shared gateway.
- **General Intelligence Hub orchestration baseline:** domain adapters declare capability and operation requirements; the current hub resolves providers through Layer 2 and dispatches through Layer 3. This is a bounded orchestration baseline, not yet a complete general-purpose input-understanding and notation-development capability.

### Layer 1 General Intelligence: current components and gaps

The repository contains modular planning, learning, reasoning, and meta-evaluation capabilities. Their presence does not mean that the complete General Intelligence lifecycle—general user-task understanding, domain identification, notation matching and authoring, and notation-system development—is already implemented or integrated into every runnable workflow:

- **Milestone 7 — Dependency-graph planning:** validates task graphs, detects cycles and invalid dependencies, and identifies parallel-ready batches.
- **Milestone 8 — Autonomous semantic planning:** accepts an injected decomposition provider, validates its proposed graph, resolves capability requirements against eligible Layer 2 resources, and supports bounded replanning.
- **Milestone 9 — Execution and recovery:** executes dependency-ready steps with bounded parallelism, dispatches through the gateway, retries only when the gateway reports retryability and the operation is declared idempotent, and supports bounded replanning/output reuse.
- **Milestone 10 — Experience memory and strategic learning:** records compact run metadata and observational strategy statistics; produces human-reviewable proposals rather than silently changing policies.
- **Milestone 11 — Knowledge intake and transfer:** provenance-tracks caller-supplied knowledge, quarantines it for review, supports lexical retrieval, and proposes cross-domain strategy candidates requiring target-domain validation.
- **Milestone 12 — Scientific discovery workbench:** proposes unvalidated hypotheses and experiment protocols; requires human review before recording aggregate results. It does not run experiments or establish causality.
- **Milestone 13 — Meta-reasoning:** assesses plan integrity, execution traces, goal-evaluation evidence, and replanning overhead; records compact diagnostics and bounded, advisory recommendations.

See the milestone implementation notes in [docs](docs/) and the consolidated [project discussion record](docs/UNH-AGI-Project-Discussion-Record.md).

## Run the current command-line demonstrations

Requires **Python 3.10 or later** and uses the Python standard library for the current local prototype. Run commands from the repository root:

```bash
python __main__.py registry
python __main__.py discover --task "create calligraphy using brush strokes" --domain calligraphy
python __main__.py plan-route
python __main__.py route
python __main__.py calligraphy
python __main__.py music
python __main__.py cross-domain
python __main__.py notation-lab
```

These commands are the repository's existing deterministic demonstration entry point. They exercise the legacy/reference demo system assembled by `unh_setup.py`; they should not be interpreted as proof that all Milestones 7–13 components are already integrated into a single autonomous runtime.

Run the complete unit-test suite from the repository root:

```bash
python -m unittest discover -s tests -v
```

Focused tests can also be run individually, for example:

```bash
python -m unittest tests.test_resource_registry -v
python -m unittest tests.test_invocation_gateway -v
python -m unittest tests.test_calligraphy_reference_domain -v
python -m unittest tests.test_cross_domain_coordination -v
python -m unittest tests.test_autonomous_planning -v
python -m unittest tests.test_autonomous_execution -v
python -m unittest tests.test_experience_memory -v
python -m unittest tests.test_milestone_11_learning -v
python -m unittest tests.test_milestone_12_scientific_discovery -v
python -m unittest tests.test_milestone_13_metacognition -v
```

**Verification status:** this README does not assert that the complete suite currently passes. Establish a fresh test baseline in the target environment and report only tests that have actually been executed.

## Important design and research boundaries

- The current task intake and reference adapters are deterministic and narrow; they are not general natural-language understanding, broad domain identification, or robust notation-system matching.
- General-purpose notation-system authoring, autonomous notation-system development/evolution, and a governed end-to-end lifecycle for publishing newly developed notation systems remain architectural goals, not completed capabilities.
- Semantic task decomposition requires an injected provider. No foundation model is bundled as the autonomous planner.
- Resource capability matching and experience/knowledge retrieval are currently deterministic or lexical, not deep semantic understanding.
- Provider planning metadata and meta-reasoning scores are heuristics, not empirically calibrated measures.
- Knowledge acquisition accepts caller-supplied content; it does not autonomously crawl the web or independently verify factuality, source authenticity, or license claims. New knowledge is quarantined pending review.
- Strategic learning and cross-domain transfer produce recommendations; they do not automatically modify planner policy, provider ranking, permissions, or model weights.
- The scientific-discovery workbench designs protocols and records reviewed aggregate results; it does not recruit participants, execute experiments, or establish statistical significance or causality.
- The Calligraphy renderer emits SVG text layout. It does not simulate brush pressure, ink physics, paper texture, or authentic brush dynamics.
- The Music reference implementation emits symbolic events only; it does not synthesize audio.
- Painting and mathematical notation do not yet have complete executable domain pipelines.
- The Invocation Gateway requires explicitly injected authorization and trusted transport adapters. Layer 2 validation and Layer 3 authorization remain mandatory for operational execution.
- Automatic rollback/compensation, durable execution checkpoints, production-grade quotas, remote registry federation, and general-purpose external service execution are not claimed.

## Development direction

Milestone 14 (autonomous cognitive strategy selection and benchmark-driven intelligence optimization) is **deferred**, not cancelled. The immediate work is operational integration and verification:

1. Audit the repository structure, runtime entry points, configuration, persistence, and contracts across Layers 1–3.
2. Establish a real test baseline; separate environment/setup problems from code defects.
3. Fix the smallest set of integration and reliability issues revealed by that baseline.
4. Add end-to-end coverage and reproducible Calligraphy and cross-domain demonstrations.
5. Evaluate an unfamiliar task to expose generality limits.
6. Improve installation, configuration, startup, expected-output, and troubleshooting documentation.

Continue development on the long-lived `dev-0.6` branch. The stable release baseline remains **v0.6.1**. Do not create a release, pull request, merge, or version bump without explicit direction.

## Historical note: v0.5 route optimization

The v0.5 work introduced quality-aware notation-mapping route selection using declared reliability, estimated semantic loss, and relative execution-cost metadata. The route weights are planning heuristics supplied by integrators, not empirically calibrated measurements. This is a historical capability, not the current release headline; the project has since advanced through the v0.6/v0.6.1 planning and execution work and Milestones 10–13.

For the architecture rationale and decision history, see the [project discussion record](docs/UNH-AGI-Project-Discussion-Record.md). For the MIT terms, see [LICENSE](LICENSE).
