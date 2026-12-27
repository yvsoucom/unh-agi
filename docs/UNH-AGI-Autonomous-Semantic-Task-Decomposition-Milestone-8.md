<!--
Copyright (c) 2026 Lican Huang
<!--
SPDX-License-Identifier: MIT
See the LICENSE file in the project root for the full license text.
-->

# Milestone 8 — Autonomous Semantic Task Decomposition and Adaptive Planning

**Status:** Initial planning subsystem implemented; semantic inference is provider-injected and execution integration remains a follow-on.  
**Layer:** 1 — General Intelligence Hub.

## Objective

Move from adapter-authored domain plans toward goal-driven decomposition. Layer 1 should infer candidate subtasks, identify capability requirements, construct a dependency graph, resolve eligible Layer 2 providers, and revise the graph when observed execution or evaluation feedback is inadequate.

## Architecture

1. **Goal contract:** the caller supplies a goal, optional domain scope, constraints, and success criteria.
2. **Semantic decomposition provider:** an injected model/provider proposes human-readable subtask intents, capability IDs, operation IDs, dependencies, input/output schema constraints, and optional notation/domain constraints. The provider does not select resource IDs and does not execute code.
3. **Graph validation:** the existing dependency graph validates unique IDs, dependencies, cycles, and deterministic ready batches.
4. **Capability resolution:** Layer 1 resolves each capability/operation against published, validated Layer 2 manifests. The decomposer's resource IDs/versions are rejected. Provider ranking uses declared cost/quality metadata when present, then stable IDs; declared values are not assumed empirically calibrated.
5. **Adaptive replanning:** failure or inadequate evaluation feedback is supplied to the semantic provider with the previous plan. The planner excludes the failed provider during resolution, validates the revised graph, and enforces a bounded replan count.
6. **Execution boundary:** this increment returns a resolved plan. Invocation still belongs to the existing Layer 3 gateway; this class does not bypass authorization or invoke providers.

## API

`AutonomousTaskPlanner(registry, decomposer, max_replans=2)`

- `plan(goal)` returns the resolved steps, dependency graph, goal checks, and decomposition source.
- `replan(goal, previous_plan, feedback, attempt=1)` requests a revised decomposition and excludes the provider associated with the failed step.
- The decomposer contract is an object with a `steps` array and optional `goal_checks`. Each step includes `step_id`, `intent`, `required_capability`, `operation`, and `depends_on`.

## Example semantic graph

For a goal to create a calligraphy artifact with symbolic accompaniment:

```text
lookup source text
       |
compose structured score
       |
validate score
      / \
render  compose symbolic music
```

The two terminal tasks can be scheduled in the same dependency batch. This is a planning result, not a claim of parallel execution.

## Safety and reliability

- Semantic proposals are untrusted data and are structurally validated.
- Concrete provider selection remains a Layer 1/Layer 2 responsibility.
- Every actual invocation must continue through the Layer 3 gateway and its authorization policy.
- Replanning is bounded; failed providers are excluded for the failed step.
- A semantic provider cannot override permissions, lifecycle state, validation status, or gateway policy.
- Resource cost/quality metadata is treated as declared heuristic input, not measured truth.

## Research boundaries

This is an extensible planning interface, not a built-in foundation model and not evidence of general semantic understanding. Quality depends on the injected decomposer and its grounding in capability descriptions. The current planner resolves provider alternatives but does not itself execute a revised plan, perform rollback/compensation, or guarantee that a revised strategy succeeds. Capability ontology discovery, empirical provider calibration, parallel dispatch, persistent planning memory, and end-to-end unfamiliar-task benchmarks remain future work.

## Tests

`tests/test_autonomous_planning.py` covers semantic plan intake, capability resolution, graph validation, rejection of model-selected resource IDs, and feedback-driven replan requests. Test execution status must be reported separately from test creation.
