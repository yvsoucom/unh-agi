# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""UNH-AGI research prototype. Copyright (c) 2026 Lican Huang. MIT License."""
from .registry.registry import NotationRegistry
from .validation.validator import NotationValidator
from .mappings.graph import NotationMappingGraph

class UniversalNotationHub:
    def __init__(self):
        self.registry = NotationRegistry()
        self.validator = NotationValidator()
        self.mapping_graph = NotationMappingGraph()

    def validate(self, notation_id, document):
        self.registry.get_notation(notation_id)
        return self.validator.validate(notation_id, document)

    def discover_capabilities(self, notation_id):
        return {kind: self.registry.capabilities(kind, notation_id)
                for kind in ("interpreter", "implementation", "evaluator", "mapper")}

    def resolve_pipeline(self, notation_id):
        found = self.discover_capabilities(notation_id)
        if not found["interpreter"]:
            raise LookupError(f"No interpreter registered for {notation_id}")
        if not found["implementation"]:
            raise LookupError(f"No implementation registered for {notation_id}")
        # Prefer capabilities with prior successful evidence; stable registration order is fallback.
        def score(cap):
            return (cap.evidence.get("successful_runs", 0), cap.evidence.get("tested", False))
        interpreter = sorted(found["interpreter"], key=score, reverse=True)[0]
        implementation = sorted(found["implementation"], key=score, reverse=True)[0]
        return interpreter.handler, implementation.handler

    def discover(self, domain=None):
        return self.registry.search_notations(domain)
