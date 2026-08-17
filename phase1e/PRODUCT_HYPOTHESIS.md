# SkillPilot Product Hypothesis Freeze — Phase 1E

## Product problem

`PRODUCT_PROBLEM_ID = P1_SKILL_EXECUTION_BUDGET_FAILURE`

The B0 baseline can frequently retrieve and activate a relevant capability, but
frozen Development task success is not determined by retrieval rank alone. The
largest observed failure class is generation truncation: 10 of 19 failed tasks.
This is an observed downstream reliability problem after capability activation:
an Agent may consume excessive generation budget before reaching a usable final
answer. The evidence establishes the observable failure mode, not the mechanism
causing long reasoning.

## Main product hypothesis

`HYPOTHESIS_ID = H1_SKILL_EXECUTION_BUDGET`

A minimal intervention that makes execution of an activated Skill more focused
and budget-efficient, without changing retrieval quality, model identity,
benchmark, or evaluator, should reduce generation-truncation failures and improve
downstream task success while improving or preserving latency and token/cost
efficiency.

This is a product hypothesis, not an implementation specification.

## Explicit non-claims

- Recall@1 is not the target metric.
- Wrong routing did not thereby cause truncation.
- A longer token limit is not claimed to solve the problem.
- Thinking mode is not claimed to be inherently bad.
- A reduction in truncation is not claimed to make every affected case correct.
- Causality has not yet been established; the hypothesis requires experimental validation.

## Measurement and cohort rules

The primary diagnostic cohort is the ten Development records frozen as
`D0_GENERATION_TRUNCATED`, but formal aggregate comparison remains 80 versus 80.
The primary metric is `END_TASK_ACCURACY`; B0 is 61/80 (76.25%). The diagnostic
metric is `GENERATION_TRUNCATION_COUNT`, defined as the count of Development
logical cases whose `finish_reason` is `length`; B0 is 10.

The formal comparison preserves the frozen Phase 1C BM25 retrieval artifact.
Recall@1, Recall@10, and nDCG@10 are therefore identical by construction; a
retrieval-modifying future experiment is not H1.

## Guardrails and decision policy

Completion rate must remain 80/80. Track API incidents; normalized no-cache cost;
latency median, p95, and mean; and prompt, completion, total, and mean-per-case
tokens. No material infrastructure blocker or material latency/token/cost
regression is acceptable.

Development GO requires at least 65/80 correct (+4) and completion 80/80.
Conditional GO is 63/80 or 64/80 (+2/+3), a clear truncation reduction, and no
material latency/cost regression. No GO applies for an improvement of at most one
case, declining accuracy, material operational regression, or no effect on the
target execution-budget behavior.

Only one main treatment is permitted. After GO or Conditional GO, freeze it and
proceed to held-out validation. After No GO, perform one Development-only failure
attribution; only a clearly demonstrated small implementation/mechanism bug may
justify one tiny fallback.

## Future held-out policy

No Held-out content is read in this phase. Future primary comparison uses the
uncontaminated 79-case population, excluding only `theoremqa_00009`; full frozen
Held-out 80 remains transparency/sensitivity evidence. Held-out GO requires at
least +4 correct on 79, no major completion/reliability regression, and no clearly
unacceptable operational regression. Conditional GO is +2/+3 with supportive
truncation and operational improvement. No GO is at most +1 or a negative accuracy
delta. These thresholds are frozen before Held-out results.

Any future resume metric `X → Y` must use only the
`PRIMARY_UNEXPOSED_HELDOUT_METRIC` 79-case comparison, never Development, the
truncation cohort, or a headline materially changed by the exposed 80th case.

## Undecided

No treatment implementation, prompt wording, token setting, thinking setting,
output schema, reasoning-budget number, post-processing, or retry rule is selected
in this phase.
