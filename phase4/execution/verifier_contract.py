"""Future verifier prompt construction and strict response parsing, with no API."""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Sequence

from .answer_normalizer import NormalizedAnswer


_CHOICE = re.compile(r"^\s*CANDIDATE_([123])\s*$", re.IGNORECASE)


@dataclass(frozen=True)
class VerifierDecision:
    selected_index: int
    selected_raw: str
    status: str


def build_verifier_prompt(*, question: str, exact_skills_context: str, candidates: Sequence[NormalizedAnswer]) -> str:
    """Build a future-use prompt. The caller supplies the exact question/context."""
    if len(candidates) != 3:
        raise ValueError("verifier contract requires exactly three candidates")
    blocks = []
    for index, candidate in enumerate(candidates, start=1):
        blocks.append(
            f"CANDIDATE_{index} RAW:\n{candidate.raw}\n"
            f"CANDIDATE_{index} NORMALIZED: {candidate.normalized}"
        )
    return (
        "Select the best candidate using only the supplied question and exact skills context.\n"
        "Reply with exactly CANDIDATE_1, CANDIDATE_2, or CANDIDATE_3.\n\n"
        f"QUESTION:\n{question}\n\nEXACT_SKILLS_CONTEXT:\n{exact_skills_context}\n\n"
        + "\n\n".join(blocks)
    )


def parse_verifier_response(response: str, candidates: Sequence[NormalizedAnswer]) -> VerifierDecision:
    """Accept only the frozen selector grammar; invalid output falls back to C1."""
    if len(candidates) != 3:
        raise ValueError("verifier contract requires exactly three candidates")
    match = _CHOICE.fullmatch("" if response is None else str(response))
    if not match:
        return VerifierDecision(1, candidates[0].raw, "VERIFIER_FORMAT_FAILURE")
    index = int(match.group(1))
    return VerifierDecision(index, candidates[index - 1].raw, "VERIFIER_SELECTED")
