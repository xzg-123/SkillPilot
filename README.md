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

The project evaluates a retrieval-augmented agent on TheoremQA using a
26,262-skill corpus. The product focus is not a leaderboard-only gain: it is
whether retrieval, routing, generation, or model selection creates a
repeatable, low-blast-radius path to higher end-task accuracy.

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

SRA-Bench defines 26,262 retrieval candidates: 636 manually constructed gold
skills mixed with 25,626 web-collected distractors across six task families.
This project uses the upstream corpus without redistributing it. See
[ATTRIBUTIONS.md](ATTRIBUTIONS.md) for source and license handling.

## Retrieval → Routing → Skill Execution → Evaluation Workflow

The baseline pipeline was: full corpus → BM25 top-50 → top-1 skill provider →
direct execution with DeepSeek V4 Flash → frozen local TheoremQA evaluator.
The Development split contained 80 cases. Every treatment used a pre-registered
contract, isolated split, execution-integrity gate, and paired comparison to
the corresponding baseline.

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

- **Dataset/task:** upstream SRA-Bench TheoremQA; 80-case frozen Development
  split for the baseline/treatment decisions.
- **Primary metric:** official end-task accuracy (`correct / total`).
- **Retrieval diagnostics:** Recall@K and nDCG@K.
- **Guardrails:** API completion/reliability, latency, tokens, estimated cost,
  truncation, evaluator completeness, and paired recoveries/regressions.
- **Isolation:** held-out and reserve counters were explicitly checked in the
  phase contracts; no unreleased split was used to improve a shown result.

## Baseline

The frozen baseline (B0: BM25 top-1 direct) achieved **61/80 = 76.25%**
end-task accuracy. Its routing Recall@10 was **72.5%** (Recall@1: 51.25%;
nDCG@10: 61.59%). This establishes the key product distinction: routing is
useful but not, on its own, evidence that routing is the dominant end-task
bottleneck.

## Failure Analysis

The baseline had **19 failures**. Objective analysis found **10 generation
truncations (52.63% of failures)**; eight had an empty extracted answer. In
the remaining cases, only one high-confidence skill-selection failure was
found, so the evidence did **not** support reopening routing as the primary
bottleneck. A later offline audit kept evaluator/benchmark edges separate from
product-treatment evidence rather than optimizing against evaluator quirks.

## Product Hypotheses

1. A low-thinking execution treatment might reduce generation truncation while
   retaining enough reasoning for task accuracy.
2. If no concentrated runtime intervention cleared the evidence threshold, a
   controlled base-model upgrade could be tested as a separate variable.
3. A retrieval/execution architecture could be explored only behind a
   pre-registered factorial design and isolation gates.

## Experiments

| Phase | Controlled change | Observed result | Product decision |
| --- | --- | --- | --- |
| B0 / Phase 1 | BM25 top-1 direct baseline | 61/80 (76.25%) | Reference point |
| T1 / Phase 1H-R2 | Non-thinking execution; otherwise matched | 50/80 (62.5%); truncation 10 → 1 | **No-go** |
| Phase 2A | Offline 19-failure opportunity audit | No strong, shared low-risk lever | Do not authorize a main treatment |
| P3-T1 / Phase 3B | Flash → Pro; 80/80 request-equivalent | 60/80 (75.0%), -1.25 pp | **No-go** |
| Phase 4B/4C | SkillSight feasibility path | Blocked/interrupted before valid architecture result | No winner selected |
| Phase 4E-R1 | Design40 factorial B0/B1/B2/B3 | 77.5% / 75.0% / 80.0% / 77.5% | **No Design winner** |

## Key Results

- **Baseline:** 76.25% end-task accuracy with 72.5% Routing Recall@10.
- **Failure evidence:** truncation was the largest observed class, but routing
  was not supported as the primary bottleneck.
- **T1 efficiency signal:** truncation decreased from 10 to 1, and median
  latency fell from 4175 ms to 2320 ms.
- **T1 quality result:** paired evaluation found 4 recoveries and 15
  regressions (net -11 cases), producing 62.5% accuracy. The solution was not
  promoted despite the truncation improvement.
- **Model upgrade:** V4 Pro produced 2 recoveries and 3 regressions (net -1),
  plus higher cost and latency; it missed its pre-frozen threshold.
- **Design40:** B2 gained one case (32/40 vs. B0 31/40), below the
  pre-registered +3/40 winner gate; no post-hoc winner was declared.

## Failed Experiment & Product Decision

The most important non-result is T1. It solved the visually compelling
symptom—generation truncation—yet harmed the primary outcome. The paired
evaluation made the trade-off explicit: 10 → 1 truncations did not compensate
for 15 baseline-pass → treatment-fail regressions. The correct product action
was **no-go**, not rollout. This is why the project keeps failed experiments
visible rather than presenting operational gains as product success.

## Demo / Usage

This is an evidence and design repository; it does not package a hosted demo
or redistribute the benchmark. To inspect the work:

```powershell
git clone https://github.com/<your-account>/SkillPilot.git
cd SkillPilot
Get-Content README.md
Get-Content phase1c/artifacts/baseline-summary.json
Get-Content phase1h-r2/formal-run/phase-1h-r2-formal-treatment-summary.json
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

Only sanitized, aggregate or contract-level frozen records are versioned.
Raw instances, outputs, telemetry, logs, caches, virtual environments, and
vendored upstream repositories are ignored.

## Tech Stack

Python, JSON/JSONL experiment artifacts, BM25 retrieval, OpenAI-compatible
LLM endpoints, TheoremQA rule-based evaluation via SR-Agents, and a
contract-driven evaluation workflow. Phase 4 includes a narrow adapter for a
separately obtained SkillSight checkout.

## Limitations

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
