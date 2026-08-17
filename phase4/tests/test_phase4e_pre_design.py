from __future__ import annotations

from pathlib import Path
import sys
import unittest

PHASE4_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PHASE4_ROOT))

from phase4e.rapid_capability import ARMS, consensus_gate, expose_bm25_skills, frozen_arm


class Phase4EPreDesignTests(unittest.TestCase):
    def test_exact_four_arms_and_frozen_exposure(self) -> None:
        self.assertEqual(set(ARMS), {"B0", "B1", "B2", "B3"})
        self.assertEqual(frozen_arm("B0"), {"bm25_exposure": 1, "candidate_count": 1})
        self.assertEqual(frozen_arm("B3"), {"bm25_exposure": 3, "candidate_count": 3})
        with self.assertRaises(ValueError):
            frozen_arm("B4")

    def test_synthetic_top3_preserves_bm25_order_without_merging(self) -> None:
        corpus = {f"s{i}": {"skill_id": f"s{i}", "content": f"synthetic skill {i}"} for i in range(4)}
        ranking = [{"skill_id": "s2"}, {"skill_id": "s0"}, {"skill_id": "s3"}, {"skill_id": "s1"}]
        self.assertEqual([x["skill_id"] for x in expose_bm25_skills(ranking, corpus, top_k=3)], ["s2", "s0", "s3"])
        self.assertEqual([x["skill_id"] for x in expose_bm25_skills(ranking, corpus, top_k=1)], ["s2"])

    def test_synthetic_consensus_uses_existing_frozen_gate(self) -> None:
        result = consensus_gate(["FINAL_ANSWER: 2", "2", "therefore, the answer is: 2"])
        self.assertFalse(result["requires_verifier"])
        self.assertEqual(result["decision"].selected_index, 1)
        disagreement = consensus_gate(["1", "2", "3"])
        self.assertTrue(disagreement["requires_verifier"])


if __name__ == "__main__":
    unittest.main()
