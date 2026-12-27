# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""UNH-AGI research prototype. Copyright (c) 2026 Lican Huang. MIT License."""
class NotationValidator:
    """Minimal structural validation; domain validators can extend this."""
    def validate(self, notation_id, document):
        if not isinstance(document, dict): return False, ["document must be a JSON object"]
        if document.get("notation") != notation_id:
            return False, [f"expected notation='{notation_id}'"]
        if "version" not in document: return False, ["missing version"]
        if "content" not in document: return False, ["missing content"]
        return True, []
