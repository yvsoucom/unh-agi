# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""UNH-AGI research prototype. Copyright (c) 2026 Lican Huang. MIT License."""
from typing import Dict, Iterable, Optional
from ..models import NotationSpec, Capability

class NotationRegistry:
    """Registry for many independently-defined notation systems."""
    def __init__(self):
        self._notations: Dict[str, NotationSpec] = {}
        self._capabilities: Dict[str, Capability] = {}

    def register_notation(self, spec: NotationSpec):
        if not spec.notation_id or not spec.name:
            raise ValueError("notation_id and name are required")
        self._notations[spec.notation_id] = spec
        return spec

    def get_notation(self, notation_id: str) -> NotationSpec:
        try: return self._notations[notation_id]
        except KeyError: raise KeyError(f"Unknown notation: {notation_id}")

    def search_notations(self, domain: Optional[str] = None):
        return [n for n in self._notations.values() if domain is None or n.domain == domain]

    def register_capability(self, capability: Capability):
        self._capabilities[capability.capability_id] = capability
        return capability

    def capabilities(self, kind=None, input_notation=None):
        values = self._capabilities.values()
        return [c for c in values if (kind is None or c.kind == kind) and
                (input_notation is None or input_notation in c.input_notations)]

    def get_capability(self, capability_id):
        return self._capabilities[capability_id]
