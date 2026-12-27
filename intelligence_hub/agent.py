# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""UNH-AGI research prototype. Copyright (c) 2026 Lican Huang. MIT License."""
"""Deterministic baseline agent with discovery, mapping and feedback."""
from intelligence_hub.notation_engineering import NotationEngineer
from intelligence_hub.capability_discovery.discovery import CapabilityDiscovery

class IntelligenceAgent:
    def __init__(self, notation_hub, implementation_hub):
        self.notation_hub = notation_hub
        self.implementation_hub = implementation_hub
        self.notation_engineer = NotationEngineer(notation_hub)
        self.capability_discovery = CapabilityDiscovery(notation_hub)
        self.execution_history = []

    def discover_task(self, task, domain=None):
        """Rank notation and pipeline candidates; never silently invent a solution."""
        return self.capability_discovery.discover(task, domain)

    def execute(self, document):
        notation_id = document.get("notation") if isinstance(document, dict) else None
        try:
            valid, errors = self.notation_hub.validate(notation_id, document)
            if not valid:
                return {"success": False, "stage": "validation", "errors": errors}
            interpreter, implementation = self.notation_hub.resolve_pipeline(notation_id)
            operation = interpreter.interpret(document)
            result = implementation.execute(operation)
            evaluation = self.implementation_hub.evaluate(result)
            outcome = {"success": evaluation["passed"], "notation": notation_id,
                "interpreter": interpreter.capability_id,
                "implementation": implementation.capability_id,
                "operation": operation, "result": result, "evaluation": evaluation}
            self.execution_history.append(outcome)
            for cap in self.notation_hub.registry.capabilities(input_notation=notation_id):
                if cap.capability_id in {interpreter.capability_id, implementation.capability_id}:
                    cap.evidence["successful_runs"] = cap.evidence.get("successful_runs", 0) + int(evaluation["passed"])
                    cap.evidence["tested"] = True
            return outcome
        except (KeyError, LookupError, TypeError, ValueError) as exc:
            return {"success": False, "stage": "execution", "notation": notation_id, "error": str(exc)}

    def plan_transform(self, source_notation, target_notation, weights=None):
        """Plan a transformation using declared reliability, loss and cost metadata."""
        return self.capability_discovery.discover_routes(source_notation, target_notation, weights)

    def transform(self, document, target_notation, weights=None):
        """Find and execute the best registered chain of notation mappings."""
        source = document.get("notation") if isinstance(document, dict) else None
        route = self.notation_hub.mapping_graph.find_best_path(source, target_notation, weights)
        if route is None:
            return {"success": False, "stage": "discovery", "error": f"No mapping path: {source} -> {target_notation}"}
        path = route["path"]
        current = document
        trace = []
        try:
            for edge in path:
                mapper = self.notation_hub.mapping_graph.get_handler(edge["mapper"])
                current = mapper(current)
                if current.get("notation") != edge["target"]:
                    raise ValueError(f"Mapper {edge['mapper']} returned unexpected notation")
                valid, errors = self.notation_hub.validate(edge["target"], current)
                if not valid:
                    raise ValueError(f"Mapped document failed validation: {errors}")
                trace.append({"mapper": edge["mapper"], "target": edge["target"],
                              "confidence": edge["confidence"], "validated": True})
            execution = self.execute(current)
            return {"success": execution["success"], "source_notation": source,
                    "target_notation": target_notation, "route_cost": route["cost"],
                    "route_metrics": route["metrics"], "mapping_trace": trace,
                    "mapped_document": current, "execution": execution}
        except (KeyError, LookupError, TypeError, ValueError) as exc:
            return {"success": False, "stage": "mapping", "error": str(exc), "mapping_trace": trace}
