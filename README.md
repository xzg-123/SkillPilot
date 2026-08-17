# SkillPilot

**A product decision portfolio for skill-retrieval-augmented AI agents.**

SkillPilot asks a practical product question: when an AI agent can access a
large skill library, which interventions improve task success without silently
trading accuracy for operational metrics? It is an independent experimental
layer over [SRA-Bench / SR-Agents](https://github.com/oneal2000/SR-Agents),
not a reimplementation or a claim of authorship of that upstream work.

> **Frozen-record notice:** this repository publishes the results as they were
> frozen. No baseline, split, metric, evaluation result, or artifact was
> changed or rerun during publication cleanup.

## Project Overview

The project evaluates a retrieval-augmented agent on TheoremQA using the
upstream SRA-Bench skill corpus. The product focus is not a leaderboard-only
gain: it is whether retrieval, routing, generation, or model selection creates
a repeatable, low-blast-radius path to higher end-task accuracy.

## Problem

Large agent skill libraries increase capability coverage but create a product
risk: the agent may retrieve a plausible skill, route poorly, overfill its
context, or fail to execute the answer. A retrieval metric alone cannot tell
whether the customer-facing task succeeds. SkillPilot therefore treats
end-task accuracy as primary and retrieval, latency, token use, cost,
truncation, and paired regressions as diagnostic guardrails.

## Why Skill Retrieval

Skills externalize reusable procedures so an agent need not rediscover every
method in context. At 26K+ candidates, relevance and discriminative routing
become product constraints: more available skills can also mean more
near-duplicates and more irrelevant context.

## Product Goal

Increase correct end-task completion while preserving evaluation integrity and
avoiding an accuracy regression. A treatment is not considered shippable just
because it reduces latency, cost, or truncation; it must clear a pre-specified
accuracy and paired-comparison decision gate.

## Architecture

```text
User task
  → retrieve candidates from 26,262 skills (BM25 top-50)
  → route/select the active skill (top-1 in the Phase 1 baseline)
  → execute with the task model
  → parse and evaluate against the frozen benchmark protocol
  → inspect accuracy, retrieval, reliability, cost, latency, truncation,
    and paired transitions before a product decision
```

## 26K+ Skills Scale

SRA-Bench is designed for retrieval over a large skill corpus with manually
constructed gold skills and web-collected distractors across multiple task
families. This project uses the upstream corpus without redistributing it. See
[ATTRIBUTIONS.md](ATTRIBUTIONS.md) for source and license handling.

## Retrieval → Routing → Skill Execution → Evaluation Workflow

The baseline pipeline was: full corpus → candidate retrieval → active-skill
routing → direct execution → frozen local evaluation. Every treatment used a
pre-registered contract, isolated split, execution-integrity gate, and paired
comparison to the corresponding baseline.

## My Role

I framed the decision problem, defined primary and guardrail metrics, froze
splits and contracts, designed the baseline and treatments, audited failures,
set go/no-go thresholds, and documented the product decision. I also created
the original integration boundary and test contracts for the Phase 4
feasibility work. Upstream benchmark/toolkit authors retain credit for their
code and data.

## AI / Codex Collaboration

Codex was used as a development collaborator for implementation assistance,
artifact inspection, integrity checks, and documentation. Experimental
authority, hypothesis selection, metric definitions, frozen contracts, and
go/no-go decisions remained governed by the recorded project workflow. AI
assistance did not replace the official evaluator or alter frozen outcomes.

## Dataset & Evaluation Design

- **Dataset/task:** upstream SRA-Bench TheoremQA with a frozen Development
  split for baseline/treatment decisions.
- **Primary metric:** official end-task accuracy (`correct / total`).
- **Retrieval diagnostics:** Recall@K and nDCG@K.
- **Guardrails:** API completion/reliability, latency, tokens, estimated cost,
  truncation, evaluator completeness, and paired recoveries/regressions.
- **Isolation:** held-out and reserve counters were explicitly checked in the
  phase contracts; no unreleased split was used to improve a shown result.

## Baseline

The frozen baseline (B0: BM25 top-1 direct) established the reference point
for end-task accuracy, retrieval quality, reliability, latency, tokens, and
cost. This preserves the key product distinction: routing can be useful
without being the dominant end-task bottleneck.

## Failure Analysis

The failure analysis separated truncation, output formatting, routing, skill
application, and evaluator/benchmark-edge mechanisms. It did not assume that a
retrieval metric or a visibly frequent failure was automatically the root
cause. A later offline audit kept evaluator/benchmark edges separate from
product-treatment evidence rather than optimizing against evaluator quirks.

## Product Hypotheses

1. A low-thinking execution treatment might reduce generation truncation while
   retaining enough reasoning for task accuracy.
2. If no concentrated runtime intervention cleared the evidence threshold, a
   controlled base-model upgrade could be tested as a separate variable.
3. A retrieval/execution architecture could be explored only behind a
   pre-registered factorial design and isolation gates.

## Experiments

| Phase | Controlled change | Product decision |
| --- | --- | --- |
| B0 / Phase 1 | BM25 top-1 direct baseline | Reference point |
| T1 / Phase 1H-R2 | Non-thinking execution; otherwise matched | **No-go** |
| Phase 2A | Offline failure-opportunity audit | Do not authorize a main treatment |
| P3-T1 / Phase 3B | Controlled model upgrade | **No-go** |
| Phase 4B/4C | SkillSight feasibility path | No winner selected |
| Phase 4E-R1 | Pre-registered factorial design | **No Design winner** |

## Key Results

- **Baseline discipline:** define the primary task metric and operational
  guardrails before introducing a treatment.
- **Failure evidence:** investigate causal mechanisms rather than optimizing a
  convenient proxy metric.
- **Paired evaluation:** report recoveries and regressions together; aggregate
  gains must not obscure user-facing breakage.
- **Decision discipline:** apply pre-registered thresholds, including when a
  treatment improves an operational metric but fails the primary outcome.
- **Architecture evaluation:** do not declare a winner from a marginal or
  non-eligible result.

## Failed Experiment & Product Decision

The most important non-result is T1. It improved an operational symptom yet
did not clear the primary product outcome in paired evaluation. The correct
product action was **no-go**, not rollout. This is why the project keeps failed
experiments visible rather than presenting operational gains as product
success.

## Demo / Usage

This is an evidence and design repository; it does not package a hosted demo
or redistribute the benchmark. To inspect the work:

```powershell
git clone https://github.com/<your-account>/SkillPilot.git
cd SkillPilot
Get-Content README.md
```

For a permitted rerun, first obtain SR-Agents and SRA-Bench directly from
their publishers and follow [REPRODUCIBILITY.md](REPRODUCIBILITY.md). Use a
new experiment directory; do not overwrite the frozen records.

## Repository Structure

```text
README.md                 # Portfolio narrative and decision summary
ATTRIBUTIONS.md           # Upstream ownership, licenses, and data handling
REPRODUCIBILITY.md        # Dataset acquisition and frozen-artifact policy
phase1a–phase1i/          # Split, contracts, aggregate metrics, decisions
phase2a/                  # Offline failure-opportunity audit
phase3a–phase3b/          # Model-upgrade contract and no-go evidence
phase4/                   # Feasibility contracts, original adapter, Design40 reports
```

Only sanitized, aggregate or contract-level frozen records are versioned;
their detailed values are intentionally not repeated in this README. Raw
instances, outputs, telemetry, logs, caches, virtual environments, and
vendored upstream repositories are ignored.

## Tech Stack

Python, JSON/JSONL experiment artifacts, BM25 retrieval, OpenAI-compatible
LLM endpoints, TheoremQA rule-based evaluation via SR-Agents, and a
contract-driven evaluation workflow. Phase 4 includes a narrow adapter for a
separately obtained SkillSight checkout.

## Limitations

- This README intentionally omits project-specific experimental values.
- Development findings are not a claim of generalization to held-out data.
- API model versions/system fingerprints were not durably captured for the
  historical baseline, limiting exact backend-version attribution.
- Raw per-case evidence is intentionally not public, so independent execution
  requires upstream data, compliant access, and a configured model endpoint.
- The Phase 4 SkillSight feasibility path did not produce a valid architecture
  winner; it must not be interpreted as a negative retrieval-quality result.
- Cost estimates are historical snapshots, not current prices.

## Upstream / Acknowledgements

SkillPilot depends on the research contributions of
[SR-Agents / SRA-Bench](https://github.com/oneal2000/SR-Agents) and the
[SRA-Bench dataset](https://huggingface.co/datasets/WeihangSu/SRA-Bench).
Phase 4 feasibility work also references
[SkillSight](https://github.com/xiaojinying/SkillSight). The upstream assets
are not represented as original SkillPilot work and are not redistributed
here. Full attribution, upstream commit references, and license scope are in
[ATTRIBUTIONS.md](ATTRIBUTIONS.md).
