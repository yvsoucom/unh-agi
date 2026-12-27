<!--
Copyright (c) 2026 Lican Huang
<!--
SPDX-License-Identifier: MIT
See the LICENSE file in the project root for the full license text.
-->

# Milestone 10 — Autonomous Learning, Experience Memory and Strategic Self-Improvement

**Development branch:** `dev-0.6`  
**Release baseline:** `0.6.1` (no release version bump in this milestone increment)  
**Status:** Initial implementation committed; tests added but not executed in this environment.

## Objective

Give Layer 1 a persistent, inspectable record of execution outcomes and a bounded mechanism for turning accumulated evidence into strategic improvement proposals. The system should learn from experience without silently changing its own code, permissions, provider trust, or execution policy.

## Architecture

### 1. Experience memory

`intelligence_hub/learning/experience_memory.py` provides a local SQLite store with:

- Append-only execution experience records.
- Goal and plan fingerprints instead of raw goal/plan text.
- Compact fields: domain, strategy label, tags, success, evaluation status, step count, and replan count.
- Thread-safe database access.
- Queries by domain, strategy, and outcome.
- Aggregated strategy success statistics.
- Persistent improvement proposals and explicit review decisions.

Raw prompts/goals, operation inputs, outputs, credentials, and artifact contents are not stored. Callers may supply a small set of non-sensitive domain tags. The memory layer is opt-in when connected to the executor.

### 2. Execution integration

`AutonomousPlanExecutor` accepts optional `experience_memory`. On terminal success or failure it records compact evidence. Learning-store failures do not turn a successful execution into a failed execution; the returned result reports `learning_recorded` and, when applicable, a bounded error string.

No memory is required for existing executor users. Without the optional dependency, execution behavior remains unchanged.

### 3. Strategic learner

`intelligence_hub/learning/strategic_learner.py` compares observed outcomes across declared strategy labels within a domain. It requires a configurable minimum sample count and a minimum observed success-rate gap before creating a proposal.

A proposal recommends a controlled, held-out evaluation of a candidate strategy. It explicitly records evidence and limitations. These comparisons are descriptive associations, not causal conclusions.

### 4. Human review and change control

Proposals start in `proposed` state. A reviewer must provide an identity and rationale to approve or reject one. Review approval records a decision only: it does not modify the planner, executor, manifests, provider rankings, permissions, code, or live policy.

Any future policy change must be implemented as a separately reviewed change, tested against held-out tasks, and deployed through the normal development/release process.

## API sketch

```python
from intelligence_hub.learning import ExperienceMemory, StrategicLearner

memory = ExperienceMemory("data/experience-memory.sqlite3")
executor = AutonomousPlanExecutor(gateway, experience_memory=memory)

# After enough runs have accumulated:
learner = StrategicLearner(memory, min_samples=5, minimum_success_gap=0.2)
analysis = learner.analyze(domain="mathematics")

# If a proposal exists, a human explicitly reviews it:
decision = learner.review(
    analysis["proposal_id"],
    reviewer="reviewer-id",
    rationale="Validated against a held-out benchmark.",
    approve=True,
)
```

## Tests added

- Privacy boundary: query results contain fingerprints and metadata, not raw prompts or outputs.
- Strategy aggregation and proposal creation.
- Insufficient evidence does not create a proposal.
- Human review is explicit and cannot be repeated on an already-reviewed proposal.
- Concurrent experience writes.
- Optional executor-to-memory integration.

Run locally:

```bash
python -m unittest tests.test_experience_memory -v
python -m unittest tests.test_autonomous_learning_integration -v
python -m unittest discover -s tests -v
```

Tests have been committed but not executed in this environment.

## Deliberate limitations

- This is structured experience logging and statistical strategy comparison, not neural/gradient learning or automatic model fine-tuning.
- No raw user prompt, task payload, or execution output is retained by default.
- Goal fingerprints support identity/deduplication, not semantic recall.
- The initial learner compares explicit strategy labels; it does not infer hidden strategy structure.
- Success-rate differences can be confounded by task difficulty, provider availability, or sample selection.
- No self-modifying code, autonomous permission changes, automatic provider promotion, or unsupervised production rollout is permitted.
- Durable memory encryption, retention/deletion policy, multi-process database scaling, semantic retrieval, benchmark calibration, and privacy review remain future work.

## Acceptance boundary

Milestone 10 establishes a controlled feedback loop:

**Execute → Record compact evidence → Aggregate outcomes → Propose a bounded experiment → Human review**

It does not claim autonomous self-improvement has been scientifically demonstrated. Evidence from reproducible held-out experiments is required before strategy changes can be considered effective.
