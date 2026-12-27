<!--
Copyright (c) 2026 Lican Huang
<!--
SPDX-License-Identifier: MIT
See the LICENSE file in the project root for the full license text.
-->

# UNH-AGI Master Research and Development Roadmap
**Document status:** Proposed research and development roadmap  
**Repository:** `yvsoucom/unh-agi`  
**Baseline reviewed:** `master`, README describes UNH-AGI v0.5.0  
**Date:** 2026-12-26

## 1. Purpose

This roadmap consolidates the architecture discussions about UNH-AGI's three-layer architecture, specialist domain integration, resource invocation, human-guided domain development, autonomous domain development, and the conditions under which the system could support a defensible AGI research claim.

UNH-AGI is a research architecture based on the Universal Notation Hypothesis (UNH). The central research proposition is that a domain-independent intelligence system may achieve broad problem-solving generality by discovering, composing, coordinating, and evaluating distributed knowledge, notation systems, composers, interpreters, and implementation capabilities.

This is a research hypothesis, not a claim that the current prototype is AGI.

## 2. Core architectural model

Retain three principal functional layers:

### Layer 1 — General Intelligence Hub
Responsibilities:
- Receive multimodal user tasks (text, voice, image, video, files, structured input).
- Interpret intent, goals, constraints, context, and expected outcomes.
- Decompose tasks into subtasks and identify required capabilities.
- Discover and select specialist resources through Layer 2.
- Orchestrate single-domain and cross-domain workflows.
- Validate intermediate and final results against the original task.
- Manage clarification, recovery, feedback, and human approval.

Layer 1 should be domain-independent. It coordinates specialist capabilities rather than embedding every domain's full expertise or implementation.

### Layer 2 — Knowledge and Universal Notation Hub
Responsibilities:
- Register and discover domain knowledge services, notation systems, composers, interpreters, and implementation capabilities.
- Maintain stable resource identities, metadata, contracts, versions, dependencies, provenance, trust and validation status.
- Represent compatibility relationships and mappings between notation systems.
- Resolve resource identities to current invocation routes.
- Support local and remote hubs and approved external resource discovery.

Layer 2 is more than a document database: it is a discovery, metadata, compatibility, governance, and resource-resolution infrastructure.

### Layer 3 — Interpretation and Implementation Hub
Responsibilities:
- Validate that a notation instance is supported by a selected interpreter.
- Invoke software, models, algorithms, APIs, simulations, or authorized physical systems.
- Apply execution permissions, isolation, and safety controls.
- Return structured outputs, artifacts, logs, errors, and evaluation evidence.

The multimodal interface is an entry point, not necessarily a fourth intelligence layer.

## 3. Resource invocation model

Use the lifecycle:

**Discover → Select → Resolve → Invoke → Validate → Continue**

A resource must be called by a stable registered `resource_id` and declared `operation`, not merely by a display name.

A resource registration should describe at least:
- Stable resource ID and resource type.
- Domain and supported tasks/capabilities.
- Notation-system IDs and supported versions, where applicable.
- Operations and input/output schema identifiers.
- Version and dependencies.
- Endpoint or local invocation route and protocol adapter.
- Provenance, validation state, trust status, and access policy.

A common invocation envelope should include:
- `request_id`
- `resource_id`
- `operation`
- `input`
- `expected_output`
- `constraints` (such as timeout and execution limits)
- authorization context handled securely by the runtime

The hub/connector resolves the resource ID to a route and performs protocol-specific communication (for example, REST, local service call, or message queue). The resource performs its specialized operation. Layer 1 remains responsible for task-level orchestration and validation.

Production protocol requirements include authentication, authorization, timeouts, retries, cancellation, idempotency, asynchronous job status, structured errors, schema versioning, audit logs, privacy rules, sandboxing, health checks, fallback selection, and explicit approval for consequential external actions.

## 4. Specialist domains: human-developed and integrated

A specialist domain may be developed by a human expert, an autonomous development process, or a human–AI collaboration. Human development of specialist domains does not by itself prevent the overall architecture from being a candidate AGI architecture.

The important question is whether Layer 1 contributes genuinely general capabilities: understanding unfamiliar tasks, reasoning, selecting and combining resources, adapting when an exact workflow is absent, and evaluating results.

Each specialist domain should expose its capabilities through the registration and invocation contracts. Its internal implementation can remain independent of Layer 1.

### Reference example: Calligraphy Project

User request:

> I want to write a calligraphy of Li Bai's poem about quiet moonlight.

Likely intended work: Li Bai's 《静夜思》 (Quiet Night Thought). If the poem identity or exact text is uncertain, Layer 1 should ask the user to confirm rather than silently assuming.

Potential workflow:
1. Layer 1 interprets the request and identifies a Chinese calligraphy task.
2. Layer 2 discovers the Calligraphy Project's knowledge service, notation system, composer, and renderer.
3. The knowledge service verifies the poem text and relevant character/style information.
4. Layer 1 creates a structured task request with the poem, author, language, layout preferences, requested output formats, and unresolved choices.
5. The calligraphy composer generates a versioned calligraphy notation/score.
6. The score is validated for syntax, semantics, completeness, and renderer compatibility.
7. Layer 3 invokes the calligraphy interpreter/renderer.
8. The renderer returns real artifact references (for example, PNG and PDF), metadata, and execution status.
9. Layer 1 verifies the artifacts and presents them to the user.

A score may eventually encode character/glyph choices, stroke geometry and order, brush pressure and velocity, ink properties, spatial layout, and composition parameters, to the extent supported by the formal notation. A simplified JSON example is not a substitute for a complete notation specification.

The same pattern can be reused for music, mathematics, robotics, painting, engineering, and other domains.

## 5. Autonomous Domain Creation, Development and Evolution (AD-CDE)

Add AD-CDE as a cross-layer capability, not necessarily as a fourth principal architecture layer.

Its purpose is to identify capability gaps and coordinate the creation, extension, testing, registration, and maintenance of specialist domains.

Proposed lifecycle:
1. Detect a missing or inadequate capability.
2. Define the domain-development objective and acceptance criteria.
3. Research the domain using trusted sources, existing hubs, tools, and human experts.
4. Build and verify a structured domain knowledge model.
5. Specify or select a notation system and formal semantics.
6. Develop or adapt a notation composer.
7. Develop or integrate an interpreter and implementation engine.
8. Integrate the components through declared contracts.
9. Test syntax, semantics, functional correctness, robustness, and performance.
10. Obtain required expert review and human authorization.
11. Register a versioned specialist domain in Layer 2.
12. Monitor real use, collect evidence, and propose controlled improvements.

AD-CDE may coordinate research agents, knowledge-engineering agents, notation-design agents, software-development agents, integration agents, and evaluation agents.

Autonomous development must be bounded. External knowledge is not automatically trusted; generated code must not be executed without review and isolation; production registration must require passing tests and appropriate authorization. Some domains require physical experiments, licensed tools, expert review, or human operation.

## 6. Application and development cycles

UNH-AGI has two complementary operating cycles.

### Domain application cycle
**User intent → task understanding → domain/capability discovery → resource selection → notation composition → validation → interpretation/execution → evaluation → result delivery**

### Domain development cycle
**Capability gap → research → knowledge engineering → notation design → composer development → interpreter/implementation development → integration → testing → approval → registration → monitoring and improvement**

The development cycle expands the capabilities available to the application cycle.

## 7. Proposed research and development branches

These are organizational branches, not ten sequential runtime layers.

1. **General Intelligence Core** — multimodal task understanding, reasoning, planning, decomposition, orchestration, adaptation, and evaluation.
2. **Knowledge and Universal Notation Infrastructure** — knowledge representation, registries, notation specifications, discovery, mappings, versioning, provenance, and trust.
3. **Interpretation and Implementation Infrastructure** — interpreters, execution engines, adapters, APIs, distributed execution, artifacts, and result delivery.
4. **Domain Knowledge Engineering** — acquisition, structuring, ontology, provenance, verification, and domain knowledge maintenance.
5. **Notation System Research** — formal grammars, semantics, constraints, machine-readable representations, validation, and cross-notation mappings.
6. **Notation Composer Development** — task-to-notation generation, ambiguity handling, confidence, constraint satisfaction, and composer evaluation.
7. **Specialist Domain Projects** — independently developed domain packages such as Calligraphy, Music, Mathematics, Robotics, Painting, and Engineering.
8. **Autonomous Domain Development (AD-CDE)** — gap detection, research automation, component development, integration, testing, and domain evolution.
9. **Distributed Integration and Coordination** — hub-to-hub communication, resource invocation, workflow coordination, dependency management, failure recovery, and cross-domain composition.
10. **Evaluation, Safety and Governance** — generality benchmarks, correctness, reliability, security, privacy, provenance, human oversight, and controlled deployment.

## 8. AGI research position and evaluation

A system that merely routes requests to a large catalogue of specialist applications is not thereby AGI. The number of registered domains is not sufficient evidence.

A credible AGI research claim requires evidence that the general intelligence layer can:
- Understand a broad range of tasks, including unfamiliar ones.
- Reason about goals, constraints, and relationships.
- Discover and combine capabilities not pre-wired as a specific workflow.
- Transfer problem-solving strategies across domains.
- Adapt when a resource is missing, fails, or returns unexpected results.
- Evaluate outcomes against user intent and correct failures.
- Use human-developed specialist resources without being limited to memorized task-to-tool mappings.

A useful evaluation is a novel cross-domain task that requires discovering several specialist capabilities, composing a workflow, handling ambiguity or failure, and validating the final result. Tests should include baselines, held-out tasks, reproducible scoring, ablations, and independent review.

Two research hypotheses:
- **Distributed AGI hypothesis:** broad generality may arise from a domain-independent reasoning/orchestration system coordinating a distributed ecosystem of specialist capabilities.
- **Developmental AGI hypothesis:** such a system may progressively expand its capabilities by identifying gaps and coordinating the development and validation of new specialist domains.

Both remain hypotheses until supported by rigorous experimental evidence.

## 9. Recommended development priorities

### Phase 1 — Establish the contracts
- Define resource manifest and stable resource identity.
- Define common invocation and error envelopes.
- Define notation-system and composer contracts.
- Define interpreter/implementation contracts.
- Define validation, provenance, trust, and version rules.

### Phase 2 — Complete one reference specialist integration
Use Calligraphy as the first reference domain:
- Register its knowledge, notation, composer, and renderer resources.
- Demonstrate discovery by capability.
- Invoke the composer by resource ID and operation.
- Validate a score and render it.
- Return actual artifacts and structured execution evidence.

### Phase 3 — Demonstrate cross-domain orchestration
- Integrate at least two specialist domains.
- Execute a task requiring coordinated outputs.
- Evaluate integration quality and recovery from partial failure.

### Phase 4 — Establish controlled domain development
- Implement capability-gap detection.
- Create a development specification workflow.
- Coordinate code/notation generation and tests in isolation.
- Require human review and approval for registration and production deployment.

### Phase 5 — Evaluate generality
- Develop held-out novel-task benchmarks.
- Measure transfer, adaptation, resource selection, composition, reliability, and cost.
- Compare against fixed-workflow and tool-routing baselines.
- Publish limitations and negative results as well as successes.

## 10. Current prototype boundary

The repository README for v0.5.0 describes a local research prototype with three cooperating hubs, quality-aware notation mapping routes, and demonstrations. It also explicitly notes limitations: task discovery is lexical, route metrics are metadata-based and not empirically calibrated, CWSR-Lite is not a complete calligraphy implementation, music events are symbolic without an audio renderer, some registered domains lack executable pipelines, and the agent is deterministic rather than an autonomous AGI system.

This roadmap is therefore an intended research direction, not a description of already completed functionality. New capabilities should be marked as proposed, in development, tested, or validated, with evidence attached.

## 11. Foundational thesis

> UNH-AGI investigates whether generality can be achieved through a domain-independent intelligence system that discovers, reasons over, composes, coordinates, and evaluates distributed knowledge, notation systems, composers, interpreters, and specialist implementation capabilities—and that can progressively extend this ecosystem through controlled domain development.

The key architectural principle is that specialist domains may be human-developed, agent-developed, or collaboratively developed; generality is assessed by the intelligence system's ability to operate across them and solve novel tasks, not by who originally built each specialist component.
