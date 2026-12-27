<!--
Copyright (c) 2026 Lican Huang
<!--
SPDX-License-Identifier: MIT
See the LICENSE file in the project root for the full license text.
-->

# UNH-AGI Technical Architecture Specification — Version 1.0
**Status:** Proposed technical baseline  
**Repository:** `yvsoucom/unh-agi`  
**Target baseline:** Existing v0.6.1 research prototype  
**Specification date:** 2026-12-26

## 0. Document conventions and implementation status

This document defines a proposed technical architecture and interface baseline. It is not a claim that every component or protocol described here is already implemented.

Requirements are classified as:
- **Existing:** described by the v0.5.0 repository README or current prototype behavior.
- **Extension:** builds on an existing capability but requires implementation or formalization.
- **Proposed:** new architecture or protocol capability.

Normative terms:
- **MUST / MUST NOT** indicate requirements for conformance to this specification.
- **SHOULD / SHOULD NOT** indicate strong recommendations where justified exceptions may exist.
- **MAY** indicates an optional capability.

Examples use illustrative identifiers and schemas. They are not live endpoints or registered production resources.

## 1. Scope and design objectives

UNH-AGI investigates a distributed general-intelligence architecture based on the Universal Notation Hypothesis (UNH). The architecture separates domain-independent general intelligence—including user/task understanding and notation-system development—from shared notation/resource infrastructure and specialist interpretation/implementation capabilities.

Version 1.0 establishes:
1. Three-layer component boundaries and responsibilities.
2. Resource identity, registration, discovery, compatibility, and invocation.
3. Notation-system and notation-instance lifecycle.
4. Composer, interpreter, and implementation contracts.
5. Cross-domain workflow orchestration.
6. Validation, provenance, security, and execution controls.
7. Human-guided and autonomous domain development lifecycle.
8. A staged implementation plan aligned with the existing prototype.

Primary design objectives:
- Domain-independent general intelligence in Layer 1, including user-input understanding, task formalization, domain identification, notation discovery/matching, notation authoring, and notation-system development/evolution.
- Extensibility through independently developed specialist domains.
- Explicit machine-readable contracts.
- Stable resource identity independent of endpoint location.
- Inspectable notation instances between task understanding and execution, with a governed lifecycle for proposing, validating, publishing, and evolving notation systems.
- Separation of syntax validity, semantic validity, compatibility, execution success, and outcome quality.
- Safe, observable, recoverable distributed execution.
- Evidence-based claims about capability and generality.

Non-objectives for this specification:
- Proving that UNH-AGI is already AGI.
- Requiring every specialist domain to use one universal notation language.
- Requiring all resources to be hosted in one process or repository.
- Automatically trusting arbitrary internet resources or generated code.
- Prescribing a particular programming language, database, message broker, or cloud vendor.

## 2. High-level architecture

The architecture has three principal functional layers implemented as responsibilities within the UNH-AGI system. UNH-AGI is intended to perform work across all three layers using its own internal components and resources; it can also connect to and invoke independently developed projects through hub interfaces. A hub is an integration/discovery mechanism for external projects and resources, not a separate layer and not a mandatory external dependency for every operation. A multimodal user interface is an entry point. Domain Development and Evolution (AD-CDE), safety, evaluation, observability, and governance are cross-cutting capabilities rather than additional principal layers.

### 2.1 Layer 1 — General Intelligence

**Purpose:** Understand user input and intent, understand and formalize tasks, identify relevant domains, discover and select suitable domain-specific notation systems, author task representations, develop or evolve notation systems when needed, plan work, coordinate execution, and evaluate outcomes.

Layer 1 is the system's domain-independent intelligence. It is not merely a task planner or workflow orchestrator. It is responsible for deciding what a user is asking, what problem must be solved, which representational capabilities are appropriate, and whether existing notation systems are sufficient.

Core responsibilities and components:

- **Input Understanding:** accepts and interprets natural-language, structured, multimodal, and file-based user input. Extracts intent, goals, context, constraints, preferences, and expected outcomes; identifies ambiguity and requests clarification when needed.
- **Task Understanding and Formalization:** identifies the actual problem, task type, scope, requirements, constraints, assumptions, and success criteria; creates and maintains a structured task model.
- **Domain Identification:** identifies one or more specialist domains, including interdisciplinary relationships and cross-domain dependencies.
- **Notation Discovery and Matching:** queries Layer 2 for available domain-specific notation systems; assesses expressive adequacy, semantics, versions, constraints, compatibility, and available composers/interpreters/implementations; selects one or more suitable systems.
- **Task-specific Notation Authoring:** creates notation instances, compositions, mappings, or other formal task representations using selected existing notation systems.
- **Notation System Development and Evolution:** detects representational gaps; researches, proposes, authors, extends, or evolves notation-system definitions when existing systems cannot adequately express the task. New or changed systems remain proposals until independently validated and accepted through Layer 2 governance.
- **Planning and Decomposition:** decomposes tasks into subtasks, identifies dependencies and parallel opportunities, compares alternative strategies, and creates a validated task/workflow graph.
- **Execution Coordination:** coordinates Layer 3 capabilities through Layer 2 discovery and the controlled Invocation Gateway boundary; monitors progress and supports bounded recovery or replanning.
- **Evaluation and Metacognition:** evaluates results against the user's goals and evidence, reflects on task understanding and notation suitability, and uses learning/reasoning capabilities to propose improvements under governance.

The distinction between notation authoring and notation-system development is normative: **authoring** creates a task-specific instance using an existing system; **system development** creates or changes the representational system itself. Layer 1 MUST NOT treat discovery as proof of trust, compatibility as authorization, or execution success as proof of goal achievement. It MUST use Layer 2 validation and the Layer 3 authorization boundary before operational execution.

### 2.2 Layer 2 — Universal Notation and Resource Infrastructure

**Purpose:** Provide the shared, universal infrastructure through which notation systems, notation instances, knowledge, capabilities, and implementation resources can be described, registered, versioned, discovered, related, validated, and resolved.

Core components:
- Resource Registry: stable identities and resource manifests.
- Capability Catalog: searchable supported tasks and operations.
- Knowledge Catalog: knowledge bases, ontologies, facts, rules, references, and provenance.
- Notation Catalog: notation-system specifications, grammars, semantics, constraints, versions, lifecycle status, and mappings.
- Notation Instance Catalog or Storage References: optional indexing and references for authored task representations, subject to privacy and retention policy.
- Composer Catalog: composer capabilities and compatible notation systems.
- Interpreter/Implementation Catalog: execution capabilities and supported notation versions.
- Compatibility Resolver: checks producer/consumer and version compatibility.
- Validation and Provenance Services: record origin, review, verification status, evidence, and lifecycle decisions.
- Route Resolver: maps stable resource IDs to current invocation routes.
- Hub Federation Adapter: discovers resources from authorized remote hubs.

Layer 2 is the common infrastructure and source of discoverable resource metadata; it is not the intelligence that decides what the user means or independently authors new notation systems. It does not itself authorize or execute resources. It may store metadata and references while resource content and implementations remain hosted elsewhere. Layer 1 may propose new or revised notation systems; publication, versioning, validation, and lifecycle management occur through controlled Layer 2 processes.

### 2.3 Layer 3 — Interpretation and Implementation

**Purpose:** Interpret and validate task representations expressed in notation systems, then implement them through compatible specialist capabilities to produce computational or real-world outcomes.

Core components:
- Execution Dispatcher.
- Notation Compatibility Checker and runtime semantic validation.
- Interpreter Registry/Adapter.
- Composer/Transformation Adapters where composition is an implementation capability.
- Runtime Adapter (software, model, API, simulator, device, or human-supervised operation).
- Sandbox and Permission Enforcement.
- Job Manager for asynchronous execution.
- Artifact Manager.
- Execution Trace and Telemetry.
- Outcome Evaluator and result/artifact delivery.

Layer 3 provides the operational means to interpret, transform, implement, and execute representations. It MUST distinguish successful dispatch from successful execution and from an outcome that satisfies the user's intent. All controlled invocation remains subject to the Invocation Gateway and its authorization, policy, and trusted-transport requirements.

### 2.5 Internal capabilities and external project integration

The three layers describe what UNH-AGI does, not which external services it must call. A conforming UNH-AGI deployment SHOULD be able to perform supported Layer 1, Layer 2, and Layer 3 functions with components and resources available within its own project/deployment. It MAY also extend its capabilities by connecting to independent specialist projects, services, or other UNH-AGI deployments.

Hub interfaces provide the integration mechanism:

- **Discovery/registry hubs** expose project and resource manifests, domains, capabilities, notation support, versions, validation evidence, and invocation contracts.
- **Notation hubs** expose notation-system definitions, mappings, schemas, and version/compatibility information.
- **Capability or implementation hubs** expose specialist composers, interpreters, tools, models, services, and runtime capabilities.
- **Invocation interfaces** allow an authorized caller to request a declared operation from a remote or separately deployed project.

An external project is treated as a resource provider, not as a replacement for one of UNH-AGI's three layers. Layer 1 decides whether an external capability is relevant; Layer 2 discovers and resolves its declared metadata and compatibility; Layer 3, through the Invocation Gateway, performs controlled interpretation/invocation. External resources remain subject to provenance, validation, trust, authorization, and execution policy. If a suitable internal capability is available, the system MAY use it without contacting an external project. The architecture does not require every task to use remote hubs.

### 2.4 Cross-cutting capabilities

- **AD-CDE:** domain capability-gap detection and controlled domain creation/evolution.
- **Security and Governance:** identity, access policy, privacy, approvals, audit, and trust.
- **Evaluation:** test suites, benchmarks, evidence, and regression testing.
- **Observability:** correlation IDs, traces, metrics, structured logs, and artifact provenance.
- **Human Oversight:** clarification, expert review, approval, and escalation.

## 3. Canonical concepts and identifiers

The following entities SHOULD have stable IDs:

| Entity | Example ID | Meaning |
|---|---|---|
| Domain | `domain.calligraphy` | Specialist subject area |
| Project | `project.calligraphy` | A packaged specialist project |
| Resource | `calligraphy.composer.v1` | Invokable service or capability |
| Notation system | `notation.calligraphy.cwsr` | Formal notation definition |
| Notation version | `notation.calligraphy.cwsr@1.0.0` | Immutable specification version |
| Notation instance | `score:01J...` | A concrete score/document |
| Task | `task:01J...` | User-level task |
| Workflow | `workflow:01J...` | Orchestrated execution |
| Execution | `execution:01J...` | One invocation/run |
| Artifact | `artifact:01J...` | Produced file or output |

IDs MUST be unique within their declared namespace. Display names MAY change; stable IDs MUST NOT be reused for a different semantic resource. Resource and notation versions SHOULD use semantic versioning where compatible with the resource's evolution model.

## 4. Resource registration manifest

Every invokable resource MUST have a registration manifest. The registry MAY store the manifest directly or a signed reference to it.

### 4.1 Minimum manifest

Illustrative JSON:

```json
{
  "resource_id": "calligraphy.composer.cwsr",
  "project_id": "project.calligraphy",
  "resource_type": "notation_composer",
  "name": "Calligraphy CWSR Composer",
  "description": "Composes a calligraphy score from a structured writing task.",
  "domain_ids": ["domain.calligraphy"],
  "version": "1.0.0",
  "lifecycle_status": "testing",
  "operations": [
    {
      "operation_id": "compose",
      "input_schema": "schema.calligraphy.compose-input@1.0.0",
      "output_schema": "schema.calligraphy.score-output@1.0.0"
    }
  ],
  "notation_support": [
    {
      "notation_system_id": "notation.calligraphy.cwsr",
      "versions": ["1.0.0"],
      "role": "producer"
    }
  ],
  "invocation": {
    "protocol": "https-json",
    "endpoint_ref": "secret-or-service-discovery-reference"
  },
  "dependencies": [],
  "provenance": {
    "publisher": "calligraphy-project-maintainer",
    "source_uri": null
  },
  "validation": {
    "status": "not_yet_validated",
    "evidence_refs": []
  },
  "access_policy": {
    "visibility": "registered",
    "authentication_profile": "required"
  }
}
```

The endpoint reference MUST NOT contain embedded credentials. Secrets MUST be held by an approved secret manager or runtime identity system.

### 4.2 Resource types

At minimum, support:
- `knowledge_service`
- `notation_system`
- `notation_composer`
- `notation_validator`
- `notation_mapper`
- `interpreter`
- `implementation_engine`
- `artifact_service`
- `evaluation_service`

A project may expose multiple resources. A single resource may support multiple operations. The registry MUST represent those relationships explicitly.

### 4.3 Lifecycle status

Recommended statuses:
- `draft`
- `testing`
- `validated`
- `published`
- `deprecated`
- `suspended`
- `retired`

Discovery policy MUST consider lifecycle status. Production execution SHOULD normally require `published` or an explicitly approved testing context. A resource with failed or revoked validation MUST NOT be silently treated as trusted.

## 5. Discovery and selection protocol

### 5.1 Capability query

Layer 1 queries Layer 2 using a structured capability request. Example:

```json
{
  "query_id": "query:01JEXAMPLE",
  "domain_ids": ["domain.calligraphy"],
  "task_type": "create_calligraphy_artwork",
  "required_capabilities": [
    "verify_poem",
    "compose_score",
    "render_score"
  ],
  "input_contract": "schema.calligraphy.task@1.0.0",
  "desired_outputs": ["image/png", "application/pdf"],
  "constraints": {
    "max_latency_ms": 60000,
    "allowed_statuses": ["published"],
    "data_residency": ["local_or_approved_region"]
  }
}
```

### 5.2 Candidate response

The registry returns resource IDs and relevant manifest fields, compatibility results, validation status, and route-resolution metadata. It SHOULD provide reasons for inclusion/exclusion.

### 5.3 Selection

Layer 1 SHOULD rank candidates using:
- Semantic/task fit.
- Required capability coverage.
- Input/output schema compatibility.
- Notation compatibility.
- Validation and trust evidence.
- Version and dependency compatibility.
- Availability and health.
- Latency, cost, and privacy constraints.

Ranking weights and evidence MUST be inspectable. A candidate's ranking is not a guarantee of task success.

### 5.4 Resolve

A stable `resource_id` is resolved to an invocation route by Layer 2 or a trusted gateway. The route may be a local adapter, REST endpoint, message topic, RPC endpoint, or other approved transport. Endpoint changes MUST NOT require changing the stable resource ID.

## 6. Common invocation contract

All invokable resources SHOULD implement a common request/response envelope, with operation-specific payload schemas.

### 6.1 Request envelope

```json
{
  "protocol_version": "1.0",
  "request_id": "request:01JEXAMPLE",
  "task_id": "task:01JEXAMPLE",
  "workflow_id": "workflow:01JEXAMPLE",
  "resource_id": "calligraphy.composer.cwsr",
  "operation": "compose",
  "resource_version_constraint": "^1.0.0",
  "input_schema": "schema.calligraphy.compose-input@1.0.0",
  "input": {},
  "expected_output_schema": "schema.calligraphy.score-output@1.0.0",
  "constraints": {
    "timeout_ms": 30000,
    "idempotency_key": "idem:01JEXAMPLE"
  },
  "trace": {
    "correlation_id": "trace:01JEXAMPLE",
    "parent_span_id": null
  }
}
```

Authentication credentials are supplied through the secure transport/runtime context, not as ordinary user-controlled JSON fields.

### 6.2 Response envelope

```json
{
  "protocol_version": "1.0",
  "request_id": "request:01JEXAMPLE",
  "resource_id": "calligraphy.composer.cwsr",
  "resource_version": "1.0.0",
  "status": "succeeded",
  "output_schema": "schema.calligraphy.score-output@1.0.0",
  "output": {},
  "artifacts": [],
  "warnings": [],
  "error": null,
  "execution": {
    "execution_id": "execution:01JEXAMPLE",
    "started_at": "2026-12-26T00:00:00Z",
    "completed_at": "2026-12-26T00:00:01Z"
  }
}
```

Timestamps in examples are illustrative. Implementations MUST use actual timestamps and a declared timezone convention (UTC recommended).

### 6.3 Status and errors

Recommended statuses:
- `accepted`
- `running`
- `succeeded`
- `failed`
- `cancelled`
- `timed_out`
- `rejected`

Errors SHOULD include a stable machine-readable code, concise message, retryability, and safe diagnostic reference. Do not return secrets, stack traces, or sensitive data to unauthorized callers.

### 6.4 Synchronous and asynchronous calls

Short operations MAY return a final result synchronously. Long-running operations SHOULD return an execution/job ID and a status endpoint or event subscription. The caller MUST support timeout, cancellation where supported, and safe retry semantics. Non-idempotent operations MUST NOT be retried automatically unless the resource contract defines safe behavior.

## 7. Notation system contract

A notation system is a versioned formal specification, not merely a file extension or label.

A notation specification SHOULD define:
- Stable notation-system ID and version.
- Domain and intended scope.
- Abstract syntax and concrete serialization.
- Grammar/schema.
- Semantic interpretation.
- Constraints and invariants.
- Units, coordinate systems, and conventions where relevant.
- Required and optional fields.
- Validation rules and error model.
- Compatibility policy.
- Examples and conformance test vectors.
- Provenance, authorship, and license.

Notation MUST distinguish syntax validity from semantic validity. A syntactically valid score may still be semantically incorrect or unsuitable for a particular interpreter.

A notation instance SHOULD record:
- Instance ID.
- Notation-system ID and exact version.
- Source task/workflow IDs.
- Composer resource ID and version.
- Content or payload.
- Validation results.
- Provenance and creation metadata.
- Dependencies or referenced assets.

Notation instances SHOULD be immutable once accepted for execution; edits create a new version or instance with lineage to the prior one.

## 8. Composer contract

A composer transforms a structured task specification into an instance of a declared notation system.

Composer requirements:
1. Declare supported task types, domains, and notation versions.
2. Declare required and optional input fields.
3. Report ambiguity, missing information, and assumptions.
4. Return a notation instance plus validation status and provenance.
5. Avoid claiming certainty when the input is underspecified.
6. Return structured errors when it cannot safely compose.
7. Record composer version and relevant configuration.

A composer MAY request clarification through a structured `needs_input` result. Layer 1 decides whether to ask the user or apply an allowed default.

## 9. Interpreter and implementation contract

An interpreter consumes a validated notation instance and converts it into an implementation-specific operation or output.

An implementation resource MUST declare:
- Supported notation-system IDs and versions.
- Supported operations and output types.
- Runtime dependencies and resource requirements.
- Permissions and side-effect classification.
- Safety constraints and sandbox requirements.
- Expected output schema and artifact types.
- Evaluation hooks or observable evidence, where available.

The interpreter MUST reject unsupported notation versions and invalid inputs rather than silently guessing. Execution authorization MUST be checked independently from notation validity.

Physical-world operations, external communications, purchases, deletion, publication, or other consequential side effects require explicit policy checks and, where required, user approval.

## 10. End-to-end workflow state machine

Recommended task lifecycle:

1. `received`
2. `understood`
3. `needs_clarification` (optional)
4. `planned`
5. `discovering`
6. `resources_selected`
7. `composing`
8. `notation_validating`
9. `ready_for_execution`
10. `executing`
11. `result_validating`
12. `completed`

Failure/terminal states include `failed`, `cancelled`, and `requires_human_review`.

Transitions MUST be recorded with timestamps and correlation identifiers. The workflow manager MUST preserve the original user request and the normalized task representation so final evaluation can compare results against the initial intent.

### 10.1 Core pipeline

**User Task → Task Understanding → Capability Discovery → Resource Selection → Composer → Notation Instance → Validation → Interpreter → Implementation → Outcome Evaluation → User Delivery**

At every transition, the system SHOULD retain structured evidence and provenance.

## 11. Reference integration: Calligraphy Project

The Calligraphy Project is the first proposed reference specialist integration. It may be human-developed, agent-developed, or collaboratively developed.

### 11.1 Registered resources

A minimal deployment may register:
- `calligraphy.knowledge`: poem/text verification and domain knowledge.
- `notation.calligraphy.cwsr`: the project's formal notation specification.
- `calligraphy.composer.cwsr`: task-to-score composer.
- `calligraphy.validator.cwsr`: notation validation.
- `calligraphy.renderer.cwsr`: score interpreter and image/PDF renderer.
- Optional `calligraphy.artifacts`: secure artifact storage/delivery.

These IDs are proposed examples; adopt the actual project IDs during integration.

### 11.2 Example task

User: "I want to write a calligraphy of Li Bai's poem about quiet moonlight."

Layer 1 should identify the likely poem as Li Bai's 《静夜思》, but MUST verify the text or ask the user to confirm if ambiguity remains. It should extract language, exact text, requested style, layout, output formats, and any constraints.

### 11.3 Structured composer input

```json
{
  "content": {
    "title": "静夜思",
    "author": "李白",
    "language": "zh-Hans",
    "text": "床前明月光，疑是地上霜。举头望明月，低头思故乡。"
  },
  "preferences": {
    "script_style": "unspecified",
    "layout": "traditional_vertical",
    "paper": "unspecified",
    "seal": "optional"
  },
  "requested_outputs": ["image/png", "application/pdf"]
}
```

The system MUST NOT silently present an assumed script style as a user choice. It may use a registered default if the user permits defaults, and should disclose that choice.

### 11.4 Score and rendering

The composer returns a CWSR score instance with a precise notation version. Depending on the notation's scope, it may encode character/glyph selection, stroke order and geometry, brush parameters, ink properties, spatial placement, and composition.

The validator checks the score. Layer 3 then selects a renderer that declares compatibility with that exact notation version. The renderer returns actual artifact references and structured status. Layer 1 checks artifact accessibility and task fit before presenting them.

This specification does not define the full CWSR language; that requires a separate notation-system specification and conformance suite.

## 12. Cross-domain workflows

Layer 1 MAY orchestrate several specialist projects in one workflow. It MUST represent dependencies and intermediate artifacts explicitly.

Example: calligraphy artwork plus accompanying music:
1. Decompose the user request into calligraphy and music subtasks.
2. Discover and select each domain's composer and implementation.
3. Compose and validate each notation instance.
4. Execute each domain pipeline.
5. Integrate outputs using a declared composition/presentation resource if required.
6. Evaluate each subtask and the combined result.

A cross-domain workflow MUST NOT assume that two notation systems are semantically interchangeable. Explicit mappings or adapters are required, and semantic loss/uncertainty should be recorded.

## 13. AD-CDE: Domain Development and Evolution

Autonomous Domain Creation, Development and Evolution is a cross-layer process.

Lifecycle:
1. Identify a missing capability or improvement.
2. Define scope, acceptance criteria, risks, and required expertise.
3. Research existing hubs and approved external sources.
4. Build a knowledge model with provenance.
5. Specify/select notation and formal semantics.
6. Develop/adapt composer.
7. Develop/adapt interpreter and implementation.
8. Integrate through versioned contracts.
9. Run automated tests, conformance tests, and domain-specific evaluation.
10. Obtain expert review and required human approval.
11. Register a versioned project/resource set.
12. Monitor, evaluate, update, deprecate, or retire resources.

Generated code MUST be tested in isolation. External resources MUST be reviewed before being trusted. Production registration and consequential deployment MUST follow authorization policy. AD-CDE is an intended capability; it must not be described as autonomous merely because the system can generate a project plan or code draft.

## 14. Security, privacy, and governance

Minimum controls:
- Authenticate service identities and authorize each operation.
- Apply least-privilege access to resources and data.
- Keep credentials outside manifests and ordinary payloads.
- Encrypt sensitive data in transit and at rest where applicable.
- Minimize user data sent to remote hubs.
- Record provenance and auditable execution traces.
- Sandbox untrusted code and external implementations.
- Validate inputs and outputs against declared schemas.
- Enforce resource quotas, timeouts, and cancellation.
- Require approval for consequential side effects.
- Support revocation and suspension of compromised resources.
- Define retention and deletion policies for tasks and artifacts.

A resource's discovery result is not an authorization token. Trust status and invocation permission are separate checks.

## 15. Evaluation and conformance

Evaluation MUST cover separate dimensions:

1. **Task understanding:** did the normalized task preserve user intent and constraints?
2. **Discovery:** were appropriate capabilities found and unsuitable resources excluded?
3. **Selection:** was the selected resource compatible and justified?
4. **Notation syntax:** does the instance conform to the grammar/schema?
5. **Notation semantics:** does it represent the intended operation?
6. **Compatibility:** can the selected interpreter consume the exact notation version?
7. **Execution:** did the implementation run correctly and safely?
8. **Outcome quality:** does the result satisfy the original task?
9. **Reliability:** how does the system behave under failures, timeouts, and ambiguous input?
10. **Generality:** can it solve held-out and unfamiliar tasks, including cross-domain tasks?

A passing API test does not establish domain correctness. A valid notation does not establish execution success. A successful execution does not establish that the user goal was achieved.

Conformance suites SHOULD include positive, negative, boundary, adversarial, and version-compatibility cases. Generality claims require reproducible held-out evaluations and comparison with fixed-workflow/tool-routing baselines.

## 16. Mapping and transformation requirements

The existing v0.5.0 prototype includes quality-aware mapping routes using declared confidence, semantic-loss estimates, and execution cost. Version 1.0 should preserve the separation between declared metadata and empirically calibrated measurements.

A mapping manifest SHOULD declare:
- Mapper ID and version.
- Source and target notation IDs/versions.
- Preconditions and supported semantic subset.
- Input/output schemas.
- Declared confidence and semantic-loss estimates.
- Execution cost estimate.
- Validation evidence and test coverage.
- Known limitations.

Mapping route selection MUST expose the selected path and its declared metrics. Estimated values MUST NOT be presented as empirically measured unless calibration evidence exists.

## 17. Observability and provenance

Every task, workflow, resource invocation, notation instance, execution, and artifact SHOULD be linked by IDs and trace context.

Record:
- Original task reference and normalized task.
- Selected resource IDs and versions.
- Discovery and selection rationale.
- Input/output schema versions.
- Notation instance ID and validation results.
- Execution ID, status, timing, and safe logs.
- Artifact references and checksums where practical.
- Evaluation outcome and human approvals.

Logs MUST be access-controlled and avoid unnecessary sensitive content.

## 18. Implementation roadmap

### Milestone 1 — Contract baseline
Deliver:
- Resource manifest schema.
- Capability query/response schema.
- Invocation request/response envelope.
- Error/status model.
- Notation-system manifest.
- Composer and interpreter contracts.

Acceptance:
- JSON schema or equivalent validation tests pass.
- Stable IDs and version rules documented.
- Invalid requests return structured errors.

### Milestone 2 — Layer 2 registry and resolver
Deliver:
- Resource registration and retrieval.
- Capability discovery.
- Version and lifecycle filtering.
- Compatibility checks.
- Stable resource ID to route resolution.
- Provenance and validation metadata.

Acceptance:
- A test client can discover a resource by capability and resolve its invocation route without hardcoding its endpoint.

### Milestone 3 — Invocation gateway
Deliver:
- Common request/response envelope.
- Adapter interface.
- Authentication/authorization hooks.
- Timeout, cancellation, retry, and idempotency behavior.
- Trace/correlation IDs.

Acceptance:
- At least one local resource and one mock remote resource can be invoked through the same client contract.

### Milestone 4 — Calligraphy reference integration
Deliver:
- Calligraphy project manifest.
- Knowledge, composer, notation, validator, and renderer contracts.
- End-to-end task and artifact handling.
- Conformance test corpus.

Acceptance:
- A user request can be discovered, composed, validated, rendered, and returned with actual artifacts and traceable provenance.

### Milestone 5 — Cross-domain workflow
Deliver:
- Multi-resource dependency graph.
- Intermediate artifact contracts.
- Failure recovery and partial-result policy.
- Cross-domain evaluation.

Acceptance:
- A task requiring at least two specialist domains completes with validated intermediate and combined outputs.

### Milestone 6 — Controlled AD-CDE
Deliver:
- Capability-gap records.
- Domain development specification template.
- Isolated build/test workflow.
- Expert review and registration approval process.

Acceptance:
- A new test domain can be scaffolded, tested, reviewed, and registered without modifying Layer 1's core logic for that domain.

### Milestone 7 — Generality evaluation
Deliver:
- Held-out task benchmark.
- Cross-domain and unfamiliar-task scenarios.
- Baselines, ablations, reproducible scoring, and reports.

Acceptance:
- Claims about generality are tied to published evidence and documented limitations.

## 19. Relationship to the v0.5.0 prototype

The repository README describes the current prototype as having three cooperating hubs, notation registration, repositories, validation, mappings, capability discovery, versioning, provenance, quality-aware mapping routes, and demonstrations.

It also documents important limitations:
- Task-to-notation discovery is lexical rather than deep semantic understanding.
- Mapping confidence, semantic loss, and cost are integrator-declared metadata and are not empirically calibrated.
- CWSR-Lite is not the complete CWSR specification or a full calligraphy implementation.
- Music events are symbolic and no audio renderer is included.
- Some registered domains do not yet have executable pipelines.
- Notation engineering is constrained and approval-gated.
- The agent is deterministic, not an autonomous AGI system.

Implementation work SHOULD extend existing modules and tests where appropriate rather than creating duplicate architecture. Before coding, map the concepts in this specification to the repository's actual package/module structure and identify what is already implemented. Update the README and tests when capabilities materially change.

## 20. Open decisions for implementation planning

The following require explicit decisions before or during implementation:
- Canonical serialization format and schema-validation library.
- Registry persistence backend and federation model.
- Authentication and service identity mechanism.
- Invocation transport/adapters supported in the first release.
- Artifact storage, access control, and retention.
- Formal CWSR specification scope and ownership.
- Whether resource manifests are stored in-repository, remotely, or both.
- Compatibility policy for semantic version changes.
- Human approval thresholds by execution risk.
- Benchmark datasets and independent domain experts.

These decisions SHOULD be recorded as architecture decision records (ADRs), not hidden in implementation code.

## 21. Architecture acceptance criteria

A system conforming to the intended Version 1.0 architecture should demonstrate:
- Three distinct functional layers with documented responsibilities.
- A domain-independent resource discovery and invocation path.
- Stable resource IDs separated from endpoints.
- Versioned resource and notation contracts.
- A composer producing a traceable notation instance.
- Validation before interpretation/execution.
- An interpreter/implementation declaring notation compatibility.
- Structured execution status and artifact return.
- Provenance and traceability across the workflow.
- Authorization, isolation, and approval controls appropriate to risk.
- At least one end-to-end specialist integration (Calligraphy is the proposed reference).
- A clear distinction between implemented, tested, validated, and proposed capabilities.

## 22. Foundational statement

UNH-AGI is designed as a domain-independent intelligence and orchestration architecture over a distributed ecosystem of knowledge, notation systems, composers, interpreters, and implementation capabilities. Specialist domains may be developed by humans, autonomous agents, or collaborative processes. The research question is whether the general layer can discover, reason over, compose, coordinate, evaluate, and progressively extend these resources to solve unfamiliar tasks across domains with reliable, measurable outcomes.
