# SKILLPILOT PHASE 1D DEVELOPMENT FAILURE ANALYSIS REPORT

## 1. Status

`SKILLPILOT_PHASE_1D_PASS`  
`DEVELOPMENT_FAILURE_ANALYSIS_FROZEN`

This is a Development-only analysis of the frozen Phase 1C B0 baseline. It ran no
API calls, inference, baseline reruns, or retrieval experiments.

## 2. Inputs & Integrity

All seven canonical Phase 1C hashes in `phase1c/artifact-manifest.json` match:
Development subset, retrieval, inference, evaluation, telemetry, joined records,
and baseline summary. The joined frozen evidence contains 80 Development records:
61 correct and 19 incorrect. All 19 failures have exactly one deterministic
attribution record.

## 3. Objective Outcome Matrix

### Gold-rank bucket × outcome

| Gold rank | Total | Correct | Incorrect | Accuracy |
| --- | ---: | ---: | ---: | ---: |
| 1 | 41 | 28 | 13 | 0.6829 |
| 2–10 | 17 | 14 | 3 | 0.8235 |
| 11–50 | 12 | 10 | 2 | 0.8333 |
| >50 | 10 | 9 | 1 | 0.9000 |

### Gold Top-1 × correctness

| State | Correct | Incorrect |
| --- | ---: | ---: |
| Gold Top-1 | 28 | 13 |
| Gold not Top-1 | 33 | 6 |

### Gold Top-10 × correctness

| State | Correct | Incorrect |
| --- | ---: | ---: |
| Gold Top-10 | 42 | 16 |
| Gold not Top-10 | 19 | 3 |

### Finish reason × correctness

| Finish reason | Total | Correct | Incorrect | Accuracy |
| --- | ---: | ---: | ---: | ---: |
| stop | 70 | 61 | 9 | 0.8714 |
| length | 10 | 0 | 10 | 0.0000 |

## 4. Failed Case Distribution

The deterministic primary states for all 19 failed outcomes are:

| State | Count |
| --- | ---: |
| D0_GENERATION_TRUNCATED | 10 |
| D1_GOLD_ACTIVE_TASK_FAILED | 8 |
| D2_GOLD_AVAILABLE_NOT_ACTIVE | 1 |
| D3_GOLD_NOT_RETRIEVED | 0 |
| D4_UNRESOLVED_STATE | 0 |

Thus, a Gold Skill was active in 13 of 19 failures (five truncated, eight
normal-stop). Non-truncated objective routing states account for one failure where
Gold was available but not activated and zero where Gold was not retrieved.

## 5. Generation Truncation

Generation truncation is the largest observed failure class: 10/19 failures
(52.63%) and 10/80 Development cases (12.50%). Every length case used exactly
4,096 completion tokens, totaling 40,960 tokens or 47.32% of all 86,557 baseline
completion tokens. Its routing ranks were: rank 1 = 5, ranks 2–10 = 2, ranks
11–50 = 2, and >50 = 1. Median latency was 37,496.24 ms and mean latency was
37,696.43 ms. Extracted answers were empty for 8 cases and non-empty for 2.

These are objective observations only. They do not establish why outputs became
long, and no truncation case is attributed as a routing failure.

## 6. Normal-Stop Semantic Attribution

All nine normal-stop failures were reviewed using only frozen Development evidence.

| Label | All confidence | High / Medium |
| --- | ---: | ---: |
| S1_SKILL_APPLICATION_ERROR | 0 | 0 |
| S2_FINAL_ANSWER_ERROR | 0 | 0 |
| S3_OUTPUT_EXTRACTION_OR_FORMAT_MISMATCH | 2 | 2 |
| S4_ROUTING_SELECTION_FAILURE | 1 | 1 |
| S5_GOLD_SKILL_SCOPE_OR_QUALITY_GAP | 0 | 0 |
| S6_OTHER_MODEL_EXECUTION_FAILURE | 0 | 0 |
| S7_UNRESOLVED | 6 | 4 |

Confidence totals are HIGH = 3, MEDIUM = 4, LOW = 2. The two LOW judgments
remain `UNRESOLVED_FOR_PRODUCT_DECISION`; no speculative root cause is promoted.
Case-level internal evidence is recorded in
`artifacts/development-failure-attribution.jsonl`.

## 7. Routing vs Product Outcome

Accuracy conditional on Gold rank 1 was 28/41 = 0.6829. Accuracy where Gold rank
was not 1 was 33/39 = 0.8462. Failures similarly split 13 at Gold rank 1 versus
6 at all other ranks. This Development sample therefore does not show a monotonic
alignment in which better Gold retrieval rank produces better end-task success.

Recall-style routing metrics and user-task success are distinct measurements. Case
difficulty, parametric model capability, and the usefulness of the provided Skill
are plausible confounders; this analysis does not establish any of them causally.

## 8. Dominant Observed Failure Class

`DOMINANT_OBSERVED_FAILURE_CLASS = GENERATION_TRUNCATED`

## 9. Product Interpretation

For an AI product manager, offline routing quality should not be treated as a
proxy for task completion. The frozen B0 evidence has one high-confidence routing
selection failure, while the larger observed failure surface includes truncation,
two demonstrable scoring/format mismatches, and unresolved cases. Product diagnosis should therefore remain
outcome-led rather than assume the named routing component is the causal bottleneck.

## 10. Risks / Ambiguities

Three normal-stop cases contain internal question/reference or unit/interpretation
ambiguity and remain S7_UNRESOLVED. Two further cases provide only an incorrect
final value, leaving insufficient frozen evidence for a concrete semantic cause.
No conclusion about the cause of truncation is made.

## 11. Leakage

Held-out reads: 0. Reserve reads: 0. DeepSeek API calls: 0.

## 12. Repository Integrity

Official SR-Agents source remains at
`277fd8d2bbd7d3b81a5cf4ffa6e87e18c7906e4f` with no source or benchmark
modifications and a clean official-source worktree.

## 13. Decision

`ROUTING_AS_PRIMARY_BOTTLENECK = NOT_SUPPORTED`  
`PRODUCT_HYPOTHESIS_READINESS = READY`

## 14. Recommendation

`READY_FOR_PHASE_1E_PRODUCT_HYPOTHESIS`

No treatment or implementation solution is proposed in this phase.
