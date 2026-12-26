"""Cross-domain adapter coordinating Calligraphy and symbolic Music resources."""
from __future__ import annotations

from typing import Any

from implementation_hub.domains.calligraphy.reference_domain import DOMAIN_ID as CALLIGRAPHY_DOMAIN
from implementation_hub.domains.music.reference_resource import (
    CAPABILITY as MUSIC_CAPABILITY, DOMAIN_ID as MUSIC_DOMAIN,
    OPERATION as MUSIC_OPERATION,
)


class CalligraphyMusicTaskAdapter:
    """A deterministic reference decomposition for a composite creative task.

    The adapter defines semantic dependencies between subtasks. Concrete resource
    IDs are still discovered by Layer 1 from Layer 2 manifests.
    """

    def can_handle(self, user_input: Any) -> bool:
        return isinstance(user_input, dict) and user_input.get("task_type") == "calligraphy_with_music"

    def interpret(self, user_input: Any) -> dict[str, Any]:
        if not isinstance(user_input.get("text"), str) and not isinstance(user_input.get("title"), str):
            raise ValueError("Cross-domain task requires a poem title or exact text")
        return {
            **user_input,
            "task_id": user_input.get("task_id", "cross-domain-creative-task"),
            "task_type": "calligraphy_with_music",
            "domain_ids": [CALLIGRAPHY_DOMAIN, MUSIC_DOMAIN],
        }

    def plan(self, task: dict[str, Any]) -> list[dict[str, Any]]:
        calligraphy = [
            {"step_id": "knowledge", "domain_id": CALLIGRAPHY_DOMAIN,
             "required_capability": "calligraphy.text.lookup", "operation": "lookup_text",
             "input_schema": "calligraphy.lookup.v1", "output_schema": "calligraphy.text.v1"},
            {"step_id": "compose", "domain_id": CALLIGRAPHY_DOMAIN,
             "required_capability": "calligraphy.score.compose", "operation": "compose_score",
             "input_schema": "calligraphy.compose.v1", "output_schema": "cwsr-lite.score.v1",
             "notation_constraints": [{"notation_system_id": "notation.cwsr-lite", "versions": ["1.0.0"]}]},
            {"step_id": "validate", "domain_id": CALLIGRAPHY_DOMAIN,
             "required_capability": "calligraphy.score.validate", "operation": "validate_score",
             "input_schema": "cwsr-lite.validate.v1", "output_schema": "cwsr-lite.validation.v1",
             "notation_constraints": [{"notation_system_id": "notation.cwsr-lite", "versions": ["1.0.0"]}]},
            {"step_id": "render", "domain_id": CALLIGRAPHY_DOMAIN,
             "required_capability": "calligraphy.artifact.render", "operation": "render_svg",
             "input_schema": "cwsr-lite.render.v1", "output_schema": "calligraphy.artifact.v1",
             "notation_constraints": [{"notation_system_id": "notation.cwsr-lite", "versions": ["1.0.0"]}]},
        ]
        music = {
            "step_id": "music", "domain_id": MUSIC_DOMAIN,
            "required_capability": MUSIC_CAPABILITY, "operation": MUSIC_OPERATION,
            "input_schema": "music.accompaniment.input.v1",
            "output_schema": "music.events.output.v1",
            "depends_on": ["knowledge", "compose", "validate"],
        }
        return calligraphy + [music]

    def build_input(self, step: dict[str, Any], task: dict[str, Any],
                    outputs: dict[str, Any]) -> dict[str, Any]:
        step_id = step["step_id"]
        if step_id == "knowledge":
            return {"title": task.get("title"), "text": task.get("text"),
                    "author": task.get("author")}
        if step_id == "compose":
            return {**outputs["knowledge"], "style": task.get("style", "regular"),
                    "layout": task.get("layout", "vertical"),
                    "width": task.get("width", 900), "height": task.get("height", 1200)}
        if step_id == "validate":
            return {"score": outputs["compose"]}
        if step_id == "render":
            return {"score": outputs["compose"], "validation": outputs["validate"]}
        if step_id == "music":
            if outputs.get("validate", {}).get("valid") is not True:
                raise ValueError("Music composition requires a valid calligraphy score")
            return {"text": outputs["knowledge"]["text"],
                    "glyph_count": len(outputs["compose"]["glyphs"]),
                    "title": outputs["knowledge"]["title"],
                    "style": task.get("music_style", "reflective")}
        raise ValueError(f"Unknown cross-domain step: {step_id}")

    def accept_output(self, step: dict[str, Any], output: Any,
                      outputs: dict[str, Any]) -> None:
        if step["step_id"] == "validate" and output.get("valid") is not True:
            raise ValueError("Calligraphy validation failed")
        if step["step_id"] == "music" and output.get("render_status") != "symbolic":
            raise ValueError("Music resource did not return symbolic events")

    def evaluate(self, task: dict[str, Any], outputs: dict[str, Any]) -> dict[str, Any]:
        validation = outputs.get("validate", {})
        artifact = outputs.get("render", {})
        music = outputs.get("music", {})
        score = outputs.get("compose", {})
        checks = {
            "calligraphy_notation_valid": validation.get("valid") is True,
            "calligraphy_artifact_rendered": artifact.get("render_status") == "executed",
            "music_symbolic_output_created": music.get("render_status") == "symbolic",
            "music_tracks_calligraphy_glyph_count": music.get("event_count") == len(score.get("glyphs", [])),
            "both_domains_present": outputs.get("knowledge", {}).get("text") == music.get("source_text"),
        }
        return {
            "passed": all(checks.values()),
            "checks": checks,
            "integrated_artifact": {
                "calligraphy_svg": artifact.get("artifact"),
                "music_events": music.get("events", []),
                "source_title": outputs.get("knowledge", {}).get("title"),
                "relationship": "one symbolic music event per calligraphy glyph",
            },
            "limitations": [
                "Music output is symbolic only; no audio synthesis.",
                "The reference coordination policy is deterministic and adapter-authored.",
                "No parallel scheduling, runtime replanning, or cross-domain semantic equivalence proof.",
            ],
        }
