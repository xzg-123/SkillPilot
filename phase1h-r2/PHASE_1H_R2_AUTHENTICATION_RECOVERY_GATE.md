# SkillPilot Phase 1H-R2 Authentication Recovery Gate

`SKILLPILOT_PHASE_1H_R2_AUTH_GATE_PASS`

The R1 formal process selected `OPENAI_API_KEY`, while the frozen runtime
recipe specifies `DEEPSEEK_API_KEY`; both sources were present but did not
match. The offline SDK-to-proxy-to-mock test verified a Bearer Authorization
header, exact in-memory header preservation, and unchanged JSON payload.

One synthetic, non-benchmark authentication canary then used
`DEEPSEEK_API_KEY` through the same SDK, telemetry proxy, and DeepSeek endpoint.
It returned HTTP 200 with a valid completion and provider telemetry. No
benchmark content was read and no formal Treatment run was started.

The credential chain is ready for a separately authorized formal recovery run.
