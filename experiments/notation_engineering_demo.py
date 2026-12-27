# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""UNH-AGI research prototype. Copyright (c) 2026 Lican Huang. MIT License."""
"""Demonstrate a constrained notation-engineering lifecycle."""
def run(agent):
    blueprint = agent.notation_engineer.propose(
        notation_id="unh.experimental.measurements",
        name="Experimental Measurement Series",
        domain="experimental_science",
        description="A small notation for a named series of numeric measurements.",
        content_field="measurements",
        operation="summarize_numeric_series",
        semantics={"measurements": "Ordered numeric observations in a common unit."},
        constraints=["measurements must be a non-empty list of numbers", "unit must be stated by the task author"])
    proposal = agent.notation_engineer.install(blueprint, approved=False)
    approved_install = agent.notation_engineer.install(blueprint, approved=True)
    document = {"notation": blueprint.notation_id, "version": "0.1",
                "content": {"measurements": [12.5, 13.0, 11.5, 14.0], "unit": "example-unit"}}
    execution = agent.execute(document)
    return {"proposal": proposal, "approved_installation": approved_install,
            "execution": execution,
            "lesson": "A new notation was proposed, explicitly approved, registered, interpreted and executed using an allow-listed generic capability."}
