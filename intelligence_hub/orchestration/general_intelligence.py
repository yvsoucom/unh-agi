# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""Capability-driven task orchestration with dependency-graph planning."""
from __future__ import annotations
from typing import Any, Iterable
from intelligence_hub.orchestration.dependency_graph import DependencyGraph, DependencyGraphError

class TaskAdapterError(ValueError):
    """A domain adapter could not interpret or evaluate a task."""

class TaskPlanningError(ValueError):
    """A task cannot be planned with the currently registered resources."""

class GeneralIntelligenceHub:
    """Layer 1 DAG planner, Layer 2 resolver, and Layer 3 gateway orchestrator."""
    def __init__(self, registry, gateway, adapters: Iterable[Any] = ()):
        self.registry, self.gateway = registry, gateway
        self.adapters = list(adapters)
        self.history = []

    def register_adapter(self, adapter):
        required = ("can_handle", "interpret", "plan", "build_input", "accept_output", "evaluate")
        missing = [n for n in required if not callable(getattr(adapter, n, None))]
        if missing:
            raise TaskAdapterError("Adapter is missing methods: " + ", ".join(missing))
        self.adapters.append(adapter)

    def understand(self, user_input):
        candidates = [a for a in self.adapters if a.can_handle(user_input)]
        if not candidates:
            raise TaskAdapterError("No registered task adapter can interpret this request")
        if len(candidates) > 1:
            raise TaskAdapterError("Task is ambiguous across multiple domain adapters")
        task = candidates[0].interpret(user_input)
        if not isinstance(task, dict):
            raise TaskAdapterError("Adapter must return a task model object")
        return candidates[0], task

    def _resolve_step(self, step, task):
        capability = step.get("required_capability")
        if not isinstance(capability, str) or not capability:
            raise TaskPlanningError("Every plan step needs one required_capability")
        query = {
            "required_capabilities": [capability],
            "domain_ids": ([step["domain_id"]] if step.get("domain_id") else
                           ([task["domain_id"]] if task.get("domain_id") else [])),
            "notation_constraints": step.get("notation_constraints", []),
            "constraints": {
                "allowed_statuses": step.get("allowed_statuses", ["published"]),
                "required_validation_status": step.get("required_validation_status", "passed"),
                "exclude_resource_ids": step.get("exclude_resource_ids", []),
            },
        }
        candidates = self.registry.search(query)
        op_id = step.get("operation")
        candidates = [m for m in candidates if any(
            op.get("operation_id") == op_id for op in m.get("operations", [])
        )]
        if not candidates:
            raise TaskPlanningError(
                f"No eligible provider for capability {capability!r} and operation {op_id!r}"
            )
        candidates.sort(key=lambda m: (m["resource_id"], m["version"]))
        chosen = candidates[0]
        operation = next(o for o in chosen["operations"] if o["operation_id"] == op_id)
        if step.get("input_schema") and operation.get("input_schema") != step["input_schema"]:
            raise TaskPlanningError(f"Input schema mismatch for {chosen['resource_id']}")
        if step.get("output_schema") and operation.get("output_schema") != step["output_schema"]:
            raise TaskPlanningError(f"Output schema mismatch for {chosen['resource_id']}")
        return {
            "step_id": step["step_id"], "depends_on": list(step.get("depends_on", [])),
            "required_capability": capability, "resource_id": chosen["resource_id"],
            "resource_version": chosen["version"], "operation": op_id,
            "input_schema": operation.get("input_schema"),
            "output_schema": operation.get("output_schema"),
            "selection_reason": {
                "capability_match": capability,
                "domain_match": step.get("domain_id", task.get("domain_id")),
                "lifecycle_status": chosen["lifecycle_status"],
                "validation_status": chosen.get("validation", {}).get("status"),
                "candidate_count": len(candidates),
                "selection_policy": "deterministic resource_id/version ordering",
            },
        }

    def plan(self, adapter, task):
        declared = adapter.plan(task)
        try:
            graph = DependencyGraph(declared)
        except DependencyGraphError as exc:
            raise TaskPlanningError(str(exc)) from exc
        self._last_declared_steps = graph.by_id
        self._last_plan_graph = graph.describe()
        resolved = {
            sid: self._resolve_step(graph.by_id[sid], task)
            for sid in graph.schedule.ordered_step_ids
        }
        return [resolved[sid] for sid in graph.schedule.ordered_step_ids]

    def run(self, user_input, *, principal, dry_run=False):
        adapter, task = self.understand(user_input)
        plan = self.plan(adapter, task)
        graph_info = self._last_plan_graph
        if dry_run:
            return {"success": True, "status": "planned", "task": task, "plan": plan,
                    "dependency_graph": graph_info, "executed": False}
        outputs, trace = {}, []
        for step in plan:
            declared = self._last_declared_steps[step["step_id"]]
            unmet = set(step["depends_on"]) - outputs.keys()
            if unmet:
                raise TaskPlanningError(
                    f"Unmet dependencies for {step['step_id']}: {sorted(unmet)}"
                )
            payload = adapter.build_input(declared, task, outputs)
            response = self.gateway.invoke({
                "protocol_version": "1.0",
                "request_id": f"{task.get('task_id', 'task')}-{step['step_id']}",
                "resource_id": step["resource_id"],
                "resource_version_constraint": step["resource_version"],
                "operation": step["operation"],
                "input_schema": step.get("input_schema"),
                "expected_output_schema": step.get("output_schema"),
                "input": payload,
            }, principal=principal)
            if response.get("status") != "succeeded":
                result = {"success": False, "status": response.get("status", "failed"),
                          "failed_step": step["step_id"], "error": response.get("error"),
                          "plan": plan, "dependency_graph": graph_info, "trace": trace}
                self.history.append(result)
                return result
            output = response.get("output")
            outputs[step["step_id"]] = output
            adapter.accept_output(declared, output, outputs)
            trace.append({"step_id": step["step_id"], "resource_id": step["resource_id"],
                          "resource_version": step["resource_version"],
                          "operation": step["operation"], "status": "succeeded"})
        evaluation = adapter.evaluate(task, outputs)
        success = evaluation.get("passed") is True
        result = {"success": success, "status": "succeeded" if success else "evaluation_failed",
                  "task": task, "plan": plan, "dependency_graph": graph_info,
                  "outputs": outputs, "trace": trace, "evaluation": evaluation}
        self.history.append(result)
        return result
