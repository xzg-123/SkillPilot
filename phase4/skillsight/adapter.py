"""Adapt a SkillSight ranking into SR-Agents' retrieval-results JSON shape.

The adapter is intentionally a boundary module: it consumes only ranked corpus
indices and the caller-provided instance identifier.  It never loads benchmark
instances, their questions, answers, or evaluation labels.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any


def ranking_to_retrieval_record(
    *,
    instance_id: str,
    skill_ids: Sequence[str],
    top_indices: Sequence[Sequence[int]],
    top_scores: Sequence[Sequence[float]],
    query_index: int = 0,
    top_k: int = 3,
) -> dict[str, Any]:
    """Return one SR-Agents compatible record without reading corpus content.

    ``top_indices`` and ``top_scores`` are the ``SkillSightRetriever.score``
    arrays (or sequence-compatible equivalents).  Scores are retained verbatim
    as floats and ranking order is not recomputed by this adapter.
    """
    if not instance_id:
        raise ValueError("instance_id is required")
    if top_k <= 0:
        raise ValueError("top_k must be positive")
    try:
        ranked_indices = top_indices[query_index]
        ranked_scores = top_scores[query_index]
    except IndexError as exc:
        raise ValueError("query_index is outside SkillSight result rows") from exc
    if len(ranked_indices) != len(ranked_scores):
        raise ValueError("SkillSight index/score row lengths differ")

    retrieved: list[dict[str, Any]] = []
    for index, score in zip(ranked_indices[:top_k], ranked_scores[:top_k]):
        index = int(index)
        if index < 0 or index >= len(skill_ids):
            raise ValueError(f"SkillSight returned corpus index outside range: {index}")
        retrieved.append({"skill_id": str(skill_ids[index]), "score": float(score)})
    return {"instance_id": str(instance_id), "gold_skill_ids": [], "retrieved": retrieved}


def build_retrieval_results(
    *,
    records: Sequence[dict[str, Any]],
    corpus_size: int,
    candidate_k: int = 300,
    top_k: int = 3,
) -> dict[str, Any]:
    """Build the top-level SR-Agents retrieval interchange document."""
    if corpus_size != 26262:
        raise ValueError("Phase 4B contract requires corpus_size=26262")
    if candidate_k != 300 or top_k != 3:
        raise ValueError("Phase 4B contract requires candidate_k=300 and top_k=3")
    return {
        "metadata": {
            "retriever": "skillsight-phase4b",
            "corpus_size": corpus_size,
            "top_k": top_k,
            "n_queries": len(records),
            "extra": {
                "candidate_k": candidate_k,
                "lexical_beta": 1.0,
                "integration_boundary": "phase4/skillsight/adapter.py",
            },
        },
        "metrics": {},
        "results": list(records),
    }
