# SkillPilot Phase 1D Failure Analysis Contract

## Scope and frozen inputs

This is a Development-only, post-hoc analysis of the frozen Phase 1C B0 baseline.
The canonical inputs are listed in `phase1c/artifact-manifest.json`. They must be
verified by SHA-256 before analysis and must not be replaced or regenerated.

No DeepSeek/API calls, inference, baseline reruns, retrieval experiments, prompt or
token changes, treatment design, Held-out access, or Reserve access are permitted.

## Deterministic attribution order

Only records with `correct = false` are failure cases. Apply the following rules in
order from the frozen joined objective evidence:

| State | Rule | Interpretation |
| --- | --- | --- |
| `D0_GENERATION_TRUNCATED` | `finish_reason == "length"` | Primary state is truncation. Record routing metadata only as secondary evidence. |
| `D1_GOLD_ACTIVE_TASK_FAILED` | not D0; `gold_rank == 1` | Gold Skill was active and the normally completed task failed. This is not itself a semantic misuse claim. |
| `D2_GOLD_AVAILABLE_NOT_ACTIVE` | not D0; `2 <= gold_rank <= 50` | Gold Skill was retrieved but not activated by top-1 selection. |
| `D3_GOLD_NOT_RETRIEVED` | not D0; `gold_rank == ">50"` | Gold Skill was outside the frozen Top-50 pool. |
| `D4_UNRESOLVED_STATE` | otherwise | Objective metadata cannot support another deterministic state. |

`semantic_review_required` is true only for normal-stop failures. All D0 cases have
`semantic_primary_label = NOT_APPLICABLE` and no semantic root-cause inference.

## Semantic labels and confidence

Only the nine normal-stop failures may receive exactly one S1--S7 label:
`S1_SKILL_APPLICATION_ERROR`, `S2_FINAL_ANSWER_ERROR`,
`S3_OUTPUT_EXTRACTION_OR_FORMAT_MISMATCH`, `S4_ROUTING_SELECTION_FAILURE`,
`S5_GOLD_SKILL_SCOPE_OR_QUALITY_GAP`, `S6_OTHER_MODEL_EXECUTION_FAILURE`, or
`S7_UNRESOLVED`.

Judgments must cite internal frozen case evidence. Confidence is `HIGH`, `MEDIUM`,
or `LOW`; only HIGH/MEDIUM judgments contribute to the product root-cause
distribution. LOW remains `UNRESOLVED_FOR_PRODUCT_DECISION`.

## Reporting rule

This phase reports observed evidence and product-problem class only. It makes no
treatment recommendation or implementation proposal.
