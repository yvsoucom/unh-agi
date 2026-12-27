# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""Dependency graph planning primitives for Layer 1."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Iterable

class DependencyGraphError(ValueError):
    """A task dependency graph is malformed or cyclic."""

@dataclass(frozen=True)
class PlanSchedule:
    ordered_step_ids: tuple[str, ...]
    batches: tuple[tuple[str, ...], ...]

class DependencyGraph:
    """Validate a task DAG and expose deterministic planning strategies."""
    def __init__(self, steps: Iterable[dict[str, Any]]):
        self.steps = list(steps)
        if not self.steps:
            raise DependencyGraphError("A plan graph must contain at least one step")
        self.by_id = {}
        for step in self.steps:
            if not isinstance(step, dict):
                raise DependencyGraphError("Plan steps must be objects")
            sid = step.get("step_id")
            if not isinstance(sid, str) or not sid:
                raise DependencyGraphError("Every step needs a non-empty step_id")
            if sid in self.by_id:
                raise DependencyGraphError(f"Duplicate plan step ID: {sid}")
            self.by_id[sid] = step
        explicit = any("depends_on" in s for s in self.steps)
        self.dependencies = {}
        previous = None
        for step in self.steps:
            sid = step["step_id"]
            raw = step.get("depends_on")
            if raw is None and not explicit:
                deps = [] if previous is None else [previous]
            elif raw is None:
                deps = []
            else:
                if not isinstance(raw, list) or any(not isinstance(x, str) or not x for x in raw):
                    raise DependencyGraphError(f"depends_on for {sid} must be a list of step IDs")
                deps = raw
            if len(deps) != len(set(deps)):
                raise DependencyGraphError(f"Duplicate dependency declared for {sid}")
            if sid in deps:
                raise DependencyGraphError(f"Step {sid} cannot depend on itself")
            missing = sorted(set(deps) - self.by_id.keys())
            if missing:
                raise DependencyGraphError(f"Step {sid} depends on unknown steps: {missing}")
            self.dependencies[sid] = set(deps)
            previous = sid
        self.schedule = self._schedule()

    def _schedule(self):
        completed, batches = set(), []
        while len(completed) < len(self.by_id):
            ready = tuple(sorted(
                step["step_id"] for step in self.steps
                for sid in [step["step_id"]]
                if sid not in completed and self.dependencies[sid] <= completed
            ))
            if not ready:
                raise DependencyGraphError(
                    f"Dependency cycle detected among steps: {sorted(set(self.by_id) - completed)}"
                )
            batches.append(ready)
            completed.update(ready)
        return PlanSchedule(
            tuple(sid for batch in batches for sid in batch), tuple(batches)
        )

    def describe(self):
        return {
            "nodes": [{"step_id": sid, "depends_on": sorted(self.dependencies[sid])}
                      for sid in sorted(self.by_id)],
            "parallel_ready_batches": [list(b) for b in self.schedule.batches],
            "strategies": {
                "sequential": list(self.schedule.ordered_step_ids),
                "dependency_batches": [list(b) for b in self.schedule.batches],
            },
            "selected_strategy": "sequential",
            "parallel_execution_enabled": False,
        }
