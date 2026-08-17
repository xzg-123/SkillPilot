# SKILLPILOT PHASE 1A SPLIT FREEZE REPORT

## 1. Status

`SKILLPILOT_PHASE_1A_PASS`

`SPLITS_FROZEN`

No baseline, retrieval diagnostic, inference, failure analysis, treatment, or DeepSeek API call was run in this phase.

## 2. Split Method

- Dataset: `theoremqa`
- Official instance count: `747`
- Salt: `skillpilot-theoremqa-v1`
- Hash algorithm: SHA-256, lowercase hexadecimal digest
- Sort rule: `(hash_digest, instance_id) ascending`

For every official instance ID, the frozen selection calculation is:

```text
SHA256("skillpilot-theoremqa-v1::" + instance_id)
```

Positions 1–80 are Development, 81–160 Held-out Validation, 161–200 Reserve, and 201–747 Unused. Construction used only `instance_id`; no question, answer, Gold skill, retrieval, model-output, category, or outcome field was used or copied.

## 3. Counts

| Split | Count |
|---|---:|
| Development | 80 |
| Held-out Validation | 80 |
| Reserve | 40 |
| Unused | 547 |
| Total | 747 |

Artifacts are `split-manifest.json`, `development-ids.json`, `heldout-validation-ids.json`, `reserve-ids.json`, and `unused-ids.json`. Each entry contains only `instance_id`, `hash_digest`, and `split`.

## 4. Phase 0 Exposure Mapping

The pre-exposed Phase 0 IDs were retained under the deterministic algorithm; none were manually moved.

| Split | Prior-exposure IDs | Count |
|---|---|---:|
| Development | — | 0 |
| Held-out Validation | `theoremqa_00009` | 1 |
| Reserve | — | 0 |
| Unused | `theoremqa_00000`–`theoremqa_00008` | 9 |

The Held-out manifest metadata explicitly marks `theoremqa_00009` as `PHASE0_PRIOR_EXPOSURE` through `phase0_prior_exposure_status_by_split`. Future Held-out reporting must retain the full frozen result and may additionally report a variant excluding that pre-exposed ID; no result has been computed here.

## 5. Integrity Verification

- Official IDs: `747`
- Split IDs: `747`
- Unique IDs: `747`
- Development / Held-out / Reserve / Unused: `80 / 80 / 40 / 547`
- Pairwise overlap: `0` for all six split pairs
- Split union equals official TheoremQA ID set: `PASS`
- SHA-256 recomputation: `747/747 exact`
- Entry schema contains only ID, hash, and split: `PASS`

## 6. Leakage Controls

- Split construction accessed and used only `instance_id`.
- No benchmark content or outcome fields are stored in Phase 1A artifacts.
- Held-out Validation and Reserve are now **sealed**.
- Until a Treatment is frozen, do not inspect their questions, Gold skills, retrieval diagnostics, inference traces, or failure patterns.
- DeepSeek API calls in Phase 1A: `0`.

## 7. Repository Integrity

- SR-Agents SHA: `277fd8d2bbd7d3b81a5cf4ffa6e87e18c7906e4f`
- Official SR-Agents worktree: clean
- Official SR-Agents source modifications: `0`
- Benchmark modifications: `0`

## 8. Product Meaning

Development is the only split that may reveal what fails and why, so it is where the team can form a product hypothesis and design one minimal treatment. Held-out Validation provides an independent check that any later product hypothesis generalizes beyond cases used for design. Reserve remains untouched as protection against overconfidence in a single validation readout or later decision ambiguity.

## 9. Next Recommendation

`READY_FOR_PHASE_1B_BASELINE_CONTRACT`

Stop here. Do not run the baseline in this phase.
