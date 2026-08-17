# SKILLPILOT PHASE 1C DEVELOPMENT BASELINE REPORT

## 1. Status

`SKILLPILOT_PHASE_1C_PASS`

`DEVELOPMENT_BASELINE_FROZEN`

The formal Development baseline completed under the frozen contract. No Failure Analysis, semantic labeling, Treatment design, prompt change, retriever change, Held-out access, or Reserve access occurred.

## 2. Baseline

`B0_BM25_TOP1_DIRECT`

Full 26,262-skill corpus → BM25 top-50 → `topk(k=1)` → `direct` → `deepseek-v4-flash` → official TheoremQA evaluator.

## 3. Population

| Measure | Value |
|---|---:|
| Expected Development cases | 80 |
| Valid inference cases | 80 |
| Evaluated cases | 80 |
| Missing IDs | 0 |
| Duplicate IDs | 0 |
| Manual recoveries | 0 |

The Development working subset preserved the frozen Development ID order and has SHA-256 `dd9904b02fc83e9949bf816ab9dd77690f9e87aee7c49f36014b3394e37218fd`.

## 4. Routing Metrics

| Metric | Value |
|---|---:|
| Recall@1 | 0.5125 |
| Recall@10 | 0.7250 |
| nDCG@10 | 0.615948 |
| Recall@5 | 0.6750 |
| Recall@50 | 0.8750 |
| nDCG@1 | 0.5125 |
| nDCG@5 | 0.600326 |
| nDCG@50 | 0.651161 |

## 5. Product Metric

End-task Accuracy: **61 / 80 = 0.7625**.

The denominator is the frozen 80 Development cases, not a valid-only subset.

## 6. Reliability

| Measure | Value |
|---|---:|
| Completion rate | 1.0000 |
| Logical inference slots | 80 |
| Upstream HTTP attempts | 80 |
| Successful HTTP attempts | 80 |
| API incidents | 0 |
| HTTP 429 | 0 |
| HTTP 5xx | 0 |
| Transport failures | 0 |
| SDK automatic retries | 0 (recoverable) |
| Manual recoveries | 0 |

## 7. Latency

Telemetry captures successful per-logical-case upstream request latency. The aggregation rule was frozen before execution: median via `statistics.median`; p95 via nearest rank `ceil(0.95 × n)` on ascending latencies.

| Metric | Value |
|---|---:|
| Median | 4175.012 ms |
| P95 | 37684.835 ms |
| Mean | 10613.026 ms |

## 8. Tokens

| Metric | Value |
|---|---:|
| Prompt tokens | 204,593 |
| Cache-hit input tokens | 63,232 |
| Cache-miss input tokens | 141,361 |
| Completion tokens | 86,557 |
| Total tokens | 291,150 |
| Mean total tokens / case | 3,639.375 |

## 9. Cost

The frozen 2026-08-15 DeepSeek V4 Flash pricing snapshot was used for both measures.

| Metric | Total | Mean / case |
|---|---:|---:|
| ACTUAL_ESTIMATED_COST | $0.04420355 | $0.00055254 |
| NORMALIZED_NO_CACHE_COST | $0.05287898 | $0.00066099 |

Actual cost prices observed cache-hit/cache-miss/output tokens. Normalized no-cache cost prices all prompt tokens at the frozen cache-miss rate plus output, preserving a comparable future Baseline-versus-Treatment trade-off metric.

## 10. Artifact Integrity

Canonical artifacts are listed in `artifact-manifest.json`; silent replacement is prohibited.

| Artifact | SHA-256 |
|---|---|
| Development subset | `dd9904b02fc83e9949bf816ab9dd77690f9e87aee7c49f36014b3394e37218fd` |
| Retrieval | `5056225f498f59513e5603556de0c11985d91d00c27310ae2d74388e7321282d` |
| Inference | `9d6bd9c3566fb48f2719113a6917987507fa315d2aac624628a788ee7cde196e` |
| Evaluation | `22f3252c4eff5b173af69c54750e2f08619712d2efb6d35e78e98d734af2bd95` |
| Telemetry | `f8b2090fd1da5aab1d10cb03311f2d7874c9d6e3eb385c559c9c92d4242d8739` |
| Deterministic case records | `03c1b1193b2aacc7eda0aada51bfc346d9ccc20795118cb394d079de73eb2747` |
| Baseline summary | `a5a880fd79c932bfe554c4674c4b9014eea880b9042186b1c6ffe27f37bf10ff` |

## 11. Leakage Controls

- Held-out content reads: `0`
- Held-out API calls: `0`
- Reserve content reads: `0`
- Reserve API calls: `0`
- Telemetry credential leak: `0`
- Telemetry prompt/response/reasoning-content leak: `0`

## 12. Repository Integrity

- SR-Agents SHA: `277fd8d2bbd7d3b81a5cf4ffa6e87e18c7906e4f`
- Official SR-Agents worktree: clean
- Official source modifications: `0`
- Benchmark modifications: `0`

## 13. What These Numbers Mean

Recall@1 measures how often the correct skill was activated directly. Recall@10 and nDCG@10 measure whether the needed capability was discoverable near the top of the router’s candidate list. Accuracy measures whether the user task was actually completed after activating the rank-1 skill. Latency, tokens, and the two cost measures quantify the operating burden of this routing strategy.

## 14. Product Conclusion

The B0 baseline is successfully measurable and frozen: it connects skill-routing quality, downstream task completion, reliability, latency, token consumption, and comparable operating cost on the same frozen Development population.

## 15. Recommendation

`READY_FOR_PHASE_1D_DEVELOPMENT_FAILURE_ANALYSIS`

Stop here. Do not inspect or explain individual failures in this phase.
