# Phase 3B — Single V4-Pro Development Run

## 1. What was run

One synthetic non-benchmark canary and exactly one Development-80 V4-Pro inference pass were run, followed by one frozen official local TheoremQA evaluation. The canary passed; the inference integrity gate passed 80/80.

## 2. Why this was a single-variable model experiment

The Phase 3A 80-case request-equivalence audit was reused. The sole semantic change was model identity from Flash to Pro. Thinking and reasoning-effort fields remained absent.

## 3. Canary / execution integrity

The canary returned a valid completion and used no benchmark content. Development produced 80 unique Pro outputs, 80 HTTP 200 telemetry rows, one attempt per logical case, no retries, and frozen selected-skill equality.

## 4. Pro end-task Accuracy

Observed result: 60/80 = 75.00%.

## 5. Paired recoveries and regressions

Recoveries: 2. Regressions: 3. Net gain: -1. The identity 61 + net gain = 60 was verified.

## 6. Effect size vs frozen Baseline

Observed accuracy delta: -1 cases / -1.25 percentage points. This is below the pre-frozen 65/80 Conditional-GO floor.

## 7. Truncation

Baseline had 10 length finishes; Pro had 14. This is an operational observation, not a replacement for the accuracy decision.

## 8. Latency

Pro median / mean / P95 latency: 9500.013 / 16208.136 / 45926.819 ms. Baseline: 4175.012 / 10613.026 / 37684.835 ms.

## 9. Token usage

Pro total tokens: 320768; prompt: 204593; completion: 116175. Baseline total: 291150.

## 10. Cost comparison

Pro historical actual cost under the pre-execution Pro tariff snapshot: $0.16533344. Same-tariff normalized costs: Baseline $0.16430254, Pro $0.19007020, multiplier 1.157x.

## 11. Product quality-cost interpretation

Observed: Pro costs more on this run and has lower measured Development accuracy. Frozen policy: accuracy alone determines the status; operational metrics are secondary.

## 12. Experimental limitations

The Baseline API response version/fingerprint was not historically retained. This does not affect the frozen single-variable request audit, but limits exact backend-version attribution.

## 13. GO / CONDITIONAL_GO / NO_GO

PHASE_3B_NO_GO. This follows the pre-frozen thresholds mechanically.

## 14. Exact authorized next step

Stop Phase 3. Do not run Pro again, Flash Max, prompt/retriever/framework changes, or Held-out. Any Development-only paired attribution requires a separately authorized step.
