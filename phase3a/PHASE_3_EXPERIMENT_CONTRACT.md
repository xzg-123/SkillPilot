# Phase 3 Model Capability Upgrade Contract

## Authorized Treatment

TREATMENT_ID = P3_T1_V4_PRO_MODEL_UPGRADE

The only intended variable is model: deepseek-v4-flash → deepseek-v4-pro.

The frozen pipeline is unchanged: full 26,262-skill corpus → BM25 top-50 → topk(k=1) → direct → model → official TheoremQA evaluator. Provider, selected skill, prompt construction, temperature (0.7), max tokens (4096), worker count (1), and retry policy remain frozen.

## Request-Shape Invariants

The Baseline API payload omitted thinking and reasoning_effort; the proposed Pro payload must omit both. It must also omit stop, top_p, tools, response_format, and extra_body, exactly as the Baseline direct request did. No explicit thinking enablement or reasoning-effort parameter is permitted.

## Frozen Development Decision

- GO: at least 67/80 (83.75%), net gain at least +6, and delta at least +7.50 percentage points.
- CONDITIONAL_GO: 65–66/80 (81.25%–82.50%), net gain +4 or +5.
- NO_GO: at most 64/80 (80.00%), net gain at most +3.

The future official run is one Pro Development-80 execution. It must reuse the frozen inputs, top-50 retrieval, and selected top-1 skills. No semantic retry is permitted. At most one non-benchmark synthetic canary is allowed only in Phase 3B, never in Phase 3A.

## Isolation and Stop Rule

HELDOUT_READS = 0; RESERVE_READS = 0; UNUSED_CASE_CONTENT_READS = 0; NEW_API_CALLS = 0; NEW_BASELINE_RUNS = 0; NEW_TREATMENT_RUNS = 0; NEW_EVALUATOR_RUNS = 0.

If the future outcome is GO or CONDITIONAL_GO, stop Development optimization and prepare a separate Held-out contract. If NO_GO, permit at most one Development-only paired attribution and then stop Phase 3; no second model treatment is authorized.
