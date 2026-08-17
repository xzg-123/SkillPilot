# Phase 4E frozen execution reliability contract

Only B2 and B3 invoke this module. They make exactly three independent
`deepseek-v4-flash` generations with identical frozen settings and exact shared
BM25 context. The pre-existing answer normalizer produces outcome-blind values.

- 3/3 equal: select Candidate 1 raw output.
- Exact 2/3 equal: select the lowest-index agreeing raw candidate.
- Otherwise: invoke exactly one frozen verifier.

The verifier sees the original question, exact skill context, raw candidates,
and normalized forms, but can reply only `CANDIDATE_1`, `CANDIDATE_2`, or
`CANDIDATE_3`. Invalid syntax falls back to Candidate 1. It must not create a
fourth answer. There is no semantic retry.
