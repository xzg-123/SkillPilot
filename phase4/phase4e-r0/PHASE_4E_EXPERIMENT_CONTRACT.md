# Phase 4E rapid capability activation architecture pre-registration

## Historical preservation

Phase 4C remains permanently preserved. Its SkillSight path stopped before
Design semantic exposure because full-corpus local preprocessing was
operationally infeasible. `ARCHITECTURE_OUTCOME = NOT_OBSERVED`; this is not an
accuracy NO_GO.

## Hypothesis and frozen factorial

End-task accuracy may be limited by BM25 rank-1 skill exposure and/or
single-generation instability. The four and only four arms are B0/B1/B2/B3 as
recorded in `phase4e-arm-manifest.json`.

## Dataset and isolation

The frozen Architecture Design40 hash is
`d9eb08b1b64547c5c5bf0302fa2a536af20128f6593fad80c4a4da2deaf19117`.
R0 reads no Design, Development80, Held-out79, Reserve40, or Sealed427
semantics. The existing Development80, Primary Held-out79, Reserve40, and
Sealed427 populations remain unopened.

## Winner and development gate

An experimental arm is Design-eligible only at official net gain >= +3 / 40
(>=7.5 pp) relative to B0. Among eligible arms: highest accuracy, lower
same-tariff normalized cost, lower median latency, then lower complexity
(B1 < B2 < B3). Otherwise `PHASE_4E_DESIGN_NO_GO`.

Development compares only frozen B0 and the single Design winner. Formal GO:
winner accuracy >=67/80 and paired net gain >=+4. Conditional GO: >=66/80 and
paired net gain >=+3; it cannot authorize Primary Held-out79. Neither gate is
executed by R0.

## Metrics

Official accuracy; paired transitions; mechanically supported gold-skill
Exposure@1/@3 only; consensus/verifier diagnostics; tokens/cost/latency;
truncation, API errors, retries, incomplete outputs, and evaluator completeness.

## Stop rule

R0 is pre-Design only. No API call, evaluator, Design inference, Development,
Held-out, Reserve, Sealed, or Phase 4E Design execution is authorized.
