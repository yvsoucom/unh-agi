<!--
Copyright (c) 2026 Lican Huang
<!--
SPDX-License-Identifier: MIT
See the LICENSE file in the project root for the full license text.
-->

# Milestone 12 — Autonomous Reasoning, Hypothesis Generation, Experiment Design and Scientific Discovery

**Status:** Implemented on `dev-0.6`  
**Stable release baseline:** v0.6.1 (unchanged)  
**Copyright:** (c) 2026 Lican Huang — MIT License

## Objective

Extend learning and knowledge capabilities with a structured scientific workflow: inspect recorded evidence, generate falsifiable candidate hypotheses, pre-register controlled experiment protocols, require human review, and record aggregate outcomes.

## Implementation

### Hypothesis generation

`ScientificDiscoveryWorkbench.generate_hypotheses` analyzes strategy statistics from Milestone 10 experience memory. When at least two strategies meet the minimum sample threshold, it proposes a comparative hypothesis with null and alternative hypotheses, an observed descriptive gap, and explicit confounders. Caller-supplied candidate factors can also produce clearly labeled exploratory hypotheses.

Hypotheses are marked `unvalidated_hypothesis`. Observational strategy differences are not treated as causal evidence.

### Experiment design

`design_experiment` requires distinct control and treatment conditions, a primary metric, a predeclared success criterion, minimum sample count, assignment method and optional safety constraints. It persists a draft protocol with an analysis checklist, holdout recommendation and execution disabled by default.

Supported assignment descriptions are random assignment, matched pairs and blocked randomization. The workbench records the intended design; it does not implement random assignment or recruit/run subjects.

### Human review and results

A reviewer must approve or reject a draft before results can be recorded. Aggregate success counts are validated and stored with a descriptive absolute rate difference. No p-value, confidence interval, statistical significance, causal conclusion or scientific discovery claim is fabricated.

## Public API

- `ScientificDiscoveryWorkbench(memory, database=":memory:")`
- `generate_hypotheses(domain=..., research_question=..., candidate_factors=..., minimum_samples=...)`
- `design_experiment(hypothesis, control=..., treatment=..., metric=..., success_criterion=..., sample_size_per_arm=...)`
- `review_experiment(experiment_id, reviewer=..., rationale=..., approve=...)`
- `record_result(experiment_id, reviewer=..., control_successes=..., control_total=..., treatment_successes=..., treatment_total=...)`
- `experiments(status=...)`

## Safety and scientific integrity

- The workbench generates candidate explanations; it does not autonomously execute experiments.
- Experiment approval is a recorded review decision, not authorization to invoke external systems.
- Real execution must separately comply with domain, legal, ethical, consent, privacy and safety requirements.
- No human/animal research approval, clinical validation, or high-risk experiment authorization is implied.
- Results are descriptive aggregates. Statistical inference and causal claims require a separately validated analysis plan and adequate study design.
- No model-weight training, code self-modification, permission changes, or automatic policy rollout occurs.
- Layer 2 validation and Layer 3 gateway authorization remain mandatory for any future operational experiment.

## Tests

`tests/test_milestone_12_scientific_discovery.py` covers evidence-based hypothesis generation, protocol validation, human-review gating, aggregate result recording and invalid counts. Tests were added but have not been executed in this environment.

## Future research

1. Add pre-registered statistical analysis plans and validated confidence intervals/power calculations.
2. Add causal inference methods only with explicit assumptions and benchmarked synthetic controls.
3. Add reproducibility bundles, immutable raw-data references and protocol deviation tracking.
4. Add domain-specific ethics and safety review adapters.
5. Connect approved experiment execution to a sandboxed gateway workflow with quotas and independent authorization.
