<!--
Copyright (c) 2026 Lican Huang
<!--
SPDX-License-Identifier: MIT
See the LICENSE file in the project root for the full license text.
-->

# Milestone 13 — Autonomous Meta-Reasoning, Cognitive Architecture, Self-Evaluation and Recursive Intelligence Improvement

## Objective

Connect the planning, execution, learning, retrieval, transfer and scientific-discovery capabilities into a bounded Layer 1 meta-cognitive review loop. The purpose is to inspect how a task was reasoned about and executed, identify weaknesses, and produce traceable improvement recommendations without silently changing operational behavior.

## Implementation

- `intelligence_hub/metacognition/cognitive_architecture.py` provides `CognitiveArchitecture` and `MetaReasoningError`.
- The assessment accepts a goal, resolved plan and execution result. It checks dependency-graph integrity, execution trace reliability, explicit goal-evaluation evidence, and replanning overhead.
- It emits a transparent heuristic score with separate dimensions, findings, recommendations, confidence limitations and a bounded reflection depth.
- Optional injected collaborators connect semantic experience retrieval, approved-knowledge retrieval, strategic learning analysis and scientific hypothesis generation. Collaborator failures are isolated and surfaced as diagnostics rather than corrupting the episode assessment.
- A SQLite review journal stores only fingerprints, domain, score/status, compact findings/recommendations and reflection depth. It does not persist raw goals, prompts, plans, execution outputs, credentials or artifacts.
- The package exports the public API from `intelligence_hub.metacognition`.

## Example

```python
from intelligence_hub.metacognition import CognitiveArchitecture

cognition = CognitiveArchitecture(max_reflection_depth=2)
review = cognition.assess(
    goal={"domain_id": "planning"},
    plan={"steps": [{"step_id": "research", "depends_on": []}]},
    execution={
        "success": True,
        "trace": [{"step_id": "research", "status": "succeeded"}],
        "evaluation": {"passed": True},
        "replans": 0,
    },
)
print(review["status"], review["recommendations"])
cognition.close()
```

## Safety and research boundaries

- Reflection is bounded (maximum configured depth is five) and diagnostic; it does not recursively invoke tools or execute its own recommendations.
- The component does not mutate plans, code, model weights, policies, provider rankings, permissions, manifests or authorization rules.
- It does not dispatch operations. Any later execution remains subject to Layer 2 validation and Layer 3 Invocation Gateway authorization.
- Scores are transparent heuristics, not calibrated measures of intelligence, reasoning quality or generality.
- A successful executor result is not proof of semantic correctness, factuality, safety or user satisfaction.
- Retrieved knowledge remains subject to provenance and human-review controls. Similarity scores and historical strategy statistics are not proof of truth or causality.
- Real self-improvement claims require held-out benchmarks, baselines, ablations, reproducibility and independent review.

## Tests

`tests/test_milestone_13_metacognition.py` covers successful assessment, cycle detection, missing evaluation, invalid inputs and the compact-journal privacy boundary. Tests were added but have not been executed in this environment.

## Next research steps

1. Calibrate diagnostic dimensions against independently annotated task episodes.
2. Add benchmark suites for planning quality, calibration, transfer and recovery.
3. Add reviewer workflows for accepting or rejecting meta-improvement proposals.
4. Explore safe, sandboxed policy experiments with rollback and explicit gateway authorization.
