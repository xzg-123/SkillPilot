# Phase 2A Accuracy Failure Opportunity Audit Contract

## Scope and isolation

This is an offline, read-only audit of the frozen Phase 1 Development Baseline
(`B0_BM25_TOP1_DIRECT`) artifacts.  It may create only Phase 2A audit outputs.
It will not invoke a model, network service, baseline, treatment, or evaluator.
Held-out, Reserve, and unused-case content are out of scope.

## Attribution unit and order

Each of the 19 baseline failures is attributed from Baseline-only evidence before
any Phase 1I transition is joined.  One primary mechanism is required; secondary
tags retain non-primary observations.  A Phase 1I transition is diagnostic-only
and cannot determine the primary mechanism.

## Frozen primary taxonomy

Exactly one of the following values is used:

- `RETRIEVAL_COVERAGE_FAILURE`
- `SKILL_SELECTION_FAILURE`
- `SKILL_APPLICATION_FAILURE`
- `CORE_REASONING_FAILURE`
- `FINAL_ANSWER_FAILURE`
- `INSTRUCTION_FOLLOWING_FAILURE`
- `TRUNCATION_DOMINANT_FAILURE`
- `EVALUATION_OR_BENCHMARK_EDGE`
- `INSUFFICIENT_EVIDENCE`

No taxonomy revision was made.

## Decision rules

The audit follows the required failure-transition order: available sufficient
candidate information; selected-skill relevance/sufficiency; correct skill use;
mathematical/logical correctness; final-answer fidelity; output compliance; then
truncation, benchmark edge, or insufficient evidence.  Gold rank alone never
establishes routing failure.  `TRUNCATION_DOMINANT_FAILURE` requires a length
finish plus credible, already-visible correct progress; otherwise truncation is
only `TRUNCATION_ASSOCIATED`.  `EVALUATION_OR_BENCHMARK_EDGE` requires a concrete
frozen semantic, reference, or notation conflict.  Ambiguous evidence is
`INSUFFICIENT_EVIDENCE`.

Only `HIGH` and `MEDIUM` confidence records may contribute to intervention
opportunity.  A candidate family must have a runtime-observable activation rule
independent of gold answers, official evaluation, and whether the case failed.

## Product decision gates

A future single Main Treatment requires multiple high/medium-confidence failures,
meaningful coverage, one causal lever, runtime implementability without oracle
data, controlled pass exposure, and a clean one-variable experiment.  This audit
does not define or implement a Treatment.

## Frozen policies

`THINKING_POLICY = PRESERVE_API_DEFAULT_ENABLED`.

`HELDOUT_READS = 0`; `RESERVE_READS = 0`; `NEW_API_CALLS = 0`;
`NEW_TREATMENT_RUNS = 0`.
