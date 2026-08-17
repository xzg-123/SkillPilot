"""Deterministic three-candidate consensus; no model invocation occurs here."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from .answer_normalizer import NormalizedAnswer


NEEDS_VERIFIER = "NEEDS_VERIFIER"


@dataclass(frozen=True)
class ConsensusDecision:
    status: str
    selected_index: int | None
    selected_raw: str | None
    agreement: str | None


def decide_consensus(candidates: Sequence[NormalizedAnswer]) -> ConsensusDecision:
    """Apply the frozen 3/3, 2/3, otherwise-verifier rules exactly."""
    if len(candidates) != 3:
        raise ValueError("Phase 4B consensus requires exactly three candidates")
    valid = [not candidate.is_parse_fail for candidate in candidates]
    if sum(valid) < 2:
        return ConsensusDecision(NEEDS_VERIFIER, None, None, None)

    if all(valid) and candidates[0].normalized == candidates[1].normalized == candidates[2].normalized:
        return ConsensusDecision("CONSENSUS_3_OF_3", 1, candidates[0].raw, candidates[0].normalized)

    for left, right in ((0, 1), (0, 2), (1, 2)):
        if valid[left] and valid[right] and candidates[left].normalized == candidates[right].normalized:
            chosen = min(left, right)
            return ConsensusDecision("CONSENSUS_2_OF_3", chosen + 1, candidates[chosen].raw, candidates[chosen].normalized)
    return ConsensusDecision(NEEDS_VERIFIER, None, None, None)
