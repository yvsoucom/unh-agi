# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""UNH-AGI research prototype. Copyright (c) 2026 Lican Huang. MIT License."""
"""Safe, schema-driven generic interpreter and implementation."""
class BlueprintInterpreter:
    def __init__(self, capability_id, blueprint):
        self.capability_id, self.blueprint = capability_id, blueprint
    def interpret(self, document):
        field = self.blueprint.content_field
        if field not in document.get("content", {}):
            raise ValueError(f"Missing content field: {field}")
        return {"operation": self.blueprint.operation, "field": field,
                "values": document["content"][field], "notation": self.blueprint.notation_id}

class GenericImplementation:
    def __init__(self, capability_id, operation):
        self.capability_id, self.operation = capability_id, operation
    def execute(self, instruction):
        values = instruction["values"]
        if self.operation == "summarize_numeric_series":
            if not isinstance(values, list) or not values:
                raise ValueError("Expected a non-empty numeric list")
            numbers = [float(x) for x in values]
            return {"domain": "generic.numeric", "count": len(numbers),
                    "minimum": min(numbers), "maximum": max(numbers),
                    "mean": sum(numbers) / len(numbers), "render_status": "executed",
                    "operation": self.operation}
        if self.operation == "count_text_items":
            if not isinstance(values, list) or not all(isinstance(x, str) for x in values):
                raise ValueError("Expected a list of strings")
            return {"domain": "generic.text", "count": len(values),
                    "render_status": "executed", "operation": self.operation}
        raise ValueError(f"Unsupported operation: {self.operation}")
