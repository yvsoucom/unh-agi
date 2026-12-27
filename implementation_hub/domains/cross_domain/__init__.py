# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

"""Cross-domain reference adapters and local integration fixtures."""
from implementation_hub.domains.cross_domain.reference_environment import CrossDomainReferenceEnvironment
from implementation_hub.domains.cross_domain.task_adapter import CalligraphyMusicTaskAdapter

__all__ = ["CrossDomainReferenceEnvironment", "CalligraphyMusicTaskAdapter"]
