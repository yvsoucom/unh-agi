<!--
Copyright (c) 2026 Lican Huang
<!--
SPDX-License-Identifier: MIT
See the LICENSE file in the project root for the full license text.
-->

# Milestone 11 — Autonomous Knowledge Acquisition, Semantic Experience Retrieval and Cross-Domain Transfer Learning

**Status:** Implemented on `dev-0.6`  
**Release baseline:** v0.6.1 (unchanged)  
**Copyright:** (c) 2026 Lican Huang — MIT License

## Objective

Extend the Milestone 10 evidence loop with provenance-first knowledge intake, retrieval of relevant prior experience, and evidence-gated strategy transfer between domains.

## Architecture

### 1. Knowledge acquisition

`KnowledgeAcquisition` accepts caller-supplied candidate material with mandatory title, content, source URI, source type and license. It computes a SHA-256 content digest and stable identity, records domain/tags and quarantines each candidate as `pending_review`. Only explicitly approved records are returned by approved-knowledge search. Review decisions retain reviewer and rationale. Duplicate source/content pairs are idempotent.

This is a controlled ingestion boundary, not an autonomous web crawler. Fetching external content, verifying licenses, checking source authenticity and evaluating factual correctness remain the responsibility of a trusted acquisition adapter and reviewer. Retrieved content is data, never executable instruction.

### 2. Semantic experience retrieval

`SemanticExperienceRetriever` ranks compact Milestone 10 experience records using deterministic token-set Jaccard overlap across domain, strategy and explicit tags. It can restrict results to successful experiences and a selected domain. It returns the existing privacy-conscious metadata and an explainable retrieval score.

`SemanticKnowledgeRetriever` searches approved knowledge only, ranks title/content/domain/tags and preserves source URI, license and content hash in results. The initial retrieval method is dependency-free lexical-semantic matching, not neural embeddings or deep semantic understanding.

### 3. Cross-domain transfer

`CrossDomainTransferLearner` identifies strategies with sufficient successful source-domain samples, explicit tag overlap with the target task, and a configurable observed success threshold. Recommendations are marked as candidates requiring target-domain validation. They do not alter planner configuration, provider ranking, permissions or runtime policy.

## Public API

- `KnowledgeAcquisition.acquire(candidate)`, `review(...)`, `search_approved(...)`
- `SemanticKnowledgeRetriever(knowledge).retrieve(query, ...)`
- `SemanticExperienceRetriever(memory).retrieve(query, ...)`
- `CrossDomainTransferLearner(memory).recommend(target_domain=..., target_tags=...)`

All storage is local SQLite. Knowledge content is stored locally after caller-supplied intake; experience memory continues to store only compact metadata and fingerprints, not raw goals or execution outputs.

## Safety and research boundaries

- Candidates remain quarantined until an explicit human review decision.
- Source URI, source type, license, content hash, reviewer and rationale are retained for provenance.
- The intake component does not crawl websites or assert that provenance fields are independently verified.
- Approved knowledge is still untrusted data; consumers must not execute instructions found in it.
- Retrieval scores are transparent lexical heuristics, not calibrated confidence.
- Cross-domain tag overlap is a relatedness heuristic, not proof of transferable semantics.
- Transfer requires held-out target-domain evaluation before adoption.
- No autonomous code changes, model-weight training, policy/permission changes, or automatic provider promotion occur.
- Layer 2 manifest validation and Layer 3 gateway authorization remain mandatory for execution.

## Tests

`tests/test_milestone_11_learning.py` covers provenance requirements, quarantine/review, approved-only retrieval, experience ranking, transfer thresholds and insufficient evidence. Tests were added but have not been executed in this environment.

## Next research steps

1. Add a trusted, policy-controlled source connector with allowlists, rate limits and license checks.
2. Add multilingual tokenization and calibrated retrieval benchmarks.
3. Add optional local embedding adapters with explicit model/version provenance and offline operation.
4. Add task-difficulty-aware transfer evaluation and negative-transfer detection.
5. Add knowledge retention, deletion, encryption-at-rest and multi-process concurrency policies.
