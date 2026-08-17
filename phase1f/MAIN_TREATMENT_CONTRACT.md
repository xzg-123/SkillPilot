# SkillPilot Phase 1F Main Treatment Contract

## Frozen treatment

`TREATMENT_ID = T1_NON_THINKING_EXECUTION`

T1 uses `deepseek-v4-flash` with thinking explicitly disabled through the official
OpenAI-compatible request parameter:

```python
extra_body = {"thinking": {"type": "disabled"}}
```

The sole intended experimental variable is **thinking enabled/API default enabled
to thinking explicitly disabled**. T1 is the only main treatment; no fallback or
alternative arm is designed here.

## Product mechanism

The frozen baseline used DeepSeek V4 thinking mode and Phase 1D observed generation
budget exhaustion as the largest Development failure class. T1 tests whether
removing the thinking phase lets the same activated Skill reach a usable final
answer with less generation-budget consumption. This is a hypothesis, not a
pre-result claim of improved accuracy.

## Why this treatment

T1 directly tests H1 execution-budget behavior after Skill activation, preserves
retrieval and the selected Skill, is a single-variable and reversible intervention,
requires no larger architecture, and exposes measurable accuracy, truncation,
latency, token, and cost trade-offs.

## Rejected for this experiment

| Alternative | Reason for rejection in T1 |
| --- | --- |
| Increase max tokens | Adds budget and can mask truncation while worsening latency/tokens/cost. |
| Decrease max tokens | Risks mechanically increasing truncation. |
| Prompt concision instruction | Changes instruction semantics and introduces prompt-design confounding. |
| `reasoning_effort=low/medium` | DeepSeek V4 maps these to high, so it is not a meaningful lower-effort intervention. |
| Retrieval/reranking change | Phase 1D froze routing as not the primary bottleneck. |
| Progressive Disclosure | Changes inference architecture instead of testing the minimal execution-budget hypothesis. |

These are rejected only for this experiment, not generally.

## Frozen equivalence conditions

Baseline B0 and T1 must use the same TheoremQA Development 80 IDs, frozen Phase 1C
BM25 Top-50 artifact, `topk(k=1)` provider, selected Top-1 Skill per case, direct
engine semantics, model identity, `max_tokens=4096`, prompt, Skill content, corpus,
evaluator, workers=1, pricing snapshot, and metadata-only telemetry methodology.

The treatment must not rerun retrieval or create a new ranking. Routing metrics are
identical by construction: Recall@1 = 0.5125, Recall@10 = 0.7250, and nDCG@10 =
0.615948362888223.

## Temperature limitation

Both B0 and T1 pass the existing DirectEngine request-level `temperature=0.7`.
DeepSeek documents this parameter as non-operative in B0 thinking mode, while it
may become operative in non-thinking mode. It is preserved—not tuned or changed—to
avoid a deliberate configuration change. This is an interpretation limitation of
the enabled-versus-disabled comparison and does not authorize a temperature arm.

## Implementation path (design only)

Phase 1G will add one project-owned external plugin module at
`phase1g/runtime/skillpilot_t1_non_thinking.py`, made importable only for the
Treatment invocation. It will register exactly one engine,
`skillpilot_t1_non_thinking_direct`, through the official SR-Agents `--plugin`
mechanism. The engine will reproduce DirectEngine's prompt construction, optional
tool-loop branch, `InferenceResult`, and request fields, replacing only the
DeepSeek `extra_body` with the frozen disabled-thinking payload. No SR-Agents,
site-package, SDK, benchmark, prompt, or corpus file will be changed.

Before any network execution, the plugin must run a no-network request-shape test
with a recording fake client and synthetic messages/skill content. It must prove
equality of model, messages, temperature, max_tokens, stop, provider-selected skill,
and provider output between B0-shaped and T1-shaped requests. The sole intentional
semantic difference may be `extra_body.thinking.type = "disabled"`. The test must
not persist real benchmark prompts.

## Future execution and decision rules

T1 will use one logical slot per each of the same 80 Development cases. Incorrect
answers, empty extractions, unexpected reasoning, poor output, and routing state
never justify rerun; only the frozen infrastructure policy applies. The primary
metric remains `END_TASK_ACCURACY`: GO is at least 65/80, Conditional GO is 63/80
or 64/80 with supportive truncation reduction and acceptable operational guardrails,
and No GO is at most 62/80 or the frozen Phase 1E failure conditions. Diagnostics
track truncation count (B0 = 10), finish reasons, tokens, latency, actual estimated
cost, and normalized no-cache cost. The D0 cohort is diagnostic only; the headline
denominator remains 80.
