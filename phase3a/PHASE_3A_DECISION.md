# Phase 3A Decision

PHASE_3A_STATUS = PHASE_3A_PASS / READY_FOR_SINGLE_PRO_DEVELOPMENT_RUN

TREATMENT_ID = P3_T1_V4_PRO_MODEL_UPGRADE

ONLY_INTENDED_VARIABLE = deepseek-v4-flash → deepseek-v4-pro

REQUEST_EQUIVALENCE = 80 / 80

DEVELOPMENT_GO_THRESHOLD = >=67/80

DEVELOPMENT_CONDITIONAL_GO_THRESHOLD = 65–66/80

DEVELOPMENT_NO_GO_THRESHOLD = <=64/80

THINKING_POLICY = PRESERVE_BASELINE_API_DEFAULT

REASONING_EFFORT_POLICY = PRESERVE_BASELINE_API_DEFAULT

HELDOUT_READS = 0

RESERVE_READS = 0

UNUSED_CASE_CONTENT_READS = 0

NEW_API_CALLS = 0

NEW_TREATMENT_RUNS = 0

PHASE_3B_AUTHORIZED = YES

The request-equivalence audit passed for all 80 frozen Development cases. The only permitted semantic delta is the model identifier. Baseline returned-model version and system fingerprint were not durably captured; this is an experimental limitation, not a reason to rerun Baseline.
