# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""Persistent Layer 2 resource registry and capability resolver.

The registry stores versioned manifests and resolves stable resource IDs to
non-secret route references. It does not invoke resources or grant access.
Uses only the Python standard library.
"""
from __future__ import annotations

import json
import re
import sqlite3
from functools import wraps
import threading
from pathlib import Path
from urllib.parse import urlsplit
from typing import Any, Iterable, Optional


class RegistryError(ValueError):
    """Base exception for registry contract violations."""


class ResourceNotFoundError(LookupError):
    pass


class AmbiguousResourceError(RegistryError):
    pass


def _synchronized(method):
    @wraps(method)
    def wrapper(self, *args, **kwargs):
        with self._lock:
            return method(self, *args, **kwargs)
    return wrapper


class ResourceRegistry:
    """SQLite-backed registry for versioned UNH-AGI resource manifests.

    Pass no database path for an isolated in-memory registry. A filesystem path
    enables persistence across process restarts.
    """

    def __init__(self, database: str | Path = ":memory:"):
        self.database = str(database)
        self._lock = threading.RLock()
        if self.database != ":memory:":
            Path(self.database).parent.mkdir(parents=True, exist_ok=True)
        self._connection = sqlite3.connect(self.database, check_same_thread=False)
        self._connection.row_factory = sqlite3.Row
        self._connection.execute(
            """CREATE TABLE IF NOT EXISTS resources (
                resource_id TEXT NOT NULL,
                version TEXT NOT NULL,
                manifest_json TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (resource_id, version)
            )"""
        )
        self._connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_resources_status ON resources(resource_id)"
        )
        self._connection.commit()

    @staticmethod
    def _validate(manifest: dict[str, Any]) -> None:
        if not isinstance(manifest, dict):
            raise RegistryError("Manifest must be a JSON object")
        required = (
            "resource_id", "project_id", "resource_type", "name",
            "description", "domain_ids", "version", "lifecycle_status",
            "operations", "invocation", "provenance", "validation",
            "access_policy",
        )
        missing = [key for key in required if key not in manifest]
        if missing:
            raise RegistryError("Missing required manifest fields: " + ", ".join(missing))
        if not isinstance(manifest["resource_id"], str) or not manifest["resource_id"].strip():
            raise RegistryError("resource_id must be a non-empty string")
        if not isinstance(manifest["version"], str) or not re.fullmatch(
            r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(-[0-9A-Za-z.-]+)?(\+[0-9A-Za-z.-]+)?",
            manifest["version"],
        ):
            raise RegistryError("version must use semantic-version syntax")
        if manifest["lifecycle_status"] not in {
            "draft", "testing", "validated", "published", "deprecated", "suspended", "retired"
        }:
            raise RegistryError("Unsupported lifecycle_status")
        if not isinstance(manifest["operations"], list) or not manifest["operations"]:
            raise RegistryError("operations must be a non-empty array")
        if not isinstance(manifest["invocation"], dict) or not manifest["invocation"].get("protocol"):
            raise RegistryError("invocation.protocol is required")
        endpoint = manifest["invocation"].get("endpoint_ref")
        if isinstance(endpoint, str) and "://" in endpoint:
            parsed = urlsplit(endpoint)
            if parsed.username is not None or parsed.password is not None:
                raise RegistryError("Credentials must not be embedded in endpoint_ref")
        if not isinstance(manifest["validation"], dict) or "status" not in manifest["validation"]:
            raise RegistryError("validation.status is required")

    @_synchronized
    def register(self, manifest: dict[str, Any], *, replace: bool = False) -> dict[str, Any]:
        """Register a manifest. Existing resource/version pairs are immutable by default."""
        self._validate(manifest)
        resource_id, version = manifest["resource_id"], manifest["version"]
        payload = json.dumps(manifest, ensure_ascii=False, sort_keys=True)
        existing = self._connection.execute(
            "SELECT manifest_json FROM resources WHERE resource_id=? AND version=?",
            (resource_id, version),
        ).fetchone()
        if existing and not replace:
            if existing["manifest_json"] == payload:
                return json.loads(existing["manifest_json"])
            raise RegistryError(f"{resource_id}@{version} already exists; use replace=True for an explicit update")
        self._connection.execute(
            """INSERT INTO resources(resource_id, version, manifest_json)
               VALUES (?, ?, ?)
               ON CONFLICT(resource_id, version) DO UPDATE SET
                 manifest_json=excluded.manifest_json, updated_at=CURRENT_TIMESTAMP""",
            (resource_id, version, payload),
        )
        self._connection.commit()
        return json.loads(payload)

    @_synchronized
    def get(self, resource_id: str, version: Optional[str] = None) -> dict[str, Any]:
        if version:
            row = self._connection.execute(
                "SELECT manifest_json FROM resources WHERE resource_id=? AND version=?",
                (resource_id, version),
            ).fetchone()
            if row is None:
                raise ResourceNotFoundError(f"Unknown resource: {resource_id}@{version}")
            return json.loads(row["manifest_json"])
        rows = self._connection.execute(
            "SELECT manifest_json FROM resources WHERE resource_id=? ORDER BY version",
            (resource_id,),
        ).fetchall()
        if not rows:
            raise ResourceNotFoundError(f"Unknown resource: {resource_id}")
        if len(rows) > 1:
            raise AmbiguousResourceError(
                f"{resource_id} has multiple versions; specify an exact version"
            )
        return json.loads(rows[0]["manifest_json"])

    @_synchronized
    def search(self, query: dict[str, Any]) -> list[dict[str, Any]]:
        """Find resources matching all required capabilities and declared constraints."""
        if not isinstance(query, dict):
            raise RegistryError("Capability query must be an object")
        required = set(query.get("required_capabilities", []))
        if not required:
            raise RegistryError("required_capabilities must be a non-empty list")
        constraints = query.get("constraints") or {}
        allowed_statuses = set(constraints.get("allowed_statuses") or ["published"])
        required_validation = constraints.get("required_validation_status", "passed")
        results = []
        rows = self._connection.execute(
            "SELECT manifest_json FROM resources ORDER BY resource_id, version"
        ).fetchall()
        for row in rows:
            item = json.loads(row["manifest_json"])
            if item["lifecycle_status"] not in allowed_statuses:
                continue
            if item.get("validation", {}).get("status") != required_validation:
                continue
            if query.get("domain_ids") and not set(query["domain_ids"]).intersection(item.get("domain_ids", [])):
                continue
            if item["resource_id"] in constraints.get("exclude_resource_ids", []):
                continue
            declared = set(item.get("capabilities", []))
            declared.update(op.get("operation_id") for op in item.get("operations", []))
            if not required.issubset(declared):
                continue
            if query.get("notation_constraints"):
                supported = {
                    (n.get("notation_system_id"), version)
                    for n in item.get("notation_support", [])
                    for version in n.get("versions", [])
                }
                compatible = True
                for requirement in query["notation_constraints"]:
                    versions = requirement.get("versions", [])
                    if not any(
                        (requirement["notation_system_id"], v) in supported
                        for v in versions
                    ) if versions else not any(
                        notation_id == requirement["notation_system_id"]
                        for notation_id, _ in supported
                    ):
                        compatible = False
                        break
                if not compatible:
                    continue
            results.append(item)
        return results

    def resolve(
        self,
        resource_id: str,
        version: Optional[str] = None,
        *,
        allowed_statuses: Iterable[str] = ("published",),
        require_validated: bool = True,
    ) -> dict[str, Any]:
        """Resolve a stable ID to route metadata; never returns credentials."""
        manifest = self.get(resource_id, version)
        if manifest["lifecycle_status"] not in set(allowed_statuses):
            raise RegistryError("Resource lifecycle status is not allowed for resolution")
        if require_validated and manifest["validation"].get("status") != "passed":
            raise RegistryError("Resource has no passing validation evidence")
        invocation = manifest["invocation"]
        return {
            "resource_id": manifest["resource_id"],
            "resource_version": manifest["version"],
            "protocol": invocation["protocol"],
            "endpoint_ref": invocation.get("endpoint_ref"),
            "discovery_ref": invocation.get("discovery_ref"),
            "operations": [op["operation_id"] for op in manifest["operations"]],
            "access_policy": manifest["access_policy"],
        }

    @_synchronized
    def close(self) -> None:
        self._connection.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        self.close()
