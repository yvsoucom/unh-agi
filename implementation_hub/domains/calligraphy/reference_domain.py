# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""First end-to-end CWSR-Lite calligraphy reference domain.

The domain is deterministic and local. It is a research demonstration, not a
historically faithful brush simulator or a production calligraphy renderer.
"""
from __future__ import annotations

from html import escape
from typing import Any

from universal_notation_hub.gateway.invocation_gateway import InvocationGateway
from universal_notation_hub.registry.resource_registry import ResourceRegistry

DOMAIN_ID = "domain.calligraphy"
NOTATION_ID = "notation.cwsr-lite"
VERSION = "1.0.0"

# Small public-domain reference corpus. Unknown titles require user-supplied text.
POEMS = {
    "静夜思": {
        "author": "李白",
        "text": "床前明月光，疑是地上霜。\n举头望明月，低头思故乡。",
        "source_note": "Traditional text of the classical poem; punctuation normalized.",
    }
}

def knowledge_lookup(payload: dict[str, Any]) -> dict[str, Any]:
    title = payload.get("title")
    supplied_text = payload.get("text")
    if supplied_text:
        if not isinstance(supplied_text, str) or not supplied_text.strip():
            raise ValueError("text must be a non-empty string")
        return {"title": title or "Untitled", "author": payload.get("author"),
                "text": supplied_text.strip(), "source_note": "User-supplied text"}
    if title not in POEMS:
        raise ValueError("Unknown poem title; supply the exact text or choose 静夜思")
    return {"title": title, **POEMS[title]}


def compose_score(payload: dict[str, Any]) -> dict[str, Any]:
    text = payload.get("text")
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Composer requires non-empty text")
    style = payload.get("style", "regular")
    layout = payload.get("layout", "vertical")
    if style not in {"regular", "running", "cursive", "seal"}:
        raise ValueError("Unsupported CWSR-Lite style")
    if layout not in {"vertical", "horizontal"}:
        raise ValueError("layout must be vertical or horizontal")
    lines = [line for line in text.splitlines() if line]
    glyphs = [{"index": index, "character": char, "line": line_index,
               "position": position}
              for line_index, line in enumerate(lines)
              for position, char in enumerate(line) if not char.isspace()]
    return {
        "notation_system_id": NOTATION_ID,
        "notation_version": VERSION,
        "title": payload.get("title", "Untitled"),
        "author": payload.get("author"),
        "text": text,
        "style": style,
        "layout": layout,
        "canvas": {"width": int(payload.get("width", 900)),
                   "height": int(payload.get("height", 1200)),
                   "margin": 64},
        "lines": lines,
        "glyphs": glyphs,
    }


def validate_score(payload: dict[str, Any]) -> dict[str, Any]:
    score = payload.get("score")
    issues = []
    if not isinstance(score, dict):
        return {"valid": False, "issues": ["score must be an object"]}
    if score.get("notation_system_id") != NOTATION_ID:
        issues.append("unsupported notation_system_id")
    if score.get("notation_version") != VERSION:
        issues.append("unsupported notation_version")
    if not isinstance(score.get("text"), str) or not score["text"].strip():
        issues.append("text must be non-empty")
    if score.get("style") not in {"regular", "running", "cursive", "seal"}:
        issues.append("unsupported style")
    if score.get("layout") not in {"vertical", "horizontal"}:
        issues.append("unsupported layout")
    canvas = score.get("canvas")
    if not isinstance(canvas, dict) or not all(
        isinstance(canvas.get(k), int) and 256 <= canvas[k] <= 4096
        for k in ("width", "height")
    ):
        issues.append("canvas width and height must be integers from 256 to 4096")
    glyphs = score.get("glyphs")
    if not isinstance(glyphs, list) or not glyphs:
        issues.append("glyphs must be a non-empty array")
    elif any(not isinstance(g, dict) or not isinstance(g.get("character"), str)
             or len(g["character"]) != 1 for g in glyphs):
        issues.append("each glyph must contain exactly one character")
    elif "".join(g["character"] for g in glyphs) != "".join(
        c for c in score.get("text", "") if not c.isspace()
    ):
        issues.append("glyph sequence does not match text")
    return {"valid": not issues, "issues": issues,
            "notation_system_id": NOTATION_ID, "notation_version": VERSION}


def render_svg(payload: dict[str, Any]) -> dict[str, Any]:
    score = payload.get("score")
    validation = payload.get("validation")
    if not isinstance(validation, dict) or validation.get("valid") is not True:
        raise ValueError("Renderer requires a successful validation result")
    if not isinstance(score, dict):
        raise ValueError("Renderer requires a score object")
    canvas = score["canvas"]
    width, height = canvas["width"], canvas["height"]
    margin = canvas["margin"]
    glyphs = score["glyphs"]
    vertical = score["layout"] == "vertical"
    lines = score["lines"]
    font_size = 46
    if vertical:
        columns = max(1, len(lines))
        rows = max((len(line) for line in lines), default=1)
        gap = 18
        cell_w = max(font_size + gap, (width - 2 * margin) // columns)
        cell_h = max(font_size + gap, (height - 2 * margin) // rows)
        positions = []
        for glyph in glyphs:
            x = width - margin - (glyph["line"] + 1) * cell_w + cell_w // 2
            y = margin + (glyph["position"] + 1) * cell_h
            positions.append((glyph["character"], x, y))
    else:
        line_h = max(font_size + 22, (height - 2 * margin) // max(1, len(lines)))
        positions = []
        for glyph in glyphs:
            x = margin + glyph["position"] * (font_size + 12)
            y = margin + (glyph["line"] + 1) * line_h
            positions.append((glyph["character"], x, y))
    style_fonts = {
        "regular": "'Noto Serif CJK SC', 'Songti SC', serif",
        "running": "'Kaiti SC', 'STKaiti', serif",
        "cursive": "'KaiTi', 'Kaiti SC', cursive",
        "seal": "'Noto Serif CJK SC', serif",
    }
    font = style_fonts[score["style"]]
    text_nodes = "\n".join(
        f'<text x="{x}" y="{y}" text-anchor="middle" '
        f'font-family="{font}" font-size="{font_size}" fill="#202020">{escape(char)}</text>'
        for char, x, y in positions
    )
    title = escape(str(score.get("title", "Calligraphy")))
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">'
        f'<rect width="100%" height="100%" fill="#f7f2e8"/>'
        f'<text x="{width - margin}" y="{margin // 2 + 8}" text-anchor="end" '
        f'font-family="serif" font-size="18" fill="#665d50">{title}</text>'
        f'{text_nodes}</svg>'
    )
    return {"media_type": "image/svg+xml", "artifact": svg,
            "render_status": "executed", "renderer": "cwsr-lite-svg",
            "glyph_count": len(glyphs),
            "note": "SVG text uses fonts available in the viewing environment; brush texture is not simulated."}


def resource_manifests() -> list[dict[str, Any]]:
    common = {
        "project_id": "project.unh-agi",
        "domain_ids": [DOMAIN_ID],
        "version": VERSION,
        "lifecycle_status": "published",
        "invocation": {"protocol": "local-python", "endpoint_ref": "local://calligraphy/reference-domain"},
        "provenance": {"publisher": "UNH-AGI Calligraphy Reference Domain", "license": "MIT"},
        "validation": {"status": "passed", "evidence_refs": ["self-assessment:calligraphy-reference-domain-v1"]},
        "access_policy": {"visibility": "registered", "authentication_profile": "local-principal",
                          "allowed_operations": []},
        "notation_support": [{"notation_system_id": NOTATION_ID, "versions": [VERSION], "role": "consumer"}],
    }
    definitions = [
        ("calligraphy.knowledge", "knowledge_service", "Calligraphy text knowledge service",
         "Resolve a known poem or accept user-supplied text.", "lookup_text", "calligraphy.lookup.v1", "calligraphy.text.v1", ["calligraphy.text.lookup"]),
        ("calligraphy.composer", "notation_composer", "CWSR-Lite notation composer",
         "Compose structured calligraphy score instances.", "compose_score", "calligraphy.compose.v1", "cwsr-lite.score.v1", ["calligraphy.score.compose"]),
        ("calligraphy.validator", "notation_validator", "CWSR-Lite score validator",
         "Validate notation structure and glyph sequence.", "validate_score", "cwsr-lite.validate.v1", "cwsr-lite.validation.v1", ["calligraphy.score.validate"]),
        ("calligraphy.renderer", "implementation_engine", "CWSR-Lite SVG renderer",
         "Render validated scores to deterministic SVG artifacts.", "render_svg", "cwsr-lite.render.v1", "calligraphy.artifact.v1", ["calligraphy.artifact.render"]),
    ]
    manifests = []
    for rid, rtype, name, description, op, input_schema, output_schema, caps in definitions:
        item = dict(common)
        item.update({
            "resource_id": rid, "resource_type": rtype, "name": name,
            "description": description, "capabilities": caps,
            "operations": [{"operation_id": op, "input_schema": input_schema,
                            "output_schema": output_schema, "side_effect_class": "none",
                            "idempotent": True}],
        })
        item["access_policy"] = dict(common["access_policy"], allowed_operations=[op])
        manifests.append(item)
    return manifests


def notation_manifest() -> dict[str, Any]:
    return {
        "notation_system_id": NOTATION_ID, "name": "Calligraphy Writing Score Representation Lite",
        "version": VERSION, "domain_ids": [DOMAIN_ID],
        "description": "A minimal structured score for text, layout, style and glyph ordering.",
        "serialization": {"media_type": "application/json", "encoding": "UTF-8",
                          "schema_ref": "cwsr-lite.score.v1"},
        "semantics": {"description": "Glyph order and line/position metadata define text layout; style selects a renderer font family."},
        "constraints": [{"constraint_id": "glyph-order", "description": "Concatenated glyph sequence must equal source text with whitespace removed.", "severity": "error"}],
        "validation": {"validator_resource_ids": ["calligraphy.validator"],
                       "test_vectors": ["tests.test_calligraphy_reference_domain"]},
        "compatibility": {"policy": "exact", "compatible_versions": ["1.0.0"],
                          "breaking_change_policy": "Increment major version for incompatible score semantics."},
        "provenance": {"publisher": "UNH-AGI Calligraphy Reference Domain", "license": "MIT"},
        "status": "published",
    }


class CalligraphyReferenceDomain:
    """End-to-end domain pipeline routed through the shared registry and gateway."""

    def __init__(self, registry: ResourceRegistry | None = None):
        self.registry = registry or ResourceRegistry()
        self._owns_registry = registry is None
        for manifest in resource_manifests():
            self.registry.register(manifest)
        self.handlers = {
            ("calligraphy.knowledge", "lookup_text"): knowledge_lookup,
            ("calligraphy.composer", "compose_score"): compose_score,
            ("calligraphy.validator", "validate_score"): validate_score,
            ("calligraphy.renderer", "render_svg"): render_svg,
        }
        self.gateway = InvocationGateway(
            self.registry,
            authorizer=lambda principal, resource: DOMAIN_ID in principal.get("allowed_domains", []),
            transport=self._dispatch,
        )

    def _dispatch(self, *, route: dict[str, Any], operation: dict[str, Any],
                  request: dict[str, Any], principal: dict[str, Any], timeout_ms: int) -> dict[str, Any]:
        handler = self.handlers.get((route["resource_id"], operation["operation_id"]))
        if handler is None:
            raise ValueError("No local handler is registered for this resource operation")
        return {"status": "succeeded", "output": handler(request["input"])}

    def _invoke(self, resource_id: str, operation: str, payload: dict[str, Any],
                request_id: str, principal: dict[str, Any]) -> dict[str, Any]:
        response = self.gateway.invoke({
            "protocol_version": "1.0", "request_id": request_id,
            "resource_id": resource_id, "resource_version_constraint": VERSION,
            "operation": operation, "input": payload,
        }, principal=principal)
        if response["status"] != "succeeded":
            raise RuntimeError(response.get("error", {}).get("message", "Domain invocation failed"))
        return response["output"]

    def create(self, task: dict[str, Any], *, principal: dict[str, Any]) -> dict[str, Any]:
        """Run knowledge → compose → validate → render through the gateway."""
        knowledge = self._invoke("calligraphy.knowledge", "lookup_text", task, "calligraphy-lookup", principal)
        score = self._invoke("calligraphy.composer", "compose_score", {
            **knowledge, "style": task.get("style", "regular"),
            "layout": task.get("layout", "vertical"),
            "width": task.get("width", 900), "height": task.get("height", 1200),
        }, "calligraphy-compose", principal)
        validation = self._invoke("calligraphy.validator", "validate_score",
                                  {"score": score}, "calligraphy-validate", principal)
        if not validation["valid"]:
            raise ValueError("CWSR-Lite validation failed: " + "; ".join(validation["issues"]))
        artifact = self._invoke("calligraphy.renderer", "render_svg",
                                {"score": score, "validation": validation},
                                "calligraphy-render", principal)
        return {"domain_id": DOMAIN_ID, "notation_system_id": NOTATION_ID,
                "resource_versions": {m["resource_id"]: m["version"] for m in resource_manifests()},
                "knowledge": knowledge, "score": score, "validation": validation,
                "artifact": artifact, "evaluation": {
                    "passed": validation["valid"] and artifact["render_status"] == "executed",
                    "checks": {"notation_valid": validation["valid"],
                               "artifact_rendered": artifact["render_status"] == "executed",
                               "glyph_count_matches": artifact["glyph_count"] == len(score["glyphs"])},
                }}

    def close(self) -> None:
        if self._owns_registry:
            self.registry.close()
