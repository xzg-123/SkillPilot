# SKILLPILOT PHASE 1E PRODUCT HYPOTHESIS REPORT

## 1. Status

`SKILLPILOT_PHASE_1E_PASS`  
`PRODUCT_HYPOTHESIS_FROZEN`

## 2. Product Problem

`P1_SKILL_EXECUTION_BUDGET_FAILURE`

The observed product problem is downstream execution-budget reliability after
capability activation, not retrieval rank alone.

## 3. Evidence

Only frozen Development evidence was used: B0 accuracy is 61/80; Phase 1D found
19 failures, of which 10 (52.63%) were `GENERATION_TRUNCATED`. One normal-stop
case had high-confidence routing-selection failure. Phase 1D therefore froze
`ROUTING_AS_PRIMARY_BOTTLENECK = NOT_SUPPORTED`.

## 4. Product Hypothesis

`H1_SKILL_EXECUTION_BUDGET`

A minimal, unspecified intervention that makes activated-Skill execution more
focused and budget-efficient should reduce truncation and improve downstream task
success without changing retrieval quality, model identity, benchmark, or evaluator.
This is not an implementation specification and does not establish causality.

## 5. Why Routing Is Not The Target

Development accuracy was 28/41 when Gold rank was 1 and 33/39 when Gold rank was
not 1. Better retrieval rank was therefore not monotonically aligned with end-task
success in this frozen sample. H1 preserves the Phase 1C BM25 retrieval artifact;
Recall@1, Recall@10, and nDCG@10 remain identical by construction.

## 6. Primary Metric

`END_TASK_ACCURACY`, denominator 80. Baseline: 61/80 (76.25%). No valid-only or
truncation-only headline metric is permitted.

## 7. Diagnostic Metric

`GENERATION_TRUNCATION_COUNT`: Development logical cases with
`finish_reason == length`. Baseline: 10. The ten D0 cases are a diagnostic cohort,
not the aggregate comparison denominator.

## 8. Operational Guardrails

Completion must remain 80/80. Track API incidents, normalized no-cache cost,
latency median/p95/mean, and prompt/completion/total/mean-per-case tokens. No
material infrastructure or operational regression is acceptable.

## 9. Development Decision Rules

GO: at least 65/80 correct (+4), completion 80/80, and no material infrastructure
blocker. Conditional GO: 63/80 or 64/80 (+2/+3), clear truncation reduction, and
no material latency/cost regression. No GO: at most +1, a decline, material
operational regression, or no target-mechanism effect. One main treatment only;
the specified stop rule applies after its result.

## 10. Future Held-out Decision Rules

No Held-out content was accessed. Future primary comparison uses 79 uncontaminated
cases, excluding `theoremqa_00009`; full frozen 80 is transparency/sensitivity
evidence. Held-out GO is +4 correct with no major reliability or unacceptable
operational regression. Conditional GO is +2/+3 with supportive diagnostic and
operational evidence. No GO is at most +1 or a negative delta.

## 11. Resume Metric Provenance Rule

Future `X → Y` resume metrics may only use the 79-case
`PRIMARY_UNEXPOSED_HELDOUT_METRIC`, not Development, the truncation cohort, or a
materially headline-changing full-80 result.

## 12. What Is Not Yet Decided

No treatment implementation, prompt wording, token setting, thinking setting,
output schema, reasoning budget, post-processing, or retry rule has been selected.

## 13. Integrity / Leakage

All Phase 1C canonical hashes remain valid. Phase 1D frozen input hashes were
snapshotted before this phase. Held-out reads, Reserve reads, and DeepSeek calls
are all zero. Official SR-Agents source remains at
`277fd8d2bbd7d3b81a5cf4ffa6e87e18c7906e4f` with no source or benchmark
modifications and a clean official worktree.

## 14. Recommendation

`READY_FOR_PHASE_1F_MAIN_TREATMENT_DESIGN`

No treatment is implemented in this phase.
