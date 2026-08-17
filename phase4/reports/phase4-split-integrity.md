# Phase 4 Split Integrity Report

Status: `PASS` — ID-only validation completed 2026-08-16.

Inputs read were limited to the four Phase 1A ID-membership lists: 80 development, 80 held-out validation, 40 reserve, and 547 unused IDs. No instance JSON, question, answer, skill annotation, evaluation data, skill body, or earlier output was read.

| Check | Result |
| --- | --- |
| Original universe and partition counts | PASS: 747 = 80 + 80 + 40 + 547 |
| Original partitions pairwise disjoint | PASS |
| Phase 4 deterministic derivation | PASS: 40 / 80 / 427 from unused only |
| Design40 SHA-256 | PASS: `d9eb08b1b64547c5c5bf0302fa2a536af20128f6593fad80c4a4da2deaf19117` |
| Architecture Dev80 SHA-256 | PASS: `9d7b0a4ca5565133092dedac5ae2fabc10224dc25b72b4b35c011c5211d32ada` |
| Architecture Sealed427 SHA-256 | PASS: `3353fc061c31253cbef64248286b77963bf9e870a70787f241fe87770649dbdc` |
| Phase 4 pairwise disjoint and equal to unused | PASS |
| Overlap with original development/heldout/reserve | PASS: zero |

The source tree did not contain a prior `phase4a/` materialization. This Phase 4B manifest therefore records the supplied deterministic rule and the exact verified hashes, without storing semantic data or individual partition contents.
