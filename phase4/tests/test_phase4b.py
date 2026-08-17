from __future__ import annotations

import json
from pathlib import Path
import sys
import unittest

PHASE4_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PHASE4_ROOT))

from execution.answer_normalizer import PARSE_FAIL, normalize_outcome
from execution.consensus import NEEDS_VERIFIER, decide_consensus
from execution.verifier_contract import build_verifier_prompt, parse_verifier_response
from skillsight.adapter import build_retrieval_results, ranking_to_retrieval_record


class AnswerNormalizerTests(unittest.TestCase):
    def test_priority_and_canonical_forms(self) -> None:
        final = normalize_outcome("reasoning\nFINAL_ANSWER: 1.20e-3")
        self.assertEqual((final.normalized, final.source), ("0.0012", "final_answer_line"))
        marker = normalize_outcome("The answer is: no\nnoise\nTherefore, the answer is: YES")
        self.assertEqual(marker.normalized, "true")
        self.assertEqual(normalize_outcome("(A)").normalized, "a")
        self.assertEqual(normalize_outcome("[1.0, 2e3, -0]").normalized, "[1,2000,0]")
        self.assertEqual(normalize_outcome("  Café   FINI!!! ").normalized, "café fini")
        self.assertEqual(normalize_outcome("\n   \n").normalized, PARSE_FAIL)


class ConsensusTests(unittest.TestCase):
    def _answers(self, values: list[str]):
        return [normalize_outcome(value) for value in values]

    def test_three_of_three_selects_raw_candidate_one(self) -> None:
        decision = decide_consensus(self._answers(["FINAL_ANSWER: yes", "true", "The answer is: YES"]))
        self.assertEqual((decision.status, decision.selected_index, decision.selected_raw), ("CONSENSUS_3_OF_3", 1, "FINAL_ANSWER: yes"))

    def test_each_two_of_three_pair_uses_lower_index(self) -> None:
        for values, expected in ((["1", "1", "2"], 1), (["1", "2", "1"], 1), (["2", "1", "1"], 2)):
            decision = decide_consensus(self._answers(list(values)))
            self.assertEqual((decision.status, decision.selected_index), ("CONSENSUS_2_OF_3", expected))

    def test_all_different_and_parse_fail_rules_need_verifier(self) -> None:
        self.assertEqual(decide_consensus(self._answers(["1", "2", "3"])).status, NEEDS_VERIFIER)
        self.assertEqual(decide_consensus(self._answers(["", "yes", "true"])).selected_index, 2)
        self.assertEqual(decide_consensus(self._answers(["", "", "true"])).status, NEEDS_VERIFIER)
        self.assertEqual(decide_consensus(self._answers(["", "", ""])).status, NEEDS_VERIFIER)


class VerifierContractTests(unittest.TestCase):
    def test_prompt_and_strict_parser(self) -> None:
        candidates = [normalize_outcome(value) for value in ("alpha", "beta", "gamma")]
        prompt = build_verifier_prompt(question="synthetic question", exact_skills_context="synthetic skills", candidates=candidates)
        self.assertIn("synthetic question", prompt)
        self.assertIn("synthetic skills", prompt)
        self.assertIn("CANDIDATE_3 RAW", prompt)
        selected = parse_verifier_response("CANDIDATE_2", candidates)
        self.assertEqual((selected.selected_index, selected.selected_raw, selected.status), (2, "beta", "VERIFIER_SELECTED"))
        fallback = parse_verifier_response("Candidate 2 because", candidates)
        self.assertEqual((fallback.selected_index, fallback.selected_raw, fallback.status), (1, "alpha", "VERIFIER_FORMAT_FAILURE"))


class AdapterTests(unittest.TestCase):
    def test_synthetic_ranking_maps_to_sr_agents_shape(self) -> None:
        record = ranking_to_retrieval_record(
            instance_id="synthetic-001",
            skill_ids=["s0", "s1", "s2", "s3"],
            top_indices=[[2, 0, 3]],
            top_scores=[[0.9, 0.7, 0.2]],
        )
        self.assertEqual(record["retrieved"], [{"skill_id": "s2", "score": 0.9}, {"skill_id": "s0", "score": 0.7}, {"skill_id": "s3", "score": 0.2}])
        document = build_retrieval_results(records=[record], corpus_size=26262)
        self.assertEqual(document["metadata"]["extra"]["candidate_k"], 300)
        self.assertEqual(document["results"][0]["gold_skill_ids"], [])
        json.dumps(document)


if __name__ == "__main__":
    unittest.main()
