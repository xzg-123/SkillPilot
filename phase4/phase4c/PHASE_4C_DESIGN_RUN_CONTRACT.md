# Phase 4C Design Run Contract

Frozen before the first Architecture Design40 semantic access.

- Population: exact 40 IDs derived by `skillpilot-phase4-architecture-v2::unused-v1::`, SHA-256 `d9eb08b1b64547c5c5bf0302fa2a536af20128f6593fad80c4a4da2deaf19117`.
- B0: official BM25 Top1 + SR-Agents direct + one `deepseek-v4-flash` request.
- A1: SkillSight Top3 + otherwise identical single direct request.
- A2: B0 retrieval + exactly three independent direct candidates + frozen consensus/verifier.
- A3: A1 retrieval + exactly three independent direct candidates + frozen consensus/verifier.
- Model request: API default thinking (no explicit thinking field), temperature 0.7, max_tokens 4096, single worker, OpenAI SDK default `max_retries=2`; semantic retries are prohibited.
- SkillSight: Qwen/Qwen3-Embedding-0.6B, candidate_k 300, lexical_beta 1.0, Top3, full 26,262 corpus. Document batch fallback is only 4 → 2 → 1 for true CUDA OOM.
- Generation artifacts for all four arms are frozen before invoking the official evaluator. Phase 4C must stop after the decision; Development80 is out of scope.
