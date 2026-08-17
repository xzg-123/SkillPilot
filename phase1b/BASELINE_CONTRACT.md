# SkillPilot Formal Development Baseline Contract

## Identity and population

`B0_BM25_TOP1_DIRECT` is the sole formal baseline. It is an interpretable lexical routing product: full 26,262-skill corpus → BM25 top-50 → activate rank-1 skill with `topk(k=1)` → `direct` engine → `deepseek-v4-flash` → official TheoremQA evaluator.

Its only population is the frozen 80-ID Development list at `../phase1a/development-ids.json`, in that file's existing order. Build any Development working subset by filtering the official TheoremQA file strictly to those IDs. Do not read or materialize Held-out Validation or Reserve case content.

## Retrieval and inference freeze

- BM25 official default parameters; complete official corpus; top-50 artifact retained.
- No corpus filtering, query expansion, reranking, dense retrieval, Hybrid, or alternate baseline arm.
- `topk(k=1)` consumes the B0 BM25 artifact; engine is `direct`.
- Model is `deepseek-v4-flash` at `https://api.deepseek.com`, one worker, `max_tokens=4096`.
- Thinking is `API_DEFAULT_ENABLED`; effort is `API_DEFAULT_HIGH`.
- DirectEngine's default temperature is recorded as 0.7 but is not tuned. DeepSeek documents that temperature has no effect in thinking mode.

## Runtime and telemetry freeze

Use the Phase 0R Windows recipe, unmodified SR-Agents checkout at `277fd8d2bbd7d3b81a5cf4ffa6e87e18c7906e4f`, and the SkillPilot localhost telemetry proxy identified in `baseline-config.json`. Persist per-attempt telemetry without prompts, responses, Authorization headers, or keys. Cost comparisons use the one frozen pricing snapshot in `../phase0r/telemetry/deepseek-v4-flash-pricing-snapshot.json`.

## Validity and metrics

A formal Development B0 is valid only at 80 expected logical cases, 80 valid unique inference outputs, 80 evaluator records, zero duplicates, zero missing IDs, and zero evaluator failures. Accuracy is `correct / 80`; never use a valid-only denominator.

Primary routing metrics are Recall@1, Recall@10, and nDCG@10. Retain all recoverable official BM25 metrics. Operational reporting includes completion/incident counts, logical and upstream request counts, recoverable SDK retries, latency median/p95/mean, full token totals, mean tokens/case, actual estimated cost, and normalized no-cache cost.

## Retry and incident policy

The installed OpenAI SDK 3.1.0 has effective `max_retries=2`; a logical request can therefore produce up to three upstream attempts. It automatically retries transport/timeout errors and qualifying 408, 409, 429, 5xx, or `x-should-retry=true` responses. Telemetry must expose upstream attempts rather than hide them.

Never retry for a task outcome. At most one manual infrastructure recovery is permitted, with identical configuration and only for IDs lacking a valid model response after the primary run. Current SR-Agents resume treats any complete JSONL line—including an error line—as complete. Do not use `--force`, delete a failed case, or rerun completed IDs to manufacture a complete result. If this limitation prevents the sole recovery from reaching 80/80 valid outputs, declare the baseline `BLOCKED`.

## Cost methodology

`ACTUAL_ESTIMATED_COST` uses cache-hit, cache-miss, and completion counts at frozen snapshot rates. `NORMALIZED_NO_CACHE_COST` prices every prompt token at the cache-miss input rate plus completion tokens at the output rate. Actual cost is operational evidence; normalized no-cache cost is the future Baseline-versus-Treatment product trade-off metric.

## Failure-analysis boundary and sealed splits

Only the completed Development B0 may later support deterministic failure analysis. This contract defines a per-case evidence schema but no semantic failure taxonomy or treatment.

Held-out Validation and Reserve remain sealed. `theoremqa_00009` remains in Held-out with prior-exposure status. Future reporting must show the full frozen 80-case validation result and use an uncontaminated 79-case result as the headline metric. Do not run or inspect either split now.
