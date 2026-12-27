<!--
Copyright (c) 2026 Lican Huang
SPDX-License-Identifier: MIT
See the LICENSE file in the project root for the full license text.
-->

# Milestone 9 — Autonomous Execution, Parallel Scheduling and Self-Correcting Recovery

**Status:** Initial execution and recovery subsystem implemented; tests committed but not executed in this environment.  
**Layer:** Layer 1 orchestration with mandatory Layer 3 gateway dispatch.

## Objectives

Advance the Milestone 8 resolved-plan output into controlled execution. Execute independent dependency-ready steps concurrently, enforce upstream completion, retry only explicitly safe operations, evaluate outcomes, and request bounded replanning after failures or inadequate results.

## Components

- `intelligence_hub/execution/autonomous_executor.py`: dependency-aware scheduler, bounded retries, evaluation feedback, recovery loop and completed-output reuse.
- `intelligence_hub/execution/__init__.py`: public exports.
- `intelligence_hub/planning/autonomous_planner.py`: resolved steps now carry operation idempotency and side-effect metadata from the Layer 2 manifest; resource eligibility is fixed to published and validated resources.
- `universal_notation_hub/registry/resource_registry.py`: SQLite access is serialized with a re-entrant lock on a thread-shareable connection so parallel gateway requests can safely resolve manifests.
- `tests/test_resource_registry.py`: concurrent registry read coverage.
- `tests/test_autonomous_execution.py`: concurrency, dependency ordering, safe retries, completed-step reuse and replan-limit tests.

## Execution model

1. Validate the resolved step list as a DAG using the shared `DependencyGraph`.
2. Build inputs for each ready batch from outputs of completed dependencies.
3. Run independent steps concurrently with a configurable worker limit.
4. Dispatch every invocation through the existing Layer 3 Invocation Gateway. The gateway remains responsible for authorization, publication/validation status, schema identifiers and transport policy.
5. Retry only when the gateway explicitly marks a failure retryable and the manifest declares the operation idempotent. Non-idempotent operations are never automatically retried.
6. Stop downstream scheduling when a required step fails. Return the partial outputs, failed step, error and execution trace.
7. If a replanner is supplied, pass bounded failure/evaluation feedback and the previous plan. Reuse completed outputs only when both the resolved step specification and its constructed input fingerprint are unchanged.
8. Evaluate the completed goal. An inadequate evaluation can trigger the same bounded replanning loop.

## API

`AutonomousPlanExecutor(gateway, max_workers=4, max_retries=1, max_replans=2)`

`execute(plan, goal, principal=..., build_input=..., evaluate=..., replanner=...)`

- `build_input(step, goal, outputs)` constructs the operation payload.
- `evaluate(goal, outputs)` returns a result with `passed`.
- `replanner(goal, previous_plan, feedback, attempt)` returns a newly resolved plan; it can delegate to `AutonomousTaskPlanner.replan`.

## Safety boundaries and limitations

- The executor never calls resource handlers directly; all dispatch uses the gateway.
- Parallelism is limited by `max_workers`; resource-specific concurrency quotas and global rate limiting are not yet implemented.
- Retries require both a retryable gateway response and an explicit idempotency declaration. There is no automatic retry of uncertain side effects.
- Completed outputs are reused only after deterministic input/step fingerprint comparison. This is in-memory reuse for one execute call, not durable checkpointing.
- No automatic rollback or compensation is claimed. Side-effecting tasks require domain-specific compensation design before safe recovery can be promised.
- Concurrent siblings already dispatched in a failing batch are allowed to finish; downstream batches are not scheduled after failure.
- Replanning requires a caller-supplied replanner. It is not an implicit LLM call.
- This is a controlled execution framework, not autonomous AGI or a guarantee of successful recovery.

## Tests

Run:

```bash
python -m unittest tests.test_autonomous_execution -v
python -m unittest discover -s tests -v
```

Test files have been added, but execution results must be obtained from a Python environment or CI run before claiming they pass.
