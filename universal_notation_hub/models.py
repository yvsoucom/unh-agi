# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""UNH-AGI research prototype. Copyright (c) 2026 Lican Huang. MIT License."""
"""Shared contracts for notation, capability and agentic engineering."""
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

@dataclass
class NotationSpec:
    notation_id: str
    name: str
    domain: str
    version: str = "1.0"
    description: str = ""
    media_types: List[str] = field(default_factory=lambda: ["application/json"])
    semantics: Dict[str, str] = field(default_factory=dict)
    constraints: List[str] = field(default_factory=list)
    schema: Dict[str, Any] = field(default_factory=dict)
    provenance: Dict[str, Any] = field(default_factory=dict)

@dataclass
class Capability:
    capability_id: str
    kind: str
    input_notations: List[str]
    output_notations: List[str] = field(default_factory=list)
    domain: str = "general"
    description: str = ""
    handler: Any = None
    evidence: Dict[str, Any] = field(default_factory=dict)

@dataclass
class ExecutionPlan:
    task: str
    source_notation: str
    steps: List[str]
    target_notation: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
