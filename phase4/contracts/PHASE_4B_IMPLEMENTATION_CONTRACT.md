# Phase 4B Implementation Contract

Status: `HARDWARE PASS / FROZEN-RUNTIME-LOCK BLOCKED`; prepared on 2026-08-16.

## Scope and isolation

- This directory is an additive Phase 4B boundary. It does not alter `SR-Agents/src/sragents/infer/providers/topk.py` or any frozen earlier-phase artifact.
- No benchmark, model-provider, DeepSeek, evaluation, or Phase 4C execution entry point exists here.
- The adapter consumes only a caller-provided `instance_id` plus ranked skill IDs/scores. It does not load instances, questions, answers, gold labels, or outputs.
- Unit tests use only synthetic strings and synthetic skill IDs. They contain no benchmark examples.

## Retrieval contract

- Upstream: `xiaojinying/SkillSight` at `0e3ac863a161501a46149c46f59ddf7960e2c71f`.
- Embedding model: `Qwen/Qwen3-Embedding-0.6B`; requested full corpus size: 26,262.
- Retrieval parameters: `candidate_k=300`, `lexical_beta=1.0`, final `Top3`.
- `phase4/skillsight/adapter.py` produces the interoperable SR-Agents retrieval JSON record shape (`instance_id`, empty `gold_skill_ids`, `retrieved: [{skill_id, score}]`). It does not run retrieval itself.

## Candidate outcome contract

- Three raw candidate outputs are normalized outcome-blindly: `FINAL_ANSWER:` on final non-empty line, then final `The answer is:` / `Therefore, the answer is`, then final non-empty line.
- Boolean, choices, decimal/scientific scalar numerics, numeric lists, and normalized text are supported. Empty extraction produces `PARSE_FAIL`.
- `3/3` picks raw Candidate 1. `2/3` picks the lower indexed agreeing raw candidate. All other states use `NEEDS_VERIFIER`; two parse failures never form consensus.
- The verifier module only builds a future prompt and parses exactly `CANDIDATE_1`, `CANDIDATE_2`, or `CANDIDATE_3`; malformed output falls back to Candidate 1 with `VERIFIER_FORMAT_FAILURE`. It makes no API calls.

## Certification boundary

The frozen upstream dependency lock is retained byte-for-byte. Runtime SkillSight certification requires those pins to resolve in a compatible isolated interpreter. The Phase 4B feasibility report records the actual result and does not authorize Phase 4C.
