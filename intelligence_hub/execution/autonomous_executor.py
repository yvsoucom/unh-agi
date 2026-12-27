# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""Dependency-aware parallel execution and bounded self-correcting recovery.

All resource calls are dispatched through the Layer 3 Invocation Gateway.
Copyright (c) 2026 Lican Huang. MIT License; see LICENSE.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from copy import deepcopy
import hashlib
import json
from typing import Any, Callable

from intelligence_hub.orchestration.dependency_graph import DependencyGraph, DependencyGraphError


class ExecutionError(RuntimeError):
    """The execution plan could not be safely completed."""


def _fingerprint(value: Any) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


class AutonomousPlanExecutor:
    """Execute DAG batches concurrently, retry safe operations, and replan.

    build_input(step, goal, outputs) must be a pure input-construction callback.
    evaluate(goal, outputs) returns {"passed": bool, ...}. An optional
    replanner(goal, plan, feedback, attempt) returns a newly resolved plan.
    """

    def __init__(self, gateway, *, max_workers: int = 4, max_retries: int = 1,
                 max_replans: int = 2, experience_memory=None):
        if max_workers < 1 or max_retries < 0 or max_replans < 0:
            raise ValueError("worker count must be positive; retry limits cannot be negative")
        self.gateway = gateway
        self.max_workers = max_workers
        self.max_retries = max_retries
        self.max_replans = max_replans
        self.experience_memory = experience_memory

    def _finish(self, goal, plan, result):
        """Persist compact outcome evidence without allowing learning to block execution."""
        if self.experience_memory is not None:
            try:
                self.experience_memory.record(goal, plan, result)
                result["learning_recorded"] = True
            except Exception as exc:
                result["learning_recorded"] = False
                result["learning_error"] = str(exc)[:300]
        return result

    def _invoke_step(self, step, payload, principal):
        request = {
            "protocol_version": "1.0",
            "request_id": f"unh-agi-{step['step_id']}",
            "resource_id": step["resource_id"],
            "resource_version_constraint": step["resource_version"],
            "operation": step["operation"],
            "input_schema": step.get("input_schema"),
            "expected_output_schema": step.get("output_schema"),
            "input": payload,
        }
        attempts = 0
        while True:
            response = self.gateway.invoke(request, principal=principal)
            if response.get("status") == "succeeded":
                return response.get("output"), attempts
            error = response.get("error") or {}
            retryable = error.get("retryable") is True
            idempotent = step.get("idempotent") is True
            if not (retryable and idempotent and attempts < self.max_retries):
                return None, attempts, {
                    "status": response.get("status", "failed"),
                    "error": deepcopy(error),
                    "retry_suppressed": bool(retryable and not idempotent),
                }
            attempts += 1

    def execute(self, plan: dict[str, Any], goal: dict[str, Any], *, principal: dict[str, Any],
                build_input: Callable, evaluate: Callable | None = None,
                replanner: Callable | None = None):
        if not isinstance(plan, dict) or not isinstance(plan.get("steps"), list):
            raise ExecutionError("plan must contain a steps array")
        current_plan = deepcopy(plan)
        completed_cache = {}
        all_trace = []
        replans = 0

        while True:
            try:
                graph = DependencyGraph(current_plan["steps"])
            except DependencyGraphError as exc:
                raise ExecutionError(str(exc)) from exc
            step_by_id = graph.by_id
            outputs = {}
            failed = None
            for batch in graph.schedule.batches:
                ready = []
                payloads = {}
                for sid in batch:
                    step = step_by_id[sid]
                    if not set(step.get("depends_on", [])) <= outputs.keys():
                        failed = {"failed_step": sid, "reason": "dependency output unavailable",
                                  "status": "blocked"}
                        break
                    payload = build_input(deepcopy(step), deepcopy(goal), deepcopy(outputs))
                    payloads[sid] = payload
                    cache_key = _fingerprint({
                        "step": {k: v for k, v in step.items() if k != "selection_reason"},
                        "input": payload,
                    })
                    cached = completed_cache.get(sid)
                    if cached and cached["fingerprint"] == cache_key:
                        outputs[sid] = deepcopy(cached["output"])
                        all_trace.append({"step_id": sid, "status": "reused",
                                          "resource_id": step["resource_id"], "attempts": 0})
                    else:
                        ready.append((sid, step, payload, cache_key))
                if failed:
                    break
                if not ready:
                    continue
                with ThreadPoolExecutor(max_workers=min(self.max_workers, len(ready))) as pool:
                    futures = {
                        pool.submit(self._invoke_step, step, payload, principal): (sid, step, key)
                        for sid, step, payload, key in ready
                    }
                    batch_results = {}
                    for future in as_completed(futures):
                        sid, step, key = futures[future]
                        try:
                            result = future.result()
                        except Exception as exc:
                            result = (None, 0, {"status": "exception",
                                               "error": {"message": str(exc), "retryable": False}})
                        batch_results[sid] = (step, key, result)
                # Commit results in stable step-ID order, not completion order.
                for sid in sorted(batch_results):
                    step, key, result = batch_results[sid]
                    if len(result) == 3:
                        _, attempts, error = result
                        failed = {"failed_step": sid, "reason": error.get("error", {}).get("message", error["status"]),
                                  "status": error["status"], "error": error,
                                  "retry_suppressed": error.get("retry_suppressed", False)}
                        all_trace.append({"step_id": sid, "status": error["status"],
                                          "resource_id": step["resource_id"], "attempts": attempts})
                        continue
                    output, attempts = result
                    outputs[sid] = output
                    completed_cache[sid] = {"fingerprint": key, "output": deepcopy(output)}
                    all_trace.append({"step_id": sid, "status": "succeeded",
                                      "resource_id": step["resource_id"],
                                      "resource_version": step["resource_version"],
                                      "operation": step["operation"], "attempts": attempts})
                if failed:
                    break

            if failed:
                if replanner is None or replans >= self.max_replans:
                    return self._finish(goal, current_plan, {
                        "success": False, "status": failed["status"],
                        "failed_step": failed["failed_step"], "error": failed,
                        "outputs": outputs, "trace": all_trace, "replans": replans})
                replans += 1
                feedback = {**failed, "completed_step_ids": sorted(outputs),
                            "instruction": "Repair the failed or blocked portion; preserve valid completed work."}
                current_plan = replanner(deepcopy(goal), deepcopy(current_plan), feedback, replans)
                if not isinstance(current_plan, dict) or not isinstance(current_plan.get("steps"), list):
                    raise ExecutionError("replanner must return a plan containing steps")
                continue

            evaluation = evaluate(deepcopy(goal), deepcopy(outputs)) if evaluate else {"passed": True}
            if evaluation.get("passed") is True:
                return self._finish(goal, current_plan, {
                    "success": True, "status": "succeeded", "plan": current_plan,
                    "outputs": outputs, "trace": all_trace, "evaluation": evaluation,
                    "replans": replans})
            if replanner is None or replans >= self.max_replans:
                return self._finish(goal, current_plan, {
                    "success": False, "status": "evaluation_failed",
                    "plan": current_plan, "outputs": outputs, "trace": all_trace,
                    "evaluation": evaluation, "replans": replans})
            replans += 1
            feedback = {"failed_step": None, "reason": "goal evaluation was inadequate",
                        "evaluation": deepcopy(evaluation),
                        "completed_step_ids": sorted(outputs),
                        "instruction": "Improve the plan to satisfy the goal checks; reuse unchanged valid outputs."}
            current_plan = replanner(deepcopy(goal), deepcopy(current_plan), feedback, replans)
            if not isinstance(current_plan, dict) or not isinstance(current_plan.get("steps"), list):
                raise ExecutionError("replanner must return a plan containing steps")


__all__ = ["AutonomousPlanExecutor", "ExecutionError"]
