# UNH-AGI v0.6.1

**Author:** Lican Huang  
**License:** MIT License  
**Copyright:** (c) 2026 Lican Huang

UNH-AGI is a local research prototype for investigating the Universal Notation Hypothesis. It uses three cooperating hubs:

1. **Intelligence Hub (Layer 1):** task discovery, planning, orchestration, constrained notation engineering and feedback.
2. **Universal Notation Hub (Layer 2):** notation registration, repositories, validation, mappings, capability discovery, versioning and provenance.
3. **Interpretation and Implementation Hub (Layer 3):** notation interpreters, domain implementations, execution dispatch and evaluation.

## New in v0.6.1

- **Dependency-aware parallel execution:** Layer 1 schedules independent ready steps concurrently with a configurable worker limit.
- **Self-correcting recovery:** bounded failure/evaluation replanning can preserve unchanged completed outputs using step/input fingerprints.
- **Safe retries:** retries require both gateway-reported retryability and manifest-declared idempotency; all calls remain behind Layer 3 authorization.

## New in v0.6

- **Autonomous semantic planning contract:** an injected semantic provider decomposes goals into capability-based subtasks; Layer 1 validates the graph and resolves Layer 2 providers.
- **Adaptive replanning:** bounded feedback-driven decomposition revisions exclude the provider associated with the failed step.
- **Provider isolation:** semantic planners cannot select concrete resource IDs or bypass Layer 3 authorization.

## New in v0.5

- **Quality-aware mapping routes:** mapping edges now declare confidence, estimated semantic loss and execution cost.
- **Adaptive route selection:** the mapping graph uses a cost-aware shortest-path algorithm rather than choosing the first breadth-first route.
- **Explainable route planning:** the agent reports mapper IDs, route cost, declared reliability, estimated cumulative semantic loss and execution cost.
- **Route execution trace:** completed transformations include the selected route metrics.
- **Author and license metadata:** project metadata identifies Lican Huang; the repository includes the standard MIT License.

Route weights can be customized by callers. Defaults prioritize reliability, then semantic preservation, with a smaller contribution from declared execution cost. These values are currently integrator-supplied metadata, not empirically calibrated measurements.

## Run

Requires Python 3.10+ and no third-party runtime packages. Run from this directory:

```bash
python __main__.py registry
python __main__.py discover --task "create calligraphy using brush strokes" --domain calligraphy
python __main__.py plan-route
python __main__.py route
python __main__.py calligraphy
python __main__.py music
python __main__.py cross-domain
python __main__.py notation-lab
python -m unittest discover -s tests -v
```

## Layer 2 resource registry (initial implementation)

A versioned SQLite-backed resource registry is available in `universal_notation_hub.registry`. It supports resource manifest registration, exact capability filtering, domain/lifecycle/validation/notation constraints, multi-version lookup, and stable-ID route resolution. The resolver returns route metadata only; it does not authenticate callers or invoke remote services. See [the implementation note](docs/UNH-AGI-Layer-2-Registry-Implementation.md) and [the project discussion record](docs/UNH-AGI-Project-Discussion-Record.md).

Run its focused tests with:

```bash
python -m unittest tests.test_resource_registry -v
```

## Adaptive route model

For each mapping edge, the prototype combines three declared quantities:

- reliability cost: `-log(confidence)`
- semantic-loss cost: the declared semantic-loss estimate
- execution cost: the declared relative cost

The default route cost is:

`-log(confidence) + 3 × semantic_loss + 0.1 × execution_cost`

Path reliability is multiplied across edges. Cumulative semantic loss is estimated as `1 - product(1 - loss_i)`. These are planning heuristics, not claims of measured semantic equivalence. Route selection can only choose among registered mappings; it does not yet learn mappings from data.

## Research boundaries

- Task-to-notation discovery remains lexical and explainable, not deep semantic understanding.
- Route optimization operates on declared metadata; confidence, loss and cost need empirical calibration.
- CWSR is a small CWSR-Lite demonstration, not the complete CWSR specification or the full Calligraphy repository.
- Music events are symbolic; no audio renderer is included.
- Painting notation (PSR) and mathematical notation are registered but do not yet have executable domain pipelines.
- Notation engineering remains constrained and approval-gated; arbitrary generated code is not executed.
- The agent is a deterministic research prototype, not an autonomous AGI system.

## Architectural principle

Notations, interpreters, implementations and mappings are many-to-many. Syntactic validity, declared semantics, semantic compatibility, operational execution and empirical evaluation are distinct. The hub records these distinctions rather than assuming that a valid notation guarantees a correct result.

## License

This project is distributed under the MIT License. See [LICENSE](LICENSE).


## General Intelligence Hub orchestration (Milestone 5)

The resource-oriented orchestration path extends the existing Intelligence Hub prototype. Domain task adapters declare task interpretation, capability requirements, step input construction, and evaluation; the hub discovers concrete providers through the Layer 2 resource registry and invokes them through the Layer 3 gateway. The first Calligraphy adapter demonstrates a four-step capability-discovered workflow.

See [Milestone 5 — General Intelligence Hub Integration](docs/UNH-AGI-General-Intelligence-Hub-Milestone-5.md) and the [project discussion record](docs/UNH-AGI-Project-Discussion-Record.md).

Run the focused tests with:

```bash
python -m unittest tests.test_general_intelligence_hub -v
```

The Calligraphy intake adapter is a deterministic reference adapter, not a general natural-language understanding model. Tests are committed but have not been run as part of this milestone.


## Cross-domain coordination (Milestone 6)

The General Intelligence Hub now supports per-step domain constraints in a composite plan. The Calligraphy + Music reference workflow discovers resources independently from `domain.calligraphy` and `domain.music`, invokes each through the shared gateway, and evaluates the integrated outputs. The Music resource emits symbolic events only; it does not synthesize audio.

See [Milestone 6 — Cross-Domain Intelligence and Coordination](docs/UNH-AGI-Cross-Domain-Coordination-Milestone-6.md), the [cross-domain tests](tests/test_cross_domain_coordination.py), and the [project discussion record](docs/UNH-AGI-Project-Discussion-Record.md).

Run the focused tests with:

```bash
python -m unittest tests.test_cross_domain_coordination -v
```

The tests are committed but have not been executed as part of this milestone.


## Task decomposition and dependency-graph planner (Milestone 7)

Layer 1 now validates adapter-proposed task graphs, detects missing dependencies and cycles, computes deterministic topological order, and exposes dependency batches showing parallel-ready work. Legacy plans remain sequential by default. The Calligraphy + Music reference workflow identifies rendering and symbolic music composition as independently ready after score validation. The current executor still runs sequentially; concurrent dispatch and autonomous decomposition of arbitrary tasks are future work.

See [Milestone 7](docs/UNH-AGI-Task-Decomposition-and-Dependency-Graph-Planner-Milestone-7.md), [dependency graph tests](tests/test_dependency_graph.py), and the [project discussion record](docs/UNH-AGI-Project-Discussion-Record.md).


## Autonomous semantic task decomposition (Milestone 8)

Layer 1 now exposes `AutonomousTaskPlanner`, which accepts a goal and an injected semantic decomposition provider, validates proposed subtasks and dependencies, and resolves capability/operation requirements against published, validated Layer 2 resources. The provider proposes intents and capability needs; it cannot choose resource IDs. Bounded adaptive replanning supplies failure/evaluation feedback to the decomposer and excludes the provider associated with the failed step. This component returns a resolved plan; execution remains a separate Layer 3 gateway responsibility. It is a planning contract, not a bundled foundation model or a claim of autonomous AGI.

See [Milestone 8](docs/UNH-AGI-Autonomous-Semantic-Task-Decomposition-Milestone-8.md), [autonomous planning tests](tests/test_autonomous_planning.py), and the [project discussion record](docs/UNH-AGI-Project-Discussion-Record.md).

Run the focused tests with:

```bash
python -m unittest tests.test_autonomous_planning -v
```


## Autonomous execution, parallel scheduling and recovery (Milestone 9)

Layer 1 now provides `AutonomousPlanExecutor` to execute a resolved DAG in parallel-ready batches, enforce dependency completion, and invoke every resource through the Layer 3 Invocation Gateway. Retries require both an explicitly retryable gateway result and an idempotent operation declaration. Bounded replanning can respond to failed steps or inadequate goal evaluation and reuses completed outputs only when the step definition and constructed input are unchanged. No automatic rollback or compensation is claimed; those require domain-specific mechanisms.

See [Milestone 9](docs/UNH-AGI-Autonomous-Execution-Parallel-Scheduling-Recovery-Milestone-9.md) and [autonomous execution tests](tests/test_autonomous_execution.py).

Run the focused tests with:

```bash
python -m unittest tests.test_autonomous_execution -v
```

## Autonomous learning and experience memory (Milestone 10)

Layer 1 can record compact run metadata and outcomes in thread-safe SQLite experience memory, compare observed strategy success rates, and create human-reviewable controlled-trial proposals. Raw prompts, inputs, outputs, credentials and artifacts are not persisted. Proposals do not automatically change policies or planner behavior.

See [Milestone 10](docs/UNH-AGI-Autonomous-Learning-Experience-Memory-Strategic-Self-Improvement-Milestone-10.md) and [learning tests](tests/test_experience_memory.py).

## Knowledge acquisition, semantic retrieval and cross-domain transfer (Milestone 11)

Caller-supplied knowledge is provenance-tracked and quarantined pending review. Approved knowledge and compact experience metadata can be retrieved using explainable lexical token overlap. Cross-domain strategy candidates require sufficient source evidence and shared task tags, then require target-domain validation. This is not neural semantic understanding or automatic policy transfer.

See [Milestone 11](docs/UNH-AGI-Autonomous-Knowledge-Acquisition-Semantic-Retrieval-Cross-Domain-Transfer-Milestone-11.md) and [Milestone 11 tests](tests/test_milestone_11_learning.py).

## Autonomous reasoning and scientific discovery (Milestone 12)

The `ScientificDiscoveryWorkbench` analyzes recorded strategy outcomes to propose explicitly unvalidated hypotheses, creates persisted experiment protocols with control/treatment conditions and predeclared metrics, requires human review before accepting results, and records aggregate outcome differences. It does not run experiments or claim statistical significance or causality.

See [Milestone 12 implementation notes](docs/UNH-AGI-Autonomous-Reasoning-Hypothesis-Generation-Experiment-Design-Scientific-Discovery-Milestone-12.md) and [Milestone 12 tests](tests/test_milestone_12_scientific_discovery.py).

Run the focused tests with:

```bash
python -m unittest tests.test_milestone_12_scientific_discovery -v
```

Tests are committed but have not been executed in this environment.


## Meta-reasoning and cognitive architecture (Milestone 13)

Layer 1 now includes a bounded meta-cognitive review layer. `CognitiveArchitecture` evaluates plan-graph integrity, execution trace reliability, goal-evaluation evidence and replanning overhead; it produces transparent heuristic diagnostics and recommendations. Optional injected collaborators connect experience/knowledge retrieval, strategic learning analysis and scientific hypothesis generation. The SQLite journal stores fingerprints and compact diagnostics rather than raw task payloads. Reflection is bounded and advisory: it does not modify plans, policies, code, permissions, model weights or resource manifests.

See [Milestone 13 implementation notes](docs/UNH-AGI-Autonomous-Meta-Reasoning-Cognitive-Architecture-Self-Evaluation-Milestone-13.md) and [Milestone 13 tests](tests/test_milestone_13_metacognition.py).

Run the focused tests with:

```bash
python -m unittest tests.test_milestone_13_metacognition -v
```

Tests are committed but have not been executed in this environment.

## Development priority: operational integration before further intelligence expansion

The immediate development priority is to make the existing prototype operate as one integrated, reproducible system. Milestone 14 (autonomous cognitive strategy selection and benchmark-driven optimization) is deferred, not cancelled. No additional intelligence milestone should displace the operational work unless a concrete need emerges from integration and evaluation.

The next phase is an operational integration and verification effort:

1. Audit and connect the existing Layer 1 Intelligence Hub, Layer 2 resource/notation registry and validation, and Layer 3 Invocation Gateway and implementation components.
2. Verify the complete task lifecycle: intake, decomposition, dependency planning, capability discovery, resource validation, authorization, invocation, execution/recovery, goal-level evaluation, and result delivery.
3. Establish a baseline by running the existing test suite; classify environment/setup failures separately from code defects, repair regressions, and add integration/end-to-end tests.
4. Produce reproducible end-to-end demonstrations for Calligraphy and the existing cross-domain workflow, then probe the limits with an unfamiliar task.
5. Document installation, configuration, startup, example runs, expected outputs, and troubleshooting.

Layer 2 validation and Layer 3 fail-closed authorization remain mandatory. Test results must only be reported as passing after actual successful execution. The stable release baseline remains v0.6.1; continue on `dev-0.6` and do not create a release, pull request, merge, or version bump without explicit direction.

**Guiding principle:** make the existing UNH-AGI work first; verify it end to end; improve intelligence only after operational foundations are demonstrated.
