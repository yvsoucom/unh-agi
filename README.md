<!--
Copyright (c) 2026 Lican Huang
SPDX-License-Identifier: MIT
See the LICENSE file in the project root for the full license text.
-->

# UNH-AGI v0.6.1

**Author:** Lican Huang  
**License:** MIT  
**Copyright:** (c) 2026 Lican Huang

UNH-AGI is a local research prototype for demonstrating the **Universal Notation Hypothesis**: if general intelligence can understand, reason, and communicate through structured notations—with large language models (LLMs) being a plausible existing foundation for some of these capabilities—then the UNH three-layer architecture may provide a systematic path for connecting that intelligence to the broad range of physical-world intelligence and capabilities. Through notation systems, shared infrastructure, and interpretation/implementation, the architecture aims to connect abstract understanding and reasoning with perception, modeling, planning, control, and action across physical systems, devices, machines, and tools. This is a research hypothesis and architectural objective, not a claim that current LLMs already possess complete general intelligence or that UNH-AGI can already control all physical systems.

The current repository contains an early implementation of the three-layer architecture, local reference workflows, and a growing set of planning, execution, learning, reasoning, and meta-evaluation components. The project is intended to demonstrate and progressively validate the pathway from notation-based general intelligence to coordinated physical-world capabilities; it remains a research prototype, not a claim that AGI or universal physical intelligence has been achieved.

> **Current development priority:** make the existing system work as one integrated, reproducible application; verify it end to end; only then add further intelligence capabilities.

## Architecture

UNH-AGI is one system containing three principal functional layers. The project itself can provide capabilities across all three layers; they are not three external hubs that UNH-AGI must depend on. The layers may be implemented internally, while hub interfaces provide a way to discover and invoke capabilities offered by other independent projects.

1. **Layer 1 — User Task Understanding, Notation System Development and Reasoning:** understands the user's request, intent, goals, requirements, and constraints; identifies the relevant domains; and determines what representations and capabilities the task requires. It uses the **Notation System Hub** to discover, retrieve, inspect, compare, and select the specific domain notation systems needed for the task, including their definitions, versions, schemas, rules, and usage constraints. It then authors task-specific notation instances with those systems, reasons over the resulting representations, and—when no suitable system exists—designs, extends, or evolves a notation system and submits it through the appropriate governed registration and validation process. Layer 1 also includes task-specific composers that construct or transform domain representations, decomposes tasks, plans dependencies, coordinates execution, and evaluates outcomes against the user's intent. When a required composing capability is better provided externally, Layer 1 may discover and invoke a composer or other Layer 1 capability registered by another project through the appropriate Layer 1 hub.
2. **Layer 2 — Universal Notation and Resource Infrastructure:** provides the shared infrastructure and governed services for notation-system definitions and versions, notation instances and references, knowledge, resource manifests, capability descriptions, mappings, compatibility, validation, provenance, lifecycle management, and route resolution. Layer 2 uses or exposes a **Layer 2 Infrastructure Hub** so the system can discover and obtain the specific infrastructure resources required for a task—for example, a particular notation repository, schema/definition service, knowledge source, resource registry, mapping set, validator, or versioned manifest. The hub resolves which concrete Layer 2 resource is suitable; the layer remains responsible for its contracts, validation, provenance, versioning, and controlled access.
3. **Layer 3 — Interpretation and Implementation:** interprets and implements validated notation representations through interpreters, compilers, renderers, simulators, runtimes, tools, and services to produce outputs and real or computational outcomes. Layer 3 uses or exposes a **Layer 3 Interpretation and Implementation Hub** so the system can discover and obtain the specific execution capabilities required by the selected notation systems and task—for example, a notation-specific parser, interpreter, compiler, renderer, simulator, runtime, tool, or external service. The hub identifies compatible implementations and their supported operations and versions; execution is still dispatched through the controlled invocation path and remains subject to authorization, validation, and runtime safeguards.

**How the hubs work together:** Layer 1 first understands the task and identifies the required domains and representations. It consults the **Notation System Hub** to obtain the specific notation systems that can express the task, then authors task-specific notation instances using the selected systems and applies Layer 1 composing capabilities to construct or transform those representations. If needed, it can use the appropriate Layer 1 hub to discover and invoke a composer or other Layer 1 capability registered by another project. Layer 2's hub is consulted for the concrete infrastructure resources needed to register, retrieve, validate, map, version, and govern those notations and related knowledge. Layer 3's hub is consulted for concrete interpreters and implementations that can consume the validated notation and carry out the requested operations. The three hub lookups are capability- and requirement-driven: the system should select the particular notation systems, infrastructure resources, and implementations needed for the current task rather than assume that one fixed provider handles every task.

**Important distinction:** task-specific notation authoring creates an instance using an existing notation system. Notation-system development creates, extends, or evolves the representational system itself. Layer 1 performs the intellectual work, notation authoring, composing, and proposes notation-system changes; it may also invoke compatible Layer 1 capabilities from other projects through a Layer 1 hub. Layer 2 provides controlled registration, validation, versioning, discovery, and publication; Layer 3 supplies compatible interpretation and implementation. UNH-AGI can use resources implemented inside this project or discover and invoke suitable resources from other independent projects through the corresponding hub interfaces and the controlled Invocation Gateway.

The layers have distinct responsibilities but do not have to be separate servers, services, or projects. A hub is an integration and discovery interface for locating specific capabilities and resources across internal modules or connected projects; it is not another architectural layer and does not mean the three layers must be outsourced. Discovering a resource through a hub does not itself authorize its use: Layer 2 governance and Layer 3 invocation authorization remain in force. A valid notation or successful invocation is also not proof that the user's goal was achieved.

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
