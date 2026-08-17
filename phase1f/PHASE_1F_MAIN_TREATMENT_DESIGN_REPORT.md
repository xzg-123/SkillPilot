# SKILLPILOT PHASE 1F MAIN TREATMENT DESIGN REPORT

## 1. Status

`SKILLPILOT_PHASE_1F_PASS`  
`MAIN_TREATMENT_FROZEN`

## 2. Treatment

`T1_NON_THINKING_EXECUTION`: DeepSeek V4 Flash with
`extra_body={"thinking":{"type":"disabled"}}`.

## 3. Single Variable

Thinking changes from B0 `API_DEFAULT_ENABLED` to explicitly disabled. No other
model-behavior configuration is intentionally changed.

## 4. Product Mechanism

T1 tests the H1 hypothesis that executing the same activated Skill without the
thinking phase may reduce observed generation-budget exhaustion and permit a usable
final answer. It may affect truncation, accuracy, tokens, latency, and operating
cost; it makes no pre-result claim that accuracy will improve.

## 5. Why This Treatment

It directly targets post-activation execution budget, preserves retrieval, selected
Skills, prompt, benchmark, evaluator, and model identity, and is a reversible
single-variable intervention with measurable product trade-offs.

## 6. Rejected Alternatives

Increasing/decreasing `max_tokens`, prompt concision, `reasoning_effort` variants,
retrieval/reranking changes, and Progressive Disclosure are rejected for this
experiment because they respectively mask or mechanically create truncation,
introduce prompt confounding, are non-meaningful on DeepSeek V4, contradict the
frozen routing conclusion, or change the architecture. They are not universally
rejected.

## 7. Frozen Equivalence Conditions

The 80 Development IDs, frozen Phase 1C retrieval artifact, Top-1 selected Skill,
direct semantics, model, `max_tokens=4096`, prompt, Skill content, corpus,
evaluator, workers=1, pricing, and telemetry methodology remain unchanged. Routing
is reused, not rerun; Recall@1, Recall@10, and nDCG@10 remain 0.5125, 0.7250, and
0.615948 by construction.

## 8. Implementation Path

Phase 1G will create one SkillPilot-owned external SR-Agents plugin module and
register one non-thinking direct engine through the official `--plugin` loader.
It will retain DirectEngine's prompt, tool-loop, result, and request construction
and add only the frozen DeepSeek `extra_body`. A synthetic, no-network recording-
client test must prove request-shape equivalence before any API run. No code is
implemented in this design phase.

## 9. Metrics / GO Rules

The headline remains 80-case `END_TASK_ACCURACY`: GO >=65/80; Conditional GO 63/80
or 64/80 with supportive truncation and operational evidence; No GO <=62/80 or the
frozen Phase 1E conditions. Diagnostic baseline truncation count is 10. Track
finish reasons, completion and total tokens, latency median/p95/mean, and actual
and normalized cost. The ten D0 cases are diagnostic only.

## 10. Risks

Both arms pass `temperature=0.7`. DeepSeek treats it as non-operative in B0
thinking mode, whereas it may be operative in T1 non-thinking mode. The value is
preserved and not tuned, but this is an interpretation limitation of the treatment
comparison. No second temperature arm is permitted.

## 11. Integrity / Leakage

Phase 1C canonical hashes and Phase 1D/1E frozen input hashes are unchanged. No
DeepSeek calls, treatment runs, Held-out reads, or Reserve reads occurred. Official
SR-Agents source remains at `277fd8d2bbd7d3b81a5cf4ffa6e87e18c7906e4f` with no
source or benchmark modifications and a clean official worktree.

## 12. Recommendation

`READY_FOR_PHASE_1G_TREATMENT_IMPLEMENTATION_GATE`

No API call or Treatment execution occurred in this phase.
