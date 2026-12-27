<!--
Copyright (c) 2026 Lican Huang
<!--
SPDX-License-Identifier: MIT
See the LICENSE file in the project root for the full license text.
-->

# UNH-AGI Project Discussion Record

**Record type:** Consolidated decision log (not a verbatim chat transcript)  
**Project repository:** `yvsoucom/unh-agi`  
**Branch:** `master`

## Decisions retained from the discussions

1. UNH-AGI is a research hypothesis based on the Universal Notation Hypothesis, not a claim that the current prototype is already AGI.
2. The architecture has three principal functional layers:
   - Layer 1: domain-independent General Intelligence Hub.
   - Layer 2: distributed Knowledge and Universal Notation Hub.
   - Layer 3: Interpretation and Implementation Hub.
3. Multimodal input is an interface to the architecture, not a fourth principal layer. AD-CDE, safety, evaluation, governance, and observability are cross-cutting capabilities.
4. The core task lifecycle is: understand intent, discover capabilities, select resources, compose a notation instance, validate it, interpret/execute it, evaluate the outcome, and deliver the result.
5. Specialist domains may be human-developed, agent-developed, or collaboratively developed. Routing among prebuilt specialists alone does not establish AGI; generality must be demonstrated through unfamiliar tasks, transfer, adaptation, resource composition, and outcome evaluation.
6. The Calligraphy Project is the first proposed reference specialist domain. The system should verify the requested poem and text rather than silently assume ambiguous content.
7. AD-CDE is a controlled process: identify capability gaps, research approved sources, develop knowledge/notation/composer/interpreter resources, test in isolation, obtain expert review and required approval, then register versioned resources.
8. Resource discovery is distinct from trust and authorization. Credentials must not be embedded in manifests. Notation validity, execution success, and user-goal success are separate evaluation stages.
9. The ten research and development branches are organizational workstreams, not ten runtime layers.
10. Development proceeds from contracts and Layer 2 registry/discovery to invocation gateway, Calligraphy integration, cross-domain workflows, controlled AD-CDE, and generality evaluation.

## Durable project documents

- [Master Research and Development Roadmap](../docs/UNH-AGI-Master-Research-and-Development-Roadmap.md)
- [Technical Architecture Specification v1.0](../docs/UNH-AGI-Technical-Architecture-Specification-v1.0.md)
- [Contract schemas v1](../schemas/v1/README.md)
- [Layer 2 registry implementation note](../docs/UNH-AGI-Layer-2-Registry-Implementation.md)

## Current implementation decision

The current repository already contained a basic in-memory notation registry and lexical capability discovery. The next increment therefore extends the existing Layer 2 architecture with a separate versioned resource-manifest registry, SQLite persistence, exact capability filtering, and stable-ID route resolution. This avoids replacing notation-specific registration while adding the broader resource catalog required by the architecture.

The first implementation is deliberately local and deterministic. It does not yet provide remote federation, semantic capability search, endpoint health checking, authentication, or execution. Those require subsequent adapters and the Layer 3 invocation gateway.

## User request and project persistence

The project owner asked that the discussions and project be saved in GitHub. The repository is the durable project record. This file preserves the substantive decisions and design direction; it does not claim to reproduce every chat message verbatim.


## Milestone 3 — Invocation Gateway decisions

The next implementation increment adds a separate Layer 3 invocation gateway between Layer 2 resource resolution and specialist execution.

1. Resource discovery and route resolution are not authorization. The gateway independently checks the caller and resource policy.
2. The gateway fails closed if no authorization provider or trusted transport adapter is configured.
3. It resolves an exact resource version, requires published lifecycle status and passing validation evidence, confirms the operation exists, and checks supplied schema identifiers against the registered operation.
4. The initial gateway accepts injected authorization and transport callables only. It does not perform arbitrary network requests, load plugins, execute shell commands, or resolve credentials itself.
5. Secret-shaped fields are rejected in request context. Credentials belong to a secure runtime/transport identity mechanism.
6. Dry-run performs validation and authorization but does not dispatch. Timeouts are bounded and normalized into protocol responses.
7. The first version uses standard-library envelope checks and schema-reference matching. Full JSON Schema payload validation, schema dereferencing, async jobs/cancellation, idempotency enforcement, audit persistence, and production transport hardening remain future work.
8. Mock-based tests are added; they do not contact external services. Their execution status must be reported separately from their creation.

Implementation paths:
- `universal_notation_hub/gateway/invocation_gateway.py`
- `universal_notation_hub/gateway/__init__.py`
- `tests/test_invocation_gateway.py`
- `docs/UNH-AGI-Invocation-Gateway-Milestone-3.md`


## Milestone 4 — Calligraphy Reference Domain decisions

The first end-to-end specialist domain is implemented as a deterministic CWSR-Lite reference pipeline.

1. Domain ID is `domain.calligraphy`; notation ID is `notation.cwsr-lite@1.0.0`.
2. Four independently registered resources form the domain: knowledge lookup, notation composer, notation validator, and SVG renderer.
3. Every stage is invoked through the shared Invocation Gateway using the same resource registry and an explicit principal authorized for the calligraphy domain. The domain adapter is local/in-process and makes no external network requests.
4. The knowledge corpus contains the classical poem `静夜思` as a demonstration entry. Unknown titles are not guessed; callers must supply exact text. User-supplied text is preserved.
5. CWSR-Lite records source text, title/author, style, layout, canvas dimensions, and ordered glyph positions. The validator checks notation/version, style/layout, canvas bounds, and glyph/text sequence consistency.
6. The renderer emits SVG text layout. Font selection is a rendering hint; brush pressure, ink physics, paper texture, and authentic brush-stroke generation are not claimed. PNG/PDF export is not part of this increment.
7. Resource manifests carry prototype publication and a self-assessment validation marker to permit gateway exercise; this is not evidence of executed CI tests or independent certification.
8. The end-to-end response includes the score, validation result, SVG artifact, resource versions, and explicit evaluation checks.

Implementation paths:
- `implementation_hub/domains/calligraphy/reference_domain.py`
- `implementation_hub/domains/calligraphy/cwsr-lite-score.schema.json`
- `implementation_hub/domains/calligraphy/__init__.py`
- `tests/test_calligraphy_reference_domain.py`
- `docs/UNH-AGI-Calligraphy-Reference-Domain-Milestone-4.md`


## Milestone 5 — General Intelligence Hub integration decisions

The next increment extends the existing deterministic IntelligenceAgent and lexical notation discovery rather than replacing them. A separate resource-oriented orchestration path is added under `intelligence_hub/orchestration`.

1. The General Intelligence Hub owns adapter selection, plan resolution, Layer 2 provider discovery, ordered execution, trace capture, and outcome evaluation.
2. Domain task adapters interpret domain-specific input and declare capability/operation/schema requirements. They build step inputs and evaluate outputs, but they do not select concrete resource IDs.
3. Layer 2 selects eligible resources using required capability, domain, notation compatibility, lifecycle status, and validation status. The initial selection policy is deterministic by resource ID and version, with candidate count and rationale recorded.
4. Layer 3 operations are invoked only through the existing InvocationGateway. The gateway remains responsible for independent authorization and route enforcement.
5. A CalligraphyTaskAdapter is the first demonstration. It requests four capabilities (text lookup, score composition, score validation, SVG rendering); the orchestration core discovers the providers from manifests rather than hardcoding resource IDs.
6. The adapter's natural-language intake is deliberately narrow and deterministic. Structured tasks are supported; the text shortcut recognizes a small set of Calligraphy/书法 requests and the known 静夜思 poem. This is not a claim of general language understanding.
7. Dry-run resolves the entire plan without dispatch. Missing adapters or capabilities fail explicitly. Unknown poem titles are not guessed.
8. The first planner uses ordered sequential steps. Dependency DAGs, parallel execution, semantic provider ranking, health-aware failover, replanning, retries, compensation, asynchronous jobs, and AD-CDE-generated adapters remain future work.
9. The milestone demonstrates an extensible orchestration boundary; it does not establish AGI. The committed tests have not been executed in this milestone.

Implementation paths:
- `intelligence_hub/orchestration/general_intelligence.py`
- `intelligence_hub/orchestration/__init__.py`
- `intelligence_hub/__init__.py`
- `implementation_hub/domains/calligraphy/task_adapter.py`
- `tests/test_general_intelligence_hub.py`
- `docs/UNH-AGI-General-Intelligence-Hub-Milestone-5.md`


## Milestone 6 — Cross-domain intelligence and coordination decisions

The project adds a two-domain reference workflow to test whether Layer 1 can coordinate independently registered specialist resources across domain boundaries.

1. A plan step may declare its own `domain_id`. Layer 1 applies this step-level domain constraint during Layer 2 capability discovery and falls back to the task-level domain for single-domain tasks.
2. The Calligraphy + Music composite adapter defines subtask order and data dependencies, but does not choose concrete resource IDs. Layer 1 resolves each capability from Layer 2 manifests.
3. The shared reference environment registers the symbolic Music accompaniment composer separately under `domain.music`, alongside the existing Calligraphy resources under `domain.calligraphy`.
4. The workflow resolves poem text, composes and validates a CWSR-Lite score, renders SVG, then passes source text and glyph-count metadata to the Music resource to create symbolic events.
5. The gateway authorizer checks that the caller is authorized for every domain declared by the selected resource. Authorization for Calligraphy alone is insufficient to invoke the Music resource.
6. Integrated evaluation checks structural validity, artifact creation, source-text continuity, and event-to-glyph count correspondence. These checks do not establish aesthetic quality or deep semantic equivalence between poetry and music.
7. The Music resource is symbolic only; it does not synthesize audio. The deterministic adapter is a reference decomposition, not autonomous natural-language planning.
8. The implementation remains sequential and local. Dependency-DAG scheduling, parallel execution, replanning, recovery, quality-calibrated provider selection, and autonomous cross-domain decomposition remain future work.
9. Tests are committed but have not been executed for this milestone. The milestone demonstrates cross-domain orchestration plumbing, not AGI.

Implementation paths:
- `intelligence_hub/orchestration/general_intelligence.py`
- `implementation_hub/domains/music/reference_resource.py`
- `implementation_hub/domains/cross_domain/__init__.py`
- `implementation_hub/domains/cross_domain/reference_environment.py`
- `implementation_hub/domains/cross_domain/task_adapter.py`
- `tests/test_cross_domain_coordination.py`
- `docs/UNH-AGI-Cross-Domain-Coordination-Milestone-6.md`


## Milestone 7 — General task decomposition and dependency-graph planner

The user requested a general task decomposition and dependency-graph planner and asked that this discussion be saved. The project adds a reusable Layer 1 DAG abstraction. It validates node identity and dependency references, rejects cycles, computes deterministic topological order, and exposes dependency batches as parallel-ready groups alongside a sequential strategy.

Legacy adapters with no dependency metadata retain sequential behavior. The Calligraphy + Music adapter declares explicit dependencies: knowledge → compose → validate, followed by render and music as independently ready work after validation. Both are surfaced in the same dependency batch. The executor remains sequential; no concurrent execution is claimed.

The planner still relies on task adapters to propose domain-specific subtask descriptions. This improves generality of planning representation but is not yet autonomous decomposition of arbitrary unfamiliar tasks. Future work includes semantic task decomposition, capability matching, safe concurrent execution, cost/resource-aware strategy selection, runtime replanning, and recovery.

Implementation paths:
- `intelligence_hub/orchestration/dependency_graph.py`
- `intelligence_hub/orchestration/general_intelligence.py`
- `intelligence_hub/orchestration/__init__.py`
- `implementation_hub/domains/cross_domain/task_adapter.py`
- `tests/test_dependency_graph.py`
- `docs/UNH-AGI-Task-Decomposition-and-Dependency-Graph-Planner-Milestone-7.md`


## Milestone 8 — Autonomous semantic task decomposition and adaptive planning

The user requested investigation and implementation of goal-driven Layer 1 decomposition, capability discovery, dependency graph construction without hand-authored domain plans, and revision after failed or inadequate execution.

The implementation adds `AutonomousTaskPlanner` as a reusable Layer 1 planning subsystem. It accepts an injected semantic decomposition provider, validates its proposed subtask graph through the shared dependency-graph abstraction, resolves capability/operation requirements against Layer 2 manifests, and rejects concrete resource IDs supplied by the semantic provider. Provider selection uses declared planning cost/quality metadata when available, with deterministic tie-breaking; these fields remain heuristics and are not represented as empirical measurements.

Adaptive replanning passes bounded failure/evaluation feedback and the prior plan to the semantic provider, excludes the provider associated with the failed step, and validates/resolves the revised proposal. The planner returns a resolved graph but does not execute it; all real invocations remain subject to the Layer 3 Invocation Gateway and authorization checks.

Implementation paths:
- `intelligence_hub/planning/autonomous_planner.py`
- `intelligence_hub/planning/__init__.py`
- `tests/test_autonomous_planning.py`
- `docs/UNH-AGI-Autonomous-Semantic-Task-Decomposition-Milestone-8.md`

The semantic provider is injected rather than bundled. Consequently, this milestone establishes the orchestration contract and safety boundary, not autonomous semantic intelligence by itself. End-to-end execution of revised plans, true parallel dispatch, empirical provider calibration, and unfamiliar-task benchmarks remain future work.


## Milestone 9 — Autonomous execution, parallel scheduling and self-correcting recovery

The user requested implementation of Milestone 9 and persistence of the discussion. This increment adds a Layer 1 execution engine that consumes resolved dependency graphs, runs independent ready steps concurrently, enforces dependencies, dispatches only through the Layer 3 Invocation Gateway, evaluates outcomes, and can request bounded replanning.

Retries are deliberately restricted: a retry occurs only when the gateway marks the failure retryable and the selected operation manifest explicitly declares idempotency. The autonomous planner now carries operation idempotency and side-effect metadata into resolved plan steps. The executor returns partial outputs and traces on failure, does not schedule downstream batches after a required step fails, and can reuse previously completed outputs only when the step specification and built input fingerprints match exactly. A supplied replanner may revise the plan after a failed step or inadequate goal evaluation.

The executor uses bounded thread-pool parallelism. To support concurrent gateway lookups, the SQLite-backed Layer 2 resource registry now uses a thread-shareable connection with serialized access to registry operations. The semantic planner also enforces published lifecycle and passing validation status regardless of decomposer-supplied constraints. The executor does not implement durable checkpoints, resource quotas/rate limiting, automatic rollback or compensation. Those remain future work; side-effecting operations require explicit domain-specific compensation before recovery can safely undo them. The executor does not invoke specialist handlers directly and does not bypass gateway authorization.

Implementation paths:
- `intelligence_hub/execution/autonomous_executor.py`
- `intelligence_hub/execution/__init__.py`
- `intelligence_hub/planning/autonomous_planner.py`
- `universal_notation_hub/registry/resource_registry.py`
- `tests/test_autonomous_execution.py`
- `tests/test_resource_registry.py`
- `docs/UNH-AGI-Autonomous-Execution-Parallel-Scheduling-Recovery-Milestone-9.md`

The tests cover concurrent independent work, dependency scheduling, safe retry conditions, reuse of unchanged outputs, and bounded replanning. Tests are committed but have not been executed in this environment.


## Release version correction — Milestone 9

The user clarified that the project remains on the `0.6.x` release line and that the Milestone 9 increment must be versioned as `0.6.1`, not `0.7.0`. Accordingly, the Milestone 9 branch updates the README release heading, `pyproject.toml`, and `VERSION` to `0.6.1`. Milestone 8 remains `0.6.0`; Milestone 9 is a patch increment over it. The project pull requests are integrated into the repository's existing default branch, `master` (the open PRs were already targeting `master`; no separate `main` branch is assumed).


## Development workflow decision — use `dev-0.6`

The user directed that ongoing development from this point forward should take place on one long-lived branch, `dev-0.6`, rather than creating a new branch for every milestone. The branch was created from the integrated `master` baseline at v0.6.1. Future 0.6-series milestone work should be committed directly to `dev-0.6`; integrate to `master` only when the user requests a release/integration. Do not create per-milestone branches unless explicitly requested.

## Milestone 10 — Autonomous Learning, Experience Memory and Strategic Self-Improvement

The user requested implementation of Milestone 10 and asked to save this discussion. Work was performed directly on `dev-0.6`, keeping the stable release baseline at v0.6.1.

Implemented:
- `intelligence_hub/learning/experience_memory.py`: thread-safe SQLite experience store; append-only compact run records; goal/plan fingerprints; domain, strategy, tags, outcome, evaluation, step and replan metadata; aggregate strategy statistics; persisted proposals and review decisions.
- `intelligence_hub/learning/strategic_learner.py`: minimum-sample and observed-gap thresholds; descriptive comparison of strategy outcomes; creates proposals for controlled held-out experiments; does not claim causal learning.
- `intelligence_hub/learning/__init__.py`: public exports.
- `intelligence_hub/execution/autonomous_executor.py`: optional experience-memory integration records terminal success/failure outcomes; memory write errors are reported separately and do not invalidate execution.
- `tests/test_experience_memory.py`: privacy boundary, statistics, evidence thresholds, explicit review, and concurrent writes.
- `tests/test_autonomous_learning_integration.py`: optional executor-memory integration.
- `docs/UNH-AGI-Autonomous-Learning-Experience-Memory-Strategic-Self-Improvement-Milestone-10.md`: design, API, tests, boundaries and acceptance criteria.
- `README.md`: development branch and Milestone 10 summary.

Safety and research boundaries:
- Raw goals/prompts, operation inputs, outputs, credentials and artifact contents are not persisted by the experience memory; goal and plan fingerprints are stored instead.
- Strategy comparisons are observational associations and may be confounded.
- Proposals require explicit human review. Approval records the decision but does not deploy or apply a policy/code change.
- No model-weight training, autonomous code modification, automatic provider promotion, permission changes, or unsupervised production rollout is claimed.
- Tests were added but have not been run in this environment.

The intended controlled loop is: execute → record compact evidence → aggregate outcomes → propose a bounded experiment → human review. Stable release version remains 0.6.1; Milestone 10 development is on `dev-0.6`.


## Milestone 11 — Autonomous Knowledge Acquisition, Semantic Experience Retrieval and Cross-Domain Transfer Learning

The user requested implementation of Milestone 11 and asked that this discussion be saved. Work was performed directly on the long-lived `dev-0.6` branch. Stable release baseline remains v0.6.1; no release version bump, milestone branch, or pull request was created.

Implemented:
- `intelligence_hub/learning/knowledge_acquisition.py`: local SQLite provenance ledger for caller-supplied knowledge candidates. Mandatory title/content/source URI/source type/license, SHA-256 content digest, domain/tags, pending-review quarantine, explicit approve/reject decision with reviewer/rationale, and approved-only search.
- `intelligence_hub/learning/semantic_retrieval.py`: deterministic explainable token-set Jaccard retrieval over approved knowledge and compact experience records; supports domain and successful-only filters.
- `intelligence_hub/learning/cross_domain_transfer.py`: proposes source-domain strategies when minimum successful samples, shared explicit task tags and observed success thresholds are met. Recommendations require target-domain validation.
- `intelligence_hub/learning/__init__.py`: exports Milestone 11 public APIs.
- `tests/test_milestone_11_learning.py`: provenance, quarantine/review, approved-only retrieval, experience ranking, cross-domain transfer and evidence-threshold tests.
- `docs/UNH-AGI-Autonomous-Knowledge-Acquisition-Semantic-Retrieval-Cross-Domain-Transfer-Milestone-11.md`: architecture, APIs, safety boundaries and next research steps.
- `README.md`: Milestone 11 summary and test reference.

Research and safety boundaries:
- Knowledge intake accepts content supplied by a caller; it does not autonomously crawl the web or independently verify source authenticity, license claims or factual correctness.
- Candidate material remains quarantined until an explicit review. Approved content remains data, not executable instructions.
- Semantic retrieval uses deterministic token overlap, not embeddings or deep semantic understanding.
- Cross-domain tag overlap is a heuristic, not proof of semantic equivalence or transferability.
- Transfer recommendations require held-out target-domain evaluation and do not change planner behavior, provider ranking, permissions or policy.
- Layer 2 validation and Layer 3 gateway authorization remain mandatory.
- Tests were added but have not been executed in this environment.

Intended learning flow now becomes: acquire with provenance → quarantine and review → retrieve relevant knowledge/experience → propose cross-domain strategy candidates → validate on target-domain tasks → human-governed adoption.


## Milestone 12 — Autonomous Reasoning, Hypothesis Generation, Experiment Design and Scientific Discovery

The user requested implementation of Milestone 12 and asked that this discussion be saved. Work was performed directly on the persistent `dev-0.6` branch. Stable release baseline remains v0.6.1; no milestone branch, release bump, pull request or merge was created.

Implemented:
- `intelligence_hub/reasoning/scientific_discovery.py`: `ScientificDiscoveryWorkbench`, a SQLite-backed research workbench that analyzes Milestone 10 strategy outcome statistics and proposes explicitly unvalidated comparative hypotheses. Hypotheses include null/alternative statements, observed descriptive differences and confounders. Caller-supplied candidate factors can create exploratory hypotheses.
- Experiment design requires distinct control/treatment arms, primary metric, predeclared success criterion, sample size and an assignment strategy. Protocols are persisted as drafts with execution disabled.
- Explicit reviewer decision is required before aggregate results can be recorded. Result recording validates counts and stores descriptive success rates/difference; it does not calculate statistical significance or infer causality.
- `intelligence_hub/reasoning/__init__.py`: public exports.
- `tests/test_milestone_12_scientific_discovery.py`: hypothesis generation, protocol validation, review gating, aggregate result recording and invalid-count tests.
- `docs/UNH-AGI-Autonomous-Reasoning-Hypothesis-Generation-Experiment-Design-Scientific-Discovery-Milestone-12.md`: architecture, API, boundaries and future work.
- `README.md`: Milestone 12 summary and test command.

Scientific integrity and safety boundaries:
- Hypotheses are candidates, not established facts or discoveries.
- Observed strategy rates are descriptive and may be confounded by task mix, difficulty, provider availability and selection effects.
- The workbench designs protocols but does not run experiments, randomize participants, recruit subjects or interact with external systems.
- Approval is a recorded human review, not operational authorization.
- Aggregate rate differences do not establish statistical significance or causality; validated analysis methods and adequate study design remain future work.
- Real experiments must independently satisfy applicable ethical, legal, privacy and safety requirements.
- Layer 2 validation and Layer 3 gateway authorization remain mandatory for any future operational execution.
- Tests were added but have not been executed in this environment.

Intended workflow: retrieve evidence → generate falsifiable hypotheses → pre-register control/treatment design → human review → separately authorized experiment → record aggregate results → evaluate reproducibility and limitations.


## Milestone 13 — Autonomous Meta-Reasoning, Cognitive Architecture, Self-Evaluation and Recursive Intelligence Improvement

The user approved Milestone 13 and requested implementation plus preservation of this discussion. Work was performed directly on the persistent `dev-0.6` branch. The stable release baseline remains v0.6.1; no release bump, milestone branch, pull request or merge was created.

Implemented:
- `intelligence_hub/metacognition/cognitive_architecture.py`: `CognitiveArchitecture` and `MetaReasoningError`. The assessment layer accepts a goal, plan and execution result and evaluates dependency graph integrity, trace reliability, goal-evaluation coverage and replanning overhead.
- The output includes separate heuristic dimensions, a transparent aggregate score, findings, bounded reflection depth, recommended next steps and explicit limitations.
- Optional injected collaborators connect Milestone 10 experience retrieval/strategic analysis, Milestone 11 approved-knowledge retrieval, and Milestone 12 hypothesis generation. Collaborator errors are isolated and surfaced as diagnostics.
- A SQLite review journal stores only domain, fingerprints, score/status, compact findings/recommendations and reflection depth. Raw goals/prompts, plans, execution outputs, credentials and artifacts are not persisted.
- `intelligence_hub/metacognition/__init__.py`: public exports.
- `tests/test_milestone_13_metacognition.py`: successful episode assessment, cycle detection, missing evaluation, invalid input and journal privacy tests.
- `docs/UNH-AGI-Autonomous-Meta-Reasoning-Cognitive-Architecture-Self-Evaluation-Milestone-13.md`: design, API example, boundaries and next research steps.
- `README.md`: Milestone 13 architecture summary and focused test command.

Architecture and safety boundaries:
- This is a meta-evaluation and reflection layer, not a self-modifying agent. It does not change plans, code, policies, model weights, provider rankings, resource manifests, permissions or authorization rules.
- Reflection is bounded (configured maximum depth 0–5) and diagnostic; recommendations are not executed automatically.
- The scores are transparent heuristic diagnostics, not calibrated measures of intelligence or reasoning quality.
- A successful execution trace does not establish semantic correctness, factuality, safety or user satisfaction.
- Retrieved content and historical correlations remain fallible; similarity is not truth and observational strategy rates do not establish causality.
- Any later operational execution remains subject to Layer 2 validation and Layer 3 Invocation Gateway authorization.
- Tests were added but have not been executed in this environment.

The intended integrated loop is: plan → execute through the authorized gateway → evaluate task outcome → inspect reasoning and execution evidence → retrieve relevant approved knowledge/experience → formulate bounded recommendations or hypotheses → human review and separately authorized validation. Recursive improvement remains advisory until supported by independent benchmarks, reproducible experiments and explicit governance.


## Development priority decision — make UNH-AGI operational before adding more intelligence milestones

The user questioned whether the proposed Milestone 14 (Autonomous Cognitive Strategy Selection, Adaptive Reasoning and Benchmark-Driven Intelligence Optimization) is necessary now. The decision is **to defer Milestone 14 and other nonessential intelligence expansion**. The immediate objective is to make the existing UNH-AGI prototype work as one integrated, reproducible system before pursuing further intelligence improvements.

The next development work should prioritize, in order:

1. **Architecture integration:** verify and connect the existing Layer 1 Intelligence Hub, Layer 2 Universal Notation/Resource Hub, and Layer 3 Invocation Gateway/implementation components. Ensure the Milestones 7–13 capabilities are integrated where useful rather than remaining isolated modules.
2. **End-to-end task lifecycle:** demonstrate the complete path from user task intake through decomposition, dependency planning, Layer 2 capability/resource discovery and validation, Layer 3 authorization and invocation, execution/recovery, and goal-level evaluation/result delivery.
3. **Reliability and correctness:** identify and fix integration defects, inconsistent contracts, configuration and persistence issues, error handling gaps, and recovery edge cases. Preserve fail-closed authorization and mandatory Layer 2 validation.
4. **Execute and repair tests:** run the existing test suite, distinguish failures from environment/setup problems, fix regressions, and add meaningful integration and end-to-end coverage. Do not report tests as passing unless they were actually executed successfully.
5. **Working demonstrations:** establish reproducible end-to-end demonstrations for Calligraphy and the existing cross-domain workflow, then evaluate at least one unfamiliar task to expose generality limits.
6. **Reproducible setup and documentation:** document dependencies, installation, configuration, startup, example tasks, expected outputs, and troubleshooting so another developer can run the prototype reliably.

Milestone 14 is not cancelled as a research direction; it is deferred until the current architecture has demonstrated reliable integrated operation and benchmarkable end-to-end behavior. Further autonomous learning, strategy optimization, recursive self-improvement, and other advanced intelligence features should be justified by observed system needs rather than added merely as new milestones.

The agreed development principle is: **make the existing UNH-AGI work first; verify it end to end; improve intelligence only after operational foundations are demonstrated.** Continue development on the persistent `dev-0.6` branch. Keep the stable release baseline at v0.6.1, and do not create a release, pull request, merge, or version bump unless the user explicitly requests it.

## Follow-up decision — document and proceed with operational integration

After agreeing to defer Milestone 14, the user confirmed that the README should be updated and this discussion saved. The README now records operational integration and verification as the immediate development priority.

The next work should begin with a repository and test-baseline audit before making further code changes. Inspect the current package structure, entry points, configuration and persistence contracts, existing tests, and documented run commands. Run the available tests where the environment permits, record actual outcomes, and distinguish code failures from setup or environment failures. Use those findings to identify the smallest necessary integration fixes and add end-to-end coverage.

The operational acceptance path remains: task intake → Layer 1 decomposition and dependency planning → Layer 2 capability/resource discovery and validation → Layer 3 authorization and invocation → execution/recovery → goal-level evaluation and result delivery. Establish reproducible Calligraphy and cross-domain demonstrations, then use an unfamiliar task to identify limits. Improve setup and troubleshooting documentation as needed.

No Milestone 14 implementation, code changes, release, pull request, merge, or version bump was authorized by this discussion. Continue on `dev-0.6`; retain v0.6.1 as the stable release baseline. Preserve mandatory Layer 2 validation and fail-closed Layer 3 authorization, and never claim tests pass unless they have actually run successfully.

The agreed principle remains: **make the existing UNH-AGI work first; verify it end to end; improve intelligence only after operational foundations are demonstrated.**

## README consistency review — clarify v0.5 history and current implementation status

The user identified that the root README's v0.5 section was confusing and requested a careful update consistent with the recorded design decisions and implemented code. The root README was rewritten to distinguish the current v0.6.1 baseline, historical v0.5 route optimization, the three-layer architecture, reference workflows, and the modular Milestones 7–13 components.

The revised README makes these distinctions explicit:

1. **v0.5 is historical:** quality-aware notation-mapping route selection is described as an earlier capability based on declared reliability, semantic-loss, and execution-cost metadata—not as a new/current release feature or empirically calibrated optimization.
2. **Core architecture:** Layer 1 plans and coordinates; Layer 2 registers, validates, discovers, and resolves resources but does not authorize or execute them; Layer 3 invocation remains behind the fail-closed Invocation Gateway and explicitly injected authorization/transport adapters.
3. **Reference demonstrations vs. modular milestones:** the existing CLI commands are described as deterministic demonstrations assembled by `unh_setup.py`. The README explicitly avoids implying that all Milestones 7–13 are already integrated into one autonomous runtime.
4. **Milestones 7–13:** the README summarizes dependency planning, injected-provider semantic planning, bounded execution/recovery, experience memory, reviewed knowledge intake and lexical retrieval, scientific-discovery protocols, and advisory meta-reasoning with their important limitations.
5. **Verification honesty:** test commands are documented, but no claim is made that the complete suite currently passes. A fresh baseline must be run in the target environment.
6. **Research boundaries:** deterministic/narrow adapters, heuristic metadata, lexical retrieval, caller-supplied knowledge, human review, symbolic-only Music, SVG text-layout Calligraphy rendering, and mandatory Layer 2/Layer 3 controls are stated plainly.
7. **Development direction:** Milestone 14 remains deferred while operational integration, end-to-end testing, reproducible demonstrations, unfamiliar-task evaluation, and setup documentation take priority.

The README retains the stable v0.6.1 release baseline and the persistent `dev-0.6` workflow. No source-code behavior, version, release, pull request, or merge was changed as part of this documentation correction.

## Architecture clarification — General Intelligence Hub and the notation lifecycle

The user confirmed that the three architectural layers should be described explicitly as **hubs**, and clarified the intended scope of Layer 1. The agreed terminology for the architecture description is:

1. **Layer 1 — General Intelligence Hub**
2. **Layer 2 — Universal Notation and Resource Hub**
3. **Layer 3 — Interpretation and Implementation Hub**

These are functional hubs and do not imply that each must be deployed as a separate physical server or process.

### Layer 1: General Intelligence Hub

Layer 1 is broader than task planning or orchestration. Its responsibilities include the full intellectual path from user input to a formal, representable and solvable task:

- Understand natural-language, structured, multimodal and file-based user input; extract intent, goals, context, constraints, preferences and expected outcomes; ask for clarification when necessary.
- Understand and formalize the task, including scope, requirements, assumptions and success criteria.
- Identify the relevant specialist domain or combination of domains, including interdisciplinary dependencies.
- Discover and evaluate available domain-specific notation systems through Layer 2; match notation systems to the task based on expressive adequacy, semantics, versions, constraints, compatibility and available implementations.
- Author task-specific notation instances using existing notation systems.
- Detect representational gaps and propose, author, extend or evolve notation-system definitions when existing systems are inadequate.
- Decompose tasks, construct dependency graphs, identify parallel opportunities and alternatives, coordinate execution through the controlled Layer 3 boundary, and evaluate outcomes.
- Use reasoning, learning and meta-reasoning to improve task understanding, notation selection, planning and problem-solving under appropriate governance.

### Distinguish notation instances from notation systems

Two activities must remain conceptually separate:

- **Task-specific notation authoring** creates a particular representation or instance using an existing notation system.
- **Notation-system development/evolution** creates or changes the underlying representational system, such as its grammar, semantics, constraints, mappings or version.

Layer 1 performs the intellectual analysis and authors proposals. Layer 2 provides controlled registration, validation, versioning, provenance, lifecycle management and publication. Layer 3 provides compatible composers, interpreters, runtimes and implementations. A proposed notation system must not become trusted or operational merely because Layer 1 generated it; validation and governance remain necessary.

### Hub boundaries and current implementation status

Layer 2 is shared notation and resource infrastructure, not the component that understands user intent or independently decides how to solve a task. Layer 3 supplies interpretation and implementation capabilities, while the Invocation Gateway remains the policy-enforcing authorization and execution boundary.

This clarification records the intended architecture. It does not claim that the current prototype already has general multimodal understanding, robust domain inference, general notation-system authoring/evolution, or a fully integrated end-to-end lifecycle. Existing deterministic adapters and modular Milestones 7–13 remain bounded implementation capabilities. Development continues on dev-0.6; v0.6.1 remains the stable release baseline. No source-code behavior, release, pull request, merge or version bump is authorized by this documentation update.

## Architecture clarification — three internal layers, with hubs for external project integration

The user clarified that the three layers should not be titled as three separate “hubs.” The three layers describe the capabilities and responsibilities of UNH-AGI itself:

1. **Layer 1 — General Intelligence**
2. **Layer 2 — Universal Notation and Resource Infrastructure**
3. **Layer 3 — Interpretation and Implementation**

UNH-AGI is intended to perform functions across all three layers using components and resources within its own project/deployment. The architecture does not require it to depend on three external hubs or to outsource a layer.

The word **hub** instead describes an integration/discovery mechanism through which UNH-AGI can connect to other independent projects and invoke their capabilities. Examples include notation hubs, resource registries, specialist capability hubs, and implementation/service hubs. Such external projects are resource providers, not replacements for UNH-AGI's own layers.

The intended interaction is:

- Layer 1 understands the user task and decides which capabilities are needed, whether internal or external.
- Layer 2 discovers and resolves notation systems, resources, capabilities, versions, compatibility, provenance, and validation information. It can use internal registries and connect to external registries/hubs.
- Layer 3 interprets and implements the selected representations using internal implementations or authorized external project resources. Invocation of external resources passes through the controlled Invocation Gateway and its authorization and policy checks.

The system should prefer a suitable internal capability when available, but may use an external project when it provides a suitable capability or resource. External discovery does not imply trust or permission to execute. Validation, provenance, compatibility, authorization, and execution controls remain mandatory.

This is an architectural clarification, not a claim that general-purpose external federation or every internal three-layer capability is already fully implemented. Existing implementation limitations remain as documented. Development remains on the dev-0.6 branch; stable release baseline remains v0.6.1. No source-code behavior, release, pull request, merge, or version bump is authorized by this clarification.
