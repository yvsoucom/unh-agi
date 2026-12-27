# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""Autonomous semantic decomposition and adaptive planning primitives.
Copyright (c) 2026 Lican Huang. MIT License; see LICENSE.
"""
from __future__ import annotations
from copy import deepcopy
from typing import Any, Callable
from intelligence_hub.orchestration.dependency_graph import DependencyGraph, DependencyGraphError

class AutonomousPlanningError(ValueError):
    """A semantic decomposition or adaptive plan is invalid."""

class AutonomousTaskPlanner:
    """Validate semantic proposals, resolve Layer 2 capabilities, and replan.

    The injected decomposer returns {"steps": [...], "goal_checks": [...]}.
    Each step declares intent, capability, operation, dependencies and optional
    domain/schema/notation constraints. It must not choose concrete resource IDs.
    """
    def __init__(self, registry, decomposer: Callable[[dict[str, Any]], dict[str, Any]], *, max_replans=2):
        if not callable(decomposer):
            raise TypeError("decomposer must be callable")
        if max_replans < 0:
            raise ValueError("max_replans cannot be negative")
        self.registry, self.decomposer, self.max_replans = registry, decomposer, max_replans

    def _resolve(self, step, goal, excluded):
        capability, operation_id = step.get("required_capability"), step.get("operation")
        if not isinstance(capability, str) or not capability:
            raise AutonomousPlanningError(f"{step.get('step_id')}: required_capability is required")
        if not isinstance(operation_id, str) or not operation_id:
            raise AutonomousPlanningError(f"{step.get('step_id')}: operation is required")
        constraints = dict(step.get("constraints") or {})
        constraints["exclude_resource_ids"] = sorted(set(constraints.get("exclude_resource_ids", [])) | set(excluded))
        constraints["allowed_statuses"] = ["published"]
        constraints["required_validation_status"] = "passed"
        candidates = self.registry.search({
            "required_capabilities": [capability],
            "domain_ids": ([step["domain_id"]] if step.get("domain_id") else goal.get("domain_ids", [])),
            "notation_constraints": step.get("notation_constraints", []), "constraints": constraints,
        })
        candidates = [m for m in candidates if any(op.get("operation_id") == operation_id for op in m.get("operations", []))]
        if not candidates:
            raise AutonomousPlanningError(f"No eligible provider for {capability!r}/{operation_id!r}")
        candidates.sort(key=lambda m: (float(m.get("planning", {}).get("cost", 1.0)),
                                       -float(m.get("planning", {}).get("quality", 0.5)),
                                       m["resource_id"], m["version"]))
        manifest = candidates[0]
        operation = next(op for op in manifest["operations"] if op.get("operation_id") == operation_id)
        if step.get("input_schema") and operation.get("input_schema") != step["input_schema"]:
            raise AutonomousPlanningError(f"Input schema mismatch for {step['step_id']}")
        if step.get("output_schema") and operation.get("output_schema") != step["output_schema"]:
            raise AutonomousPlanningError(f"Output schema mismatch for {step['step_id']}")
        return {
            **{k: deepcopy(v) for k, v in step.items() if k not in {"resource_id", "resource_version"}},
            "resource_id": manifest["resource_id"], "resource_version": manifest["version"],
            "input_schema": operation.get("input_schema"), "output_schema": operation.get("output_schema"),
            "idempotent": operation.get("idempotent") is True,
            "side_effect_class": operation.get("side_effect_class", "unknown"),
            "provider_candidates": len(candidates),
            "selection_reason": {"capability": capability, "operation": operation_id,
                "domain": step.get("domain_id", goal.get("domain_ids")), "candidate_count": len(candidates),
                "policy": "declared cost, declared quality, stable resource/version tie-break",
                "metadata_is_empirical": False},
        }

    def plan(self, goal: dict[str, Any], *, excluded_resources=None):
        if not isinstance(goal, dict) or not goal:
            raise AutonomousPlanningError("goal must be a non-empty object")
        proposal = self.decomposer(deepcopy(goal))
        if not isinstance(proposal, dict) or not isinstance(proposal.get("steps"), list):
            raise AutonomousPlanningError("decomposer must return an object containing a steps array")
        steps = proposal["steps"]
        for step in steps:
            if not isinstance(step, dict):
                raise AutonomousPlanningError("each decomposed step must be an object")
            if "resource_id" in step or "resource_version" in step:
                raise AutonomousPlanningError("decomposer must declare capabilities, not provider IDs")
            if not isinstance(step.get("intent"), str) or not step["intent"].strip():
                raise AutonomousPlanningError(f"{step.get('step_id')}: a human-readable intent is required")
        try:
            graph = DependencyGraph(steps)
        except DependencyGraphError as exc:
            raise AutonomousPlanningError(str(exc)) from exc
        excluded = set(excluded_resources or [])
        resolved = {sid: self._resolve(graph.by_id[sid], goal, excluded) for sid in graph.schedule.ordered_step_ids}
        return {"goal": deepcopy(goal), "steps": [resolved[sid] for sid in graph.schedule.ordered_step_ids],
            "dependency_graph": graph.describe(), "goal_checks": deepcopy(proposal.get("goal_checks", [])),
            "decomposition_source": getattr(self.decomposer, "__name__", type(self.decomposer).__name__)}

    def replan(self, goal, previous_plan, feedback, *, attempt=1):
        if attempt > self.max_replans:
            raise AutonomousPlanningError("adaptive replan limit reached")
        excluded = {s.get("resource_id") for s in previous_plan.get("steps", [])
                    if s.get("step_id") == feedback.get("failed_step") and s.get("resource_id")}
        revised_goal = {**deepcopy(goal), "_planning_feedback": {
            "attempt": attempt, "failed_step": feedback.get("failed_step"),
            "failure_reason": str(feedback.get("reason", "inadequate result"))[:1000],
            "previous_steps": [{k: s.get(k) for k in ("step_id", "intent", "required_capability", "operation", "depends_on")}
                               for s in previous_plan.get("steps", [])],
            "instruction": "Revise decomposition or dependencies to address failure; do not repeat excluded providers."}}
        return self.plan(revised_goal, excluded_resources=excluded)

__all__ = ["AutonomousTaskPlanner", "AutonomousPlanningError"]
