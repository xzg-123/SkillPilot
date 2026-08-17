# Phase 2A Accuracy Failure Opportunity Audit

## 1. What was done

Performed an offline, read-only causal opportunity audit of the 19 frozen Development Baseline failures. No model, API, evaluator, baseline, or treatment was run.

## 2. Why Phase 2A was performed

To test whether one concentrated, runtime-implementable, low-blast-radius accuracy intervention is justified before authorizing a new Treatment.

## 3. Source artifacts and integrity

The integrity gate passed: 80 unique Development cases, 61 official passes, 19 official failures, and recoverable inference, evaluation, retrieval, and telemetry records. Durable hashes are in phase2a-source-manifest.json. HELDOUT_READS = 0; RESERVE_READS = 0.

## 4. 19-case attribution results

| Case | Primary mechanism | Confidence | Product intervenability |
| --- | --- | --- | --- |
| theoremqa_00609 | INSUFFICIENT_EVIDENCE | LOW | LOW |
| theoremqa_00091 | EVALUATION_OR_BENCHMARK_EDGE | HIGH | NONE |
| theoremqa_00119 | EVALUATION_OR_BENCHMARK_EDGE | HIGH | NONE |
| theoremqa_00736 | INSUFFICIENT_EVIDENCE | LOW | LOW |
| theoremqa_00347 | INSUFFICIENT_EVIDENCE | LOW | LOW |
| theoremqa_00446 | EVALUATION_OR_BENCHMARK_EDGE | HIGH | NONE |
| theoremqa_00687 | SKILL_SELECTION_FAILURE | HIGH | HIGH |
| theoremqa_00239 | INSUFFICIENT_EVIDENCE | LOW | LOW |
| theoremqa_00284 | EVALUATION_OR_BENCHMARK_EDGE | HIGH | NONE |
| theoremqa_00568 | INSUFFICIENT_EVIDENCE | LOW | LOW |
| theoremqa_00431 | INSUFFICIENT_EVIDENCE | LOW | LOW |
| theoremqa_00258 | TRUNCATION_DOMINANT_FAILURE | HIGH | HIGH |
| theoremqa_00522 | INSUFFICIENT_EVIDENCE | LOW | LOW |
| theoremqa_00142 | EVALUATION_OR_BENCHMARK_EDGE | HIGH | NONE |
| theoremqa_00465 | EVALUATION_OR_BENCHMARK_EDGE | HIGH | NONE |
| theoremqa_00463 | INSUFFICIENT_EVIDENCE | LOW | LOW |
| theoremqa_00019 | INSUFFICIENT_EVIDENCE | LOW | LOW |
| theoremqa_00570 | INSUFFICIENT_EVIDENCE | LOW | LOW |
| theoremqa_00302 | EVALUATION_OR_BENCHMARK_EDGE | HIGH | NONE |

The structured evidence records preserve the selected-skill text, raw completion, telemetry, evidence references, Baseline-only attribution, and only then the secondary Phase 1I transition. The pre-join snapshot is phase2a-baseline-primary-attribution-freeze.jsonl.

## 5. Failure mechanism distribution

- Evaluation/benchmark edge: 7 HIGH.
- Skill-selection failure: 1 HIGH.
- Truncation-dominant failure: 1 HIGH.
- Insufficient evidence: 10 LOW, including nine length-finished records without enough visible text to establish a correct pre-truncation path.

Observed evidence: seven records contain concrete reference, notation, or evaluator conflicts. Causal interpretation: they are not evidence for a product accuracy Treatment. Product hypothesis: none is warranted from those edges.

## 6. Product-intervenable opportunity

Only two High-confidence product-facing records remain, and they have different mechanisms. The selection failure has concrete alternative-skill evidence but only one instance. The terminal truncation case has a correct visible calculation path but also only one instance. Neither clears the multiple-case or meaningful-coverage gates.

## 7. Pass-control blast-radius analysis

The cap-based terminal-recovery proxy matches 10 failures and 0 passes, but just one failure has causal evidence that it would help. The coarse retrieval-relevance proxy matches 2 failures and 20 of 61 passes. These are exposure counts, not regression-rate estimates.

## 8. Routing reopen decision

ROUTING_REOPEN = NO. One HIGH-confidence selection failure is insufficient to overturn the frozen Phase 1D routing conclusion. Its coarse runtime proxy would touch 20 correct controls.

## 9. Thinking policy

THINKING_POLICY = PRESERVE_API_DEFAULT_ENABLED. Phase 1's 15 regressions versus 4 recoveries rule out global thinking disable as a Phase 2 candidate.

## 10. Recommended single intervention family, if any

None. NO_STRONG_SINGLE_INTERVENTION_OPPORTUNITY.

## 11. Risks and evidence limitations

The retained completion text is absent or insufficient for nine capped failures. The audit does not infer unobserved continuations. Benchmark-edge records are kept separate from product failure evidence to avoid evaluator gaming.

## 12. Phase status

PHASE_2A_STATUS = PHASE_2A_PASS with MAIN_TREATMENT_AUTHORIZED = NO.

## 13. Recommended next step

Stop before Phase 2B and conduct product review. Do not implement or run a new Treatment from this audit.
