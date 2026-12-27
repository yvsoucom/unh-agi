# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""Task adapter for the CWSR-Lite Calligraphy reference domain.

This is an intentionally small deterministic intake adapter, not a general
natural-language understanding model. It accepts structured tasks or a narrow
set of recognizable calligraphy requests.
"""
from __future__ import annotations

from typing import Any

from implementation_hub.domains.calligraphy.reference_domain import DOMAIN_ID, NOTATION_ID, VERSION


class CalligraphyTaskAdapter:
    def can_handle(self, user_input: Any) -> bool:
        if isinstance(user_input, dict):
            return user_input.get("domain_id") == DOMAIN_ID or user_input.get("domain") == "calligraphy"
        if isinstance(user_input, str):
            return "calligraphy" in user_input.lower() or "书法" in user_input
        return False

    def interpret(self, user_input: Any) -> dict[str, Any]:
        if isinstance(user_input, dict):
            task = dict(user_input)
            task.setdefault("domain_id", DOMAIN_ID)
            task.setdefault("task_type", "create_calligraphy_artwork")
            task.setdefault("task_id", "calligraphy-task")
            return task
        text = user_input.strip()
        title = "静夜思" if "静夜思" in text or "quiet moonlight" in text.lower() else None
        if title is None:
            raise ValueError("Calligraphy request needs exact text or supported poem title 静夜思")
        return {"domain_id": DOMAIN_ID, "task_type": "create_calligraphy_artwork",
                "task_id": "calligraphy-task", "title": title, "style": "regular",
                "layout": "vertical", "width": 900, "height": 1200,
                "source_request": text}

    def plan(self, task: dict[str, Any]) -> list[dict[str, Any]]:
        return [
            {"step_id": "knowledge", "required_capability": "calligraphy.text.lookup",
             "operation": "lookup_text", "input_schema": "calligraphy.lookup.v1",
             "output_schema": "calligraphy.text.v1"},
            {"step_id": "compose", "required_capability": "calligraphy.score.compose",
             "operation": "compose_score", "input_schema": "calligraphy.compose.v1",
             "output_schema": "cwsr-lite.score.v1",
             "notation_constraints": [{"notation_system_id": NOTATION_ID, "versions": [VERSION]}]},
            {"step_id": "validate", "required_capability": "calligraphy.score.validate",
             "operation": "validate_score", "input_schema": "cwsr-lite.validate.v1",
             "output_schema": "cwsr-lite.validation.v1",
             "notation_constraints": [{"notation_system_id": NOTATION_ID, "versions": [VERSION]}]},
            {"step_id": "render", "required_capability": "calligraphy.artifact.render",
             "operation": "render_svg", "input_schema": "cwsr-lite.render.v1",
             "output_schema": "calligraphy.artifact.v1",
             "notation_constraints": [{"notation_system_id": NOTATION_ID, "versions": [VERSION]}]},
        ]

    def build_input(self, step: dict[str, Any], task: dict[str, Any],
                    outputs: dict[str, Any]) -> dict[str, Any]:
        step_id = step["step_id"]
        if step_id == "knowledge":
            return {"title": task.get("title"), "text": task.get("text"), "author": task.get("author")}
        if step_id == "compose":
            return {**outputs["knowledge"], "style": task.get("style", "regular"),
                    "layout": task.get("layout", "vertical"),
                    "width": task.get("width", 900), "height": task.get("height", 1200)}
        if step_id == "validate":
            return {"score": outputs["compose"]}
        if step_id == "render":
            return {"score": outputs["compose"], "validation": outputs["validate"]}
        raise ValueError(f"Unknown calligraphy plan step: {step_id}")

    def accept_output(self, step: dict[str, Any], output: Any,
                      outputs: dict[str, Any]) -> None:
        if step["step_id"] == "validate" and output.get("valid") is not True:
            raise ValueError("CWSR-Lite validation failed: " + "; ".join(output.get("issues", [])))

    def evaluate(self, task: dict[str, Any], outputs: dict[str, Any]) -> dict[str, Any]:
        validation = outputs.get("validate", {})
        artifact = outputs.get("render", {})
        score = outputs.get("compose", {})
        checks = {
            "notation_valid": validation.get("valid") is True,
            "artifact_rendered": artifact.get("render_status") == "executed",
            "glyph_count_matches": artifact.get("glyph_count") == len(score.get("glyphs", [])),
        }
        return {"passed": all(checks.values()), "checks": checks,
                "limitations": ["CWSR-Lite SVG text rendering; no brush physics or PNG/PDF export"]}
