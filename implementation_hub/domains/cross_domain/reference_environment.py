# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""Local shared runtime for the Calligraphy + Music cross-domain experiment."""
from __future__ import annotations

from typing import Any

from implementation_hub.domains.calligraphy.reference_domain import CalligraphyReferenceDomain
from implementation_hub.domains.music.reference_resource import (
    RESOURCE_ID, OPERATION, compose_accompaniment, resource_manifest,
)


class CrossDomainReferenceEnvironment:
    """Combines separately registered domain resources under one gateway.

    This is a local integration fixture. Each resource remains registered under
    its own domain and authorization is checked against every resource domain.
    """

    def __init__(self):
        self.calligraphy = CalligraphyReferenceDomain()
        self.registry = self.calligraphy.registry
        self.gateway = self.calligraphy.gateway
        self.registry.register(resource_manifest())
        self.calligraphy.handlers[(RESOURCE_ID, OPERATION)] = compose_accompaniment
        self.gateway.authorizer = self._authorize

    @staticmethod
    def _authorize(principal: dict[str, Any], resource: dict[str, Any]) -> bool:
        allowed = set(principal.get("allowed_domains", []))
        required = set(resource.get("domain_ids", []))
        return bool(required) and required.issubset(allowed)

    def close(self) -> None:
        self.calligraphy.close()
