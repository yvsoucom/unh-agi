# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""UNH-AGI research prototype. Copyright (c) 2026 Lican Huang. MIT License."""
import json
from pathlib import Path

class NotationRepository:
    def __init__(self, root=None): self.root = Path(root) if root else None
    def save(self, name, document):
        if self.root is None: raise RuntimeError("No repository directory configured")
        self.root.mkdir(parents=True, exist_ok=True)
        path = self.root / f"{name}.json"
        path.write_text(json.dumps(document, ensure_ascii=False, indent=2), encoding="utf-8")
        return path
    def load(self, name):
        if self.root is None: raise RuntimeError("No repository directory configured")
        return json.loads((self.root / f"{name}.json").read_text(encoding="utf-8"))
