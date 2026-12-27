<!--
Copyright (c) 2026 Lican Huang
<!--
SPDX-License-Identifier: MIT
See the LICENSE file in the project root for the full license text.
-->

# Milestone 7 — General Task Decomposition and Dependency-Graph Planner

**Status:** Implemented as a deterministic planning increment; runtime execution remains sequential.  
**Layer:** 1 — General Intelligence Hub.

## Objective

Replace the flat ordered-plan assumption with a validated dependency graph. The planner identifies prerequisite relationships, deterministic topological order, and groups of simultaneously ready tasks.

## Design

- Adapters interpret domain-specific requests and propose declarative subtask nodes; they do not select concrete resource IDs.
- Layer 1 validates unique node IDs, dependency references, duplicate/self-dependencies, and acyclicity.
- Layer 1 resolves each node's capability to an eligible Layer 2 resource.
- The planner exposes a sequential strategy and dependency batches showing parallel-ready work.
- Legacy adapters omitting all dependency declarations retain sequential behavior through implicit predecessor dependencies.
- In an explicitly declared graph, omitted dependency lists represent root nodes.
- The executor remains sequential. Parallel-ready batches are planning information, not concurrent dispatch.

## Cross-domain reference graph

The Calligraphy + Music adapter declares: knowledge → compose → validate. Both render and music depend on validation (music also declares its source/score prerequisites). After validation, render and music are ready together. The planner exposes them in one batch; the executor currently runs them sequentially.

## Safety and compatibility

Each node still goes through Layer 2 capability resolution and Layer 3 Invocation Gateway enforcement. The planner does not bypass authorization, lifecycle checks, validation requirements, or gateway policy. Dependency satisfaction is checked before invocation.

## Research boundary and future work

Adapters still propose candidate subtask descriptions. This milestone generalizes decomposition representation and scheduling, but does not yet autonomously invent arbitrary workflows for unfamiliar tasks. Semantic decomposition, learned capability matching, safe concurrent dispatch, cost/resource-aware optimization, replanning, retry/recovery, and autonomous subtask generation remain future work.

## Tests

Committed tests cover sequential compatibility, parallel-ready groups, missing dependencies, duplicate IDs, and cycle rejection. They have not been executed as part of this milestone.
