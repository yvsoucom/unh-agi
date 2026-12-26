"""Capability-driven, domain-independent task orchestration for UNH-AGI.

Domain adapters interpret tasks and describe declarative steps. The hub discovers
providers from Layer 2 and invokes them only through the policy-enforcing gateway.
"""
from __future__ import annotations

from typing import Any, Iterable


class TaskAdapterError(ValueError):
    """A domain adapter could not interpret or evaluate a task."""


class TaskPlanningError(ValueError):
    """A task cannot be planned with the currently registered resources."""


class GeneralIntelligenceHub:
    """A small domain-independent orchestration core.

    An adapter implements:
      - can_handle(user_input) -> bool
      - interpret(user_input) -> task model
      - plan(task_model) -> ordered declarative step dictionaries
      - build_input(step, task_model, outputs) -> JSON-compatible input
      - accept_output(step, output, outputs) -> None
      - evaluate(task_model, outputs) -> evaluation dictionary

    The adapter does not choose concrete resource IDs. Those are resolved here
    from Layer 2 for each required capability.
    """

    def __init__(self, registry, gateway, adapters: Iterable[Any] = ()):
        self.registry = registry
        self.gateway = gateway
        self.adapters = list(adapters)
        self.history: list[dict[str, Any]] = []

    def register_adapter(self, adapter: Any) -> None:
        required = ("can_handle", "interpret", "plan", "build_input",
                    "accept_output", "evaluate")
        missing = [name for name in required if not callable(getattr(adapter, name, None))]
        if missing:
            raise TaskAdapterError("Adapter is missing methods: " + ", ".join(missing))
        self.adapters.append(adapter)

    def understand(self, user_input: Any) -> tuple[Any, Any]:
        candidates = [a for a in self.adapters if a.can_handle(user_input)]
        if not candidates:
            raise TaskAdapterError("No registered task adapter can interpret this request")
        if len(candidates) > 1:
            raise TaskAdapterError("Task is ambiguous across multiple domain adapters")
        adapter = candidates[0]
        task = adapter.interpret(user_input)
        if not isinstance(task, dict):
            raise TaskAdapterError("Adapter must return a task model object")
        return adapter, task

    def _resolve_step(self, step: dict[str, Any], task: dict[str, Any]) -> dict[str, Any]:
        capability = step.get("required_capability")
        if not isinstance(capability, str) or not capability:
            raise TaskPlanningError("Every plan step needs one required_capability")
        query = {
            "required_capabilities": [capability],
            "domain_ids": ([step["domain_id"]] if step.get("domain_id") else ([task["domain_id"]] if task.get("domain_id") else [])),
            "notation_constraints": step.get("notation_constraints", []),
            "constraints": {
                "allowed_statuses": step.get("allowed_statuses", ["published"]),
                "required_validation_status": step.get("required_validation_status", "passed"),
                "exclude_resource_ids": step.get("exclude_resource_ids", []),
            },
        }
        candidates = self.registry.search(query)
        operation_id = step.get("operation")
        candidates = [m for m in candidates if any(
            op.get("operation_id") == operation_id for op in m.get("operations", [])
        )]
        if not candidates:
            raise TaskPlanningError(
                f"No eligible provider for capability {capability!r} and operation {operation_id!r}"
            )
        # Deterministic, explainable baseline selection. More advanced ranking can
        # be injected later without changing the task-adapter contract.
        candidates.sort(key=lambda m: (m["resource_id"], m["version"]))
        chosen = candidates[0]
        operation = next(o for o in chosen["operations"] if o["operation_id"] == operation_id)
        if step.get("input_schema") and operation.get("input_schema") != step["input_schema"]:
            raise TaskPlanningError(f"Input schema mismatch for {chosen['resource_id']}")
        if step.get("output_schema") and operation.get("output_schema") != step["output_schema"]:
            raise TaskPlanningError(f"Output schema mismatch for {chosen['resource_id']}")
        return {
            "step_id": step.get("step_id", capability),
            "required_capability": capability,
            "resource_id": chosen["resource_id"],
            "resource_version": chosen["version"],
            "operation": operation_id,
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

    def plan(self, adapter: Any, task: dict[str, Any]) -> list[dict[str, Any]]:
        steps = adapter.plan(task)
        if not isinstance(steps, list) or not steps:
            raise TaskPlanningError("Adapter must provide a non-empty ordered plan")
        resolved = []
        seen = set()
        for step in steps:
            if not isinstance(step, dict):
                raise TaskPlanningError("Plan steps must be objects")
            resolved_step = self._resolve_step(step, task)
            if resolved_step["step_id"] in seen:
                raise TaskPlanningError("Plan step IDs must be unique")
            seen.add(resolved_step["step_id"])
            resolved.append(resolved_step)
        return resolved

    def run(self, user_input: Any, *, principal: dict[str, Any], dry_run: bool = False) -> dict[str, Any]:
        adapter, task = self.understand(user_input)
        plan = self.plan(adapter, task)
        if dry_run:
            return {"success": True, "status": "planned", "task": task, "plan": plan,
                    "executed": False}
        outputs: dict[str, Any] = {}
        trace = []
        for step in plan:
            declared_step = next(s for s in adapter.plan(task)
                                 if s.get("step_id", s.get("required_capability")) == step["step_id"])
            payload = adapter.build_input(declared_step, task, outputs)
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
                          "plan": plan, "trace": trace}
                self.history.append(result)
                return result
            output = response.get("output")
            outputs[step["step_id"]] = output
            adapter.accept_output(declared_step, output, outputs)
            trace.append({"step_id": step["step_id"], "resource_id": step["resource_id"],
                          "resource_version": step["resource_version"],
                          "operation": step["operation"], "status": "succeeded"})
        evaluation = adapter.evaluate(task, outputs)
        success = evaluation.get("passed") is True
        result = {"success": success, "status": "succeeded" if success else "evaluation_failed",
                  "task": task, "plan": plan, "outputs": outputs,
                  "trace": trace, "evaluation": evaluation}
        self.history.append(result)
        return result
