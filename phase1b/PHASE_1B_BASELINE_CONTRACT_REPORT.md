# SKILLPILOT PHASE 1B BASELINE CONTRACT REPORT

## 1. Status

`SKILLPILOT_PHASE_1B_PASS`

`BASELINE_CONTRACT_FROZEN`

No formal baseline, retrieval, inference, evaluation, DeepSeek request, Failure Analysis, or Treatment work ran in this phase.

## 2. Baseline Definition

`B0_BM25_TOP1_DIRECT`

This is the one formal baseline arm: complete 26,262-skill corpus → BM25 top-50 → `topk(k=1)` → `direct` → `deepseek-v4-flash` → official TheoremQA evaluator. It deliberately uses the simplest mature lexical router, enabling a clear product question: does selecting one retrieved capability allow the user task to complete?

## 3. Development Population

- Source: `../phase1a/development-ids.json`
- Frozen population: 80 Development IDs, in the already frozen file order
- Required working-subset rule: filter the official TheoremQA instance file strictly to these 80 IDs
- Extra / missing IDs permitted: `0 / 0`

Held-out Validation and Reserve are not baseline population and remain sealed.

## 4. Frozen Model Configuration

- Model: `deepseek-v4-flash`
- API base: `https://api.deepseek.com`
- Thinking mode: `API_DEFAULT_ENABLED`
- Reasoning effort: `API_DEFAULT_HIGH`
- Workers: `1`
- Max tokens: `4096`
- DirectEngine temperature: `0.7`, recorded only; no tuning
- SR-Agents SHA / version: `277fd8d2bbd7d3b81a5cf4ffa6e87e18c7906e4f` / `1.0.1`
- Python / OpenAI SDK / uv: `3.10.11` / `3.1.0` / `0.12.4`
- Runtime recipe: Phase 0R frozen Windows recipe
- Telemetry proxy SHA-256: `07341E8EBFFECD5F1CBBE2E25201FE6E5AF47327DDCF65B54B132D976BF3388F`

## 5. Frozen Retrieval / Routing Configuration

- Retriever: BM25, official default parameters, unmodified
- Corpus: complete official 26,262-skill corpus
- Retrieval depth: top-50; persist full top-50 artifact
- Provider: `topk`, `k=1`
- Engine: `direct`

No no-skill, Oracle, LLM selection, Progressive Disclosure, BGE, Hybrid, reranking, query expansion, corpus filtering, or second baseline arm is allowed.

## 6. Metrics

- **Primary Product Metric:** end-task accuracy = `correct / 80`
- **Primary Routing Metrics:** Recall@1, Recall@10, nDCG@10
- **Additional recoverable routing metrics:** Recall@5, Recall@50, nDCG@1, nDCG@5, nDCG@50
- **Operational guardrails:** completion rate; API incidents; logical and upstream request counts; recoverable SDK retries; manual recovery count; median/p95/mean latency; token totals and mean per case.

Formal validity requires 80/80 valid unique inference outputs, 80/80 evaluator records, zero duplicates, zero missing IDs, and zero evaluator failures. Incorrect outcomes remain in the denominator.

## 7. Cost Methodology

Both B0 and every future treatment must use the frozen pricing snapshot at `../phase0r/telemetry/deepseek-v4-flash-pricing-snapshot.json`.

- `ACTUAL_ESTIMATED_COST`: actual cache-hit input + cache-miss input + output token pricing.
- `NORMALIZED_NO_CACHE_COST`: every prompt token at the cache-miss rate plus output pricing.

Actual cost is operational evidence. Normalized no-cache cost is the formal future Baseline-versus-Treatment trade-off metric.

## 8. Retry / Incident Policy

Read-only audit confirms installed OpenAI SDK 3.1.0 uses effective `max_retries=2`: one logical request can create up to three upstream attempts. Automatic retry covers connection/transport and timeout exceptions, plus qualifying HTTP 408, 409, 429, 5xx, or `x-should-retry=true` responses. Telemetry must expose those attempts.

Never retry for a task outcome. One manual infrastructure recovery is allowed only for an ID with no valid model response, using identical configuration and only incomplete work. Current SR-Agents resume considers a complete JSONL error row completed; do not use `--force`, delete an error case, or rerun completed IDs. If that limitation prevents 80/80 valid outputs, the baseline is `BLOCKED`.

## 9. Held-out Policy

- Full frozen Held-out denominator: `80`
- Primary uncontaminated Held-out denominator: `79`
- Prior-exposed ID: `theoremqa_00009`

The ID remains in Held-out; it is neither moved nor replaced. Future validation reports must retain the 80-case full frozen metric and use the unexposed 79-case metric for headline/resume claims. Reserve remains sealed.

## 10. Leakage Controls

- Baseline contract references the Development ID manifest only.
- Held-out and Reserve content reads: `0`.
- No new DeepSeek calls: `0`.
- No new retrieval, inference, or evaluation artifacts: `0`.
- Per-case schema is Development-only and freezes evidence fields without semantic failure labels.

## 11. Repository Integrity

- Official SHA: `277fd8d2bbd7d3b81a5cf4ffa6e87e18c7906e4f`
- Official worktree: clean
- Official source modifications: `0`
- Benchmark modifications: `0`

## 12. Product Meaning

B0 separates two parts of the product value chain without adding experimental complexity: routing metrics show whether the needed capability was found and ranked, while end-task accuracy shows whether the activated capability actually led to user-task completion. The same per-case records add latency, token consumption, and two cost views, allowing a later single treatment to be judged on outcome and operating trade-offs together.

## 13. Recommendation

`READY_FOR_PHASE_1C_DEVELOPMENT_BASELINE`

Stop here. Do not run the formal baseline in this phase.
