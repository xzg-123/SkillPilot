# Phase 3A — Model Upgrade Contract & Request Equivalence Audit

## 1. What was done

Created the Phase 3 contract, baseline identity audit, source manifest, and an offline 80-case normalized Pro request manifest. No API request, canary, inference, evaluator, or retrieval run occurred.

## 2. Why model upgrade is a new independent Phase

Phase 2A found no strong single intervention in the evidence-driven pipeline space. Phase 3 is separately authorized to test one product variable: base-model capability.

## 3. Frozen Baseline

B0 is 61/80 (76.25%): full 26,262-skill corpus → BM25 top-50 → topk(k=1) → direct → DeepSeek V4 Flash → official evaluator. All pipeline parameters remain frozen.

## 4. Phase 2A boundary

Phase 2A remains unchanged: PHASE_2A_PASS / NO_STRONG_SINGLE_INTERVENTION_OPPORTUNITY and no Phase 2 Main Treatment. That conclusion does not prohibit this independently authorized model-upgrade experiment.

## 5. Pro Treatment definition

P3_T1_V4_PRO_MODEL_UPGRADE changes only deepseek-v4-flash to deepseek-v4-pro.

## 6. Exact request-diff audit

Observed artifact evidence: the Phase 1G request witness records 80 unique baseline requests with equal message/shared-payload hashes and ABSENT_API_DEFAULT thinking state. Frozen policy: Pro retains all fields and omissions, including absent thinking and reasoning_effort. Future hypothesis: any accuracy difference can therefore be interpreted as model capability subject to normal API-version limitations.

## 7. 80-case request-equivalence result

80 / 80 REQUEST_EQUIVALENCE_PASS. Each case retains its message hash, input hash, retrieval top-50 hash, selected top-1 skill ID/content hash, temperature, token cap, endpoint, and execution policy. Every proposed request has only model as an intentional semantic delta.

## 8. Baseline model identity evidence

The requested model string, endpoint, timestamps, and request-level settings are durable. Returned model identifier, underlying version, and system fingerprint were not retained: BASELINE_MODEL_VERSION_NOT_DURABLY_IDENTIFIED.

## 9. Frozen Development thresholds

GO is >=67/80; CONDITIONAL_GO is 65–66/80; NO_GO is <=64/80. Future paired recoveries, regressions, and net gain are explanatory diagnostics; end-task accuracy remains primary.

## 10. Future retry/preflight policy

Phase 3A authorizes no calls. Phase 3B may make at most one synthetic non-benchmark canary, then one official Development-80 Pro run. No semantic retries are permitted.

## 11. Cost normalization policy

Baseline historical actual cost is $0.0442035496. Pro historical cost is unavailable until execution. A common official price schedule covering both models must be captured before calculating normalized costs; Phase 3A performs no price lookup and spends $0.

## 12. Held-out/Reserve isolation

HELDOUT_READS = 0; RESERVE_READS = 0; UNUSED_CASE_CONTENT_READS = 0.

## 13. Risks and limitations

The frozen baseline did not retain returned model version or system fingerprint. Pricing can change and is not yet normalized across Flash and Pro. These are documented limitations, not justification for a baseline rerun.

## 14. PASS/BLOCKED status

PHASE_3A_PASS / READY_FOR_SINGLE_PRO_DEVELOPMENT_RUN.

## 15. Recommended next action

Product review, then proceed only under the frozen Phase 3B preflight and one-run execution contract. Do not inspect Held-out, Reserve, or Unused content.
