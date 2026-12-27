# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""UNH-AGI research prototype. Copyright (c) 2026 Lican Huang. MIT License."""
"""Agentic notation engineering using constrained declarative blueprints."""
from universal_notation_hub.models import NotationSpec, Capability
from universal_notation_hub.engineering import NotationBlueprint
from implementation_hub.generic.engine import BlueprintInterpreter, GenericImplementation

class NotationEngineer:
    def __init__(self, notation_hub):
        self.hub = notation_hub
        self.history = []

    def propose(self, *, notation_id, name, domain, description, content_field,
                operation, semantics=None, constraints=None):
        blueprint = NotationBlueprint(notation_id, name, domain, description,
            content_field, operation, semantics or {}, constraints or [])
        blueprint.validate()
        return blueprint

    def install(self, blueprint, approved=False):
        """Install a validated blueprint only after explicit approval."""
        blueprint.validate()
        if not approved:
            return {"installed": False, "requires_approval": True,
                    "blueprint": blueprint.to_dict()}
        spec = NotationSpec(blueprint.notation_id, blueprint.name, blueprint.domain,
            version="0.1", description=blueprint.description,
            semantics=blueprint.semantics, constraints=blueprint.constraints,
            schema={"required_content_field": blueprint.content_field,
                    "operation": blueprint.operation},
            provenance={"created_by": "UNH-AGI NotationEngineer", "method": "declarative_blueprint"})
        self.hub.registry.register_notation(spec)
        interpreter = BlueprintInterpreter(f"{blueprint.notation_id}.interpreter", blueprint)
        implementation = GenericImplementation(f"{blueprint.notation_id}.implementation", blueprint.operation)
        self.hub.registry.register_capability(Capability(interpreter.capability_id,
            "interpreter", [blueprint.notation_id], domain=blueprint.domain,
            description="Generic blueprint interpreter", handler=interpreter,
            evidence={"type": "schema-driven", "tested": False}))
        self.hub.registry.register_capability(Capability(implementation.capability_id,
            "implementation", [blueprint.notation_id], domain=blueprint.domain,
            description=f"Allow-listed operation: {blueprint.operation}", handler=implementation,
            evidence={"type": "allow-listed", "tested": False}))
        record = {"installed": True, "notation_id": blueprint.notation_id,
                  "capabilities": [interpreter.capability_id, implementation.capability_id]}
        self.history.append(record)
        return record
