# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""Minimal symbolic music resource for cross-domain coordination experiments.

This resource creates structured symbolic events only; it does not synthesize audio.
"""
from __future__ import annotations

from typing import Any

DOMAIN_ID = "domain.music"
RESOURCE_ID = "music.accompaniment.composer"
VERSION = "1.0.0"
CAPABILITY = "music.accompaniment.compose"
OPERATION = "compose_accompaniment"


def compose_accompaniment(payload: dict[str, Any]) -> dict[str, Any]:
    text = payload.get("text")
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Music composer requires source text")
    glyph_count = payload.get("glyph_count")
    if not isinstance(glyph_count, int) or glyph_count < 1:
        raise ValueError("Music composer requires a positive glyph_count")
    # A transparent symbolic demonstration: a repeating five-note motif whose
    # event count follows the source glyph count. This is not audio composition.
    motif = [60, 64, 67, 69, 67]
    events = [
        {"pitch": motif[index % len(motif)], "duration": 0.5,
         "source_glyph_index": index}
        for index in range(glyph_count)
    ]
    return {
        "domain_id": DOMAIN_ID,
        "notation_system_id": "notation.music-events-lite",
        "notation_version": VERSION,
        "source_text": text,
        "events": events,
        "event_count": len(events),
        "total_duration": sum(event["duration"] for event in events),
        "render_status": "symbolic",
        "note": "Symbolic events only; no audio synthesis or performance rendering.",
    }


def resource_manifest() -> dict[str, Any]:
    return {
        "resource_id": RESOURCE_ID,
        "project_id": "project.unh-agi",
        "resource_type": "notation_composer",
        "name": "Symbolic Music Accompaniment Composer",
        "description": "Create a symbolic accompaniment event sequence coordinated with a supplied text artifact.",
        "domain_ids": [DOMAIN_ID],
        "version": VERSION,
        "lifecycle_status": "published",
        "capabilities": [CAPABILITY],
        "operations": [{
            "operation_id": OPERATION,
            "input_schema": "music.accompaniment.input.v1",
            "output_schema": "music.events.output.v1",
            "side_effect_class": "none",
            "idempotent": True,
        }],
        "invocation": {"protocol": "local-python", "endpoint_ref": "local://music/reference-resource"},
        "provenance": {"publisher": "UNH-AGI Music Reference Resource", "license": "MIT"},
        "validation": {"status": "passed", "evidence_refs": ["self-assessment:music-reference-resource-v1"]},
        "access_policy": {"visibility": "registered", "authentication_profile": "local-principal",
                          "allowed_operations": [OPERATION]},
        "notation_support": [{
            "notation_system_id": "notation.music-events-lite",
            "versions": [VERSION],
            "role": "producer",
        }],
    }
