# Copyright (c) 2026 Lican Huang
# SPDX-License-Identifier: MIT
# See the LICENSE file in the project root for the full license text.

import unittest

from intelligence_hub.learning import (
    CrossDomainTransferLearner, ExperienceMemory, KnowledgeAcquisition,
    KnowledgeAcquisitionError, SemanticExperienceRetriever, SemanticKnowledgeRetriever,
)


class Milestone11Tests(unittest.TestCase):
    def setUp(self):
        self.memory = ExperienceMemory()
        self.knowledge = KnowledgeAcquisition()

    def tearDown(self):
        self.memory.close()
        self.knowledge.close()

    def test_knowledge_is_quarantined_until_reviewed_and_provenance_retained(self):
        candidate = {
            "title": "Graph search notes", "content": "Dependency graph scheduling and search",
            "source_uri": "https://example.org/graph", "source_type": "documentation",
            "license": "CC-BY-4.0", "domain": "planning", "tags": ["graphs", "scheduling"],
        }
        item = self.knowledge.acquire(candidate)
        self.assertEqual(item["status"], "pending_review")
        self.assertEqual(self.knowledge.search_approved(), [])
        with self.assertRaises(KnowledgeAcquisitionError):
            self.knowledge.acquire({"title": "missing provenance"})
        reviewed = self.knowledge.review(
            item["knowledge_id"], reviewer="reviewer",
            rationale="Source and license checked.", approve=True,
        )
        self.assertEqual(reviewed["status"], "approved")
        found = SemanticKnowledgeRetriever(self.knowledge).retrieve("graph scheduling", domain="planning")
        self.assertEqual(found[0]["knowledge_id"], item["knowledge_id"])
        self.assertEqual(found[0]["source_uri"], candidate["source_uri"])

    def test_semantic_experience_retrieval_ranks_successful_related_runs(self):
        self.memory.record({"domain_id": "planning"}, {"strategy": "dependency_first", "steps": []},
                           {"success": True}, tags=["graph", "scheduling"])
        self.memory.record({"domain_id": "art"}, {"strategy": "freeform", "steps": []},
                           {"success": True}, tags=["painting"])
        found = SemanticExperienceRetriever(self.memory).retrieve("graph scheduling", limit=5)
        self.assertEqual(found[0]["strategy"], "dependency_first")
        self.assertGreater(found[0]["relevance"], 0)

    def test_cross_domain_transfer_requires_evidence_and_shared_tags(self):
        for _ in range(5):
            self.memory.record({"domain_id": "planning"}, {"strategy": "dependency_first", "steps": []},
                               {"success": True}, tags=["graph", "decomposition"])
        result = CrossDomainTransferLearner(self.memory, min_samples=5).recommend(
            target_domain="workflow", target_tags=["graph", "decomposition", "parallel"],
            source_domains=["planning"],
        )
        self.assertEqual(result["status"], "candidates_found")
        self.assertEqual(result["recommendations"][0]["strategy"], "dependency_first")
        self.assertEqual(result["recommendations"][0]["status"],
                         "candidate_requires_target_domain_validation")

    def test_no_transfer_when_evidence_is_insufficient(self):
        self.memory.record({"domain_id": "planning"}, {"strategy": "s1", "steps": []},
                           {"success": True}, tags=["graph"])
        result = CrossDomainTransferLearner(self.memory, min_samples=3).recommend(
            target_domain="workflow", target_tags=["graph"], source_domains=["planning"],
        )
        self.assertEqual(result["status"], "no_supported_transfer")


if __name__ == "__main__":
    unittest.main()
