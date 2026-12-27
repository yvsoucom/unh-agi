# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

import threading
import unittest

from intelligence_hub.execution.autonomous_executor import AutonomousPlanExecutor


class FakeGateway:
    def __init__(self, handlers=None):
        self.handlers = handlers or {}
        self.calls = []
        self.lock = threading.Lock()

    def invoke(self, request, *, principal=None):
        with self.lock:
            self.calls.append(request["operation"])
        handler = self.handlers.get(request["operation"])
        if handler:
            return handler(request)
        return {"status": "succeeded", "output": {"value": request["input"].get("value", request["operation"])}}


def step(sid, deps=None, *, operation=None, idempotent=True):
    return {"step_id": sid, "intent": sid, "depends_on": deps or [],
            "resource_id": "resource." + sid, "resource_version": "1.0.0",
            "operation": operation or sid, "idempotent": idempotent}


class AutonomousExecutorTests(unittest.TestCase):
    def test_independent_steps_run_concurrently(self):
        barrier = threading.Barrier(2)
        gateway = FakeGateway({
            "a": lambda req: (barrier.wait(timeout=2), {"status": "succeeded", "output": {"value": "a"}})[1],
            "b": lambda req: (barrier.wait(timeout=2), {"status": "succeeded", "output": {"value": "b"}})[1],
        })
        executor = AutonomousPlanExecutor(gateway, max_workers=2)
        result = executor.execute({"steps": [step("a"), step("b")]}, {}, principal={},
                                  build_input=lambda s, g, o: {})
        self.assertTrue(result["success"])
        self.assertEqual(set(result["outputs"]), {"a", "b"})

    def test_dependency_batches_wait_for_upstream_outputs(self):
        gateway = FakeGateway()
        executor = AutonomousPlanExecutor(gateway, max_workers=3)
        plan = {"steps": [step("a"), step("b"), step("c", ["a", "b"])]}
        result = executor.execute(plan, {}, principal={},
            build_input=lambda s, g, o: {"value": sorted(o)})
        self.assertTrue(result["success"])
        self.assertEqual(set(gateway.calls[:2]), {"a", "b"})
        self.assertEqual(gateway.calls[2], "c")
        self.assertEqual(result["outputs"]["c"]["value"], ["a", "b"])

    def test_evaluation_replan_reuses_unchanged_completed_steps(self):
        gateway = FakeGateway()
        executor = AutonomousPlanExecutor(gateway, max_replans=1)
        first = {"steps": [step("a"), step("b")]}
        revised = {"steps": [step("a"), step("b"), step("c", ["b"])]}
        evaluations = iter([{"passed": False, "reason": "missing final artifact"},
                            {"passed": True}])
        def replan(goal, old_plan, feedback, attempt):
            self.assertEqual(attempt, 1)
            self.assertEqual(feedback["failed_step"], None)
            return revised
        result = executor.execute(first, {}, principal={}, build_input=lambda s, g, o: {},
                                  evaluate=lambda g, o: next(evaluations), replanner=replan)
        self.assertTrue(result["success"])
        self.assertEqual(gateway.calls.count("a"), 1)
        self.assertEqual(gateway.calls.count("b"), 1)
        self.assertEqual(gateway.calls.count("c"), 1)
        self.assertEqual(result["replans"], 1)

    def test_retry_requires_gateway_retryable_and_idempotent_operation(self):
        attempts = {"safe": 0, "unsafe": 0}
        def transient(name):
            def run(request):
                attempts[name] += 1
                if attempts[name] == 1:
                    return {"status": "timed_out", "error": {"retryable": True, "message": "timeout"}}
                return {"status": "succeeded", "output": {"ok": True}}
            return run
        gateway = FakeGateway({"safe": transient("safe"), "unsafe": transient("unsafe")})
        executor = AutonomousPlanExecutor(gateway, max_retries=2)
        result = executor.execute({"steps": [step("safe", operation="safe"),
                                             step("unsafe", operation="unsafe", idempotent=False)]},
                                  {}, principal={}, build_input=lambda s, g, o: {})
        self.assertFalse(result["success"])
        self.assertEqual(attempts["safe"], 2)
        self.assertEqual(attempts["unsafe"], 1)
        self.assertTrue(result["error"]["retry_suppressed"])

    def test_replan_limit_stops_recovery_loop(self):
        gateway = FakeGateway({"bad": lambda req: {"status": "failed",
                            "error": {"retryable": False, "message": "permanent"}}})
        executor = AutonomousPlanExecutor(gateway, max_replans=1)
        calls = []
        def replan(goal, plan, feedback, attempt):
            calls.append(attempt)
            return plan
        result = executor.execute({"steps": [step("x", operation="bad")]}, {}, principal={},
                                  build_input=lambda s, g, o: {}, replanner=replan)
        self.assertFalse(result["success"])
        self.assertEqual(calls, [1])
        self.assertEqual(result["replans"], 1)


if __name__ == "__main__":
    unittest.main()
