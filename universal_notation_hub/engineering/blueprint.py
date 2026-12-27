# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""UNH-AGI research prototype. Copyright (c) 2026 Lican Huang. MIT License."""
"""Declarative notation blueprints. No generated Python is executed."""
from dataclasses import dataclass, asdict
from typing import Dict, List

ALLOWED_OPERATIONS = {"summarize_numeric_series", "count_text_items"}

@dataclass
class NotationBlueprint:
    notation_id: str
    name: str
    domain: str
    description: str
    content_field: str
    operation: str
    semantics: Dict[str, str]
    constraints: List[str]

    def validate(self):
        if not self.notation_id.startswith("unh."):
            raise ValueError("Engineered notation IDs must use the 'unh.' namespace")
        if self.operation not in ALLOWED_OPERATIONS:
            raise ValueError(f"Operation is not allow-listed: {self.operation}")
        if not self.content_field.isidentifier():
            raise ValueError("content_field must be a simple identifier")
        return True

    def to_dict(self):
        return asdict(self)
