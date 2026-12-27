<!--
Copyright (c) 2026 Lican Huang
<!--
SPDX-License-Identifier: MIT
See the LICENSE file in the project root for the full license text.
-->

# Milestone 4 — Calligraphy Reference Domain Integration

**Status:** Initial end-to-end reference implementation  
**Domain:** `domain.calligraphy`  
**Notation:** `notation.cwsr-lite@1.0.0`

## Objective

Provide the first specialist domain that exercises Layer 2 resource registration and discovery, the common invocation gateway, notation composition and validation, and Layer 3 rendering.

## Pipeline

`Task → Knowledge Lookup → CWSR-Lite Composer → Validator → SVG Renderer → Evaluation → Artifact`

Each stage is a separately registered resource and is invoked through the same policy-enforcing Invocation Gateway. The reference domain uses a local in-process adapter; it does not bypass gateway authorization or route resolution.

## Registered resources

| Resource ID | Type | Operation |
|---|---|---|
| `calligraphy.knowledge` | knowledge_service | `lookup_text` |
| `calligraphy.composer` | notation_composer | `compose_score` |
| `calligraphy.validator` | notation_validator | `validate_score` |
| `calligraphy.renderer` | implementation_engine | `render_svg` |

All four manifests are versioned at `1.0.0`, declare CWSR-Lite support, and are registered as published with a self-assessment validation marker so the local reference pipeline can be exercised through the gateway. This is not evidence of executed CI tests or third-party certification.

## CWSR-Lite score

The score captures notation system/version, title/author/source text, style (regular, running, cursive, seal), layout (vertical or horizontal), canvas dimensions, and ordered glyph records with line and position indices.

The JSON Schema is `cwsr-lite-score.schema.json`. The validator checks notation identity/version, supported style/layout, canvas bounds, and that the ordered glyph sequence matches the source text with whitespace removed.

## Knowledge behavior and text integrity

The bundled knowledge corpus contains one reference entry, Li Bai's `静夜思`, with normalized punctuation. Unknown titles are not guessed: the caller must provide exact text. User-supplied text is retained as supplied. This is a minimal demonstration corpus, not a comprehensive or authoritative poetry database.

## Rendering

The renderer produces an SVG artifact containing text glyphs laid out horizontally or vertically. The selected style maps to a font-family preference; actual appearance depends on fonts installed by the viewing environment. It does not simulate brush pressure, ink flow, paper texture, stroke dynamics, or physical calligraphy. It does not generate PNG/PDF in this milestone.

## Authorization and safety

The reference principal must include `domain.calligraphy` in `allowed_domains`. The gateway separately checks published/validated resource state and declared operations. The adapter is local and deterministic; no external endpoints are contacted. Resource manifests are registration metadata and should not be treated as proof of independent quality or security review.

## Run

From the repository root:

```bash
python -m unittest tests.test_calligraphy_reference_domain -v
```

The tests cover the end-to-end known-poem path, user-supplied text, unknown-title handling, authorization denial, glyph-order validation, and resource discovery. Test files are committed separately from test execution; report runtime results only after actually running them.

## Acceptance criteria

1. All four resources register in the shared resource registry.
2. The end-to-end task invokes each stage through the gateway.
3. Unknown source text is not fabricated.
4. Invalid score structure is rejected before rendering.
5. Unauthorized principals cannot invoke the specialist domain.
6. Successful rendering returns an SVG artifact and explicit evaluation checks.
