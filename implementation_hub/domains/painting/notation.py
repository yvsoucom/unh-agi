# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""UNH-AGI research prototype. Copyright (c) 2026 Lican Huang. MIT License."""
"""Provisional PSR (Painting Score Representation), not an established standard."""
def example_psr():
    return {"notation": "psr", "version": "0.1", "content": {
        "canvas": {"width": 1000, "height": 1000},
        "layers": [{"name": "underpainting", "elements": []}],
        "style": {"description": "provisional painting score"}}}
