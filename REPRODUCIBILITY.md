# Reproducibility and frozen-artifact policy

## What is reproducible here

This public repository is a portfolio-grade, auditable record of the product
decisions. It includes frozen contracts, split manifests, aggregate metrics,
integrity manifests, decision reports, and original integration code where
they contain no benchmark content, model completions, credentials, or local
machine paths.

It intentionally does **not** include the original SRA-Bench corpus,
instances, SR-Agents source, SkillSight source, model weights, raw prompts,
per-case outputs, telemetry, or logs. These files are either upstream assets,
potentially subject to source-data terms, large/generated files, or contain
machine-specific information. See [ATTRIBUTIONS.md](ATTRIBUTIONS.md).

## Recreate the environment

1. Clone [SR-Agents](https://github.com/oneal2000/SR-Agents) at the commit
   recorded in `ATTRIBUTIONS.md`, then install it following its README.
2. Obtain SRA-Bench from its
   [official dataset page](https://huggingface.co/datasets/WeihangSu/SRA-Bench)
   or the upstream repository instructions. Do not commit it to this project.
3. If reproducing Phase 4 feasibility work, separately clone
   [SkillSight](https://github.com/xiaojinying/SkillSight) at the recorded
   commit and follow that project's dependency/model instructions.
4. Read the phase contracts before any run. The checked-in files document the
   exact split, evaluation policy, treatment boundary, stop rules, and source
   manifests.

## Frozen experiment policy

The reported metrics, splits, evaluation results, and artifacts were frozen
before this publication cleanup. This cleanup neither reruns experiments nor
changes those records. Any future experiment should write to a new directory,
name its parent artifact version, preserve held-out isolation, and report both
paired recoveries and regressions.

## Verification without rerunning models

Use the aggregate JSON files and reports to check the published arithmetic:

- Phase 1 baseline: `phase1c/artifacts/baseline-summary.json`
- Phase 1 failure analysis: `phase1d/artifacts/failure-analysis-summary.json`
- Phase 1 treatment summary: `phase1h-r2/formal-run/phase-1h-r2-formal-treatment-summary.json`
- Phase 3 model comparison: `phase3b/phase3b-development-summary.json`
- Phase 4 Design40 comparison: `phase4/phase4e-r1/phase4e-r1-arm-summary.json`

The source manifests and integrity reports are included to make the frozen
provenance inspectable. No claim of bit-for-bit rerunnability is made without
the upstream data, the original model/API versions, and their applicable terms.
