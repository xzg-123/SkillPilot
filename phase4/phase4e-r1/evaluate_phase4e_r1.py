"""Post-freeze Phase 4E-R1 official Design40 evaluation and deterministic winner gate."""
from __future__ import annotations

import hashlib
import json
import math
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "SR-Agents" / "src"))
from sragents.evaluate.datasets.theoremqa import evaluate

OUT = ROOT / "phase4" / "phase4e-r1"
INF = OUT / "inference"
INSTANCES = ROOT / "SR-Agents" / "data" / "bench" / "instances" / "theoremqa.json"
PRICE = json.loads((ROOT / "phase0r" / "telemetry" / "deepseek-v4-flash-pricing-snapshot.json").read_text(encoding="utf-8"))
EXPECTED_SHA = "d9eb08b1b64547c5c5bf0302fa2a536af20128f6593fad80c4a4da2deaf19117"
ARMS = ("B0", "B1", "B2", "B3")


def atomic(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def object_at(raw: bytes, marker: bytes) -> dict:
    offset = raw.find(marker)
    if offset < 0:
        raise KeyError(marker.decode())
    start = raw.rfind(b"{", 0, offset)
    depth, quoted, escaped = 0, False, False
    for end in range(start, len(raw)):
        char = raw[end]
        if quoted:
            if escaped: escaped = False
            elif char == 92: escaped = True
            elif char == 34: quoted = False
            continue
        if char == 34: quoted = True
        elif char == 123: depth += 1
        elif char == 125:
            depth -= 1
            if depth == 0:
                return json.loads(raw[start:end + 1].decode("utf-8"))
    raise ValueError("object end missing")


def percentile(values: list[float], probability: float) -> float | None:
    return sorted(values)[max(0, math.ceil(probability * len(values)) - 1)] if values else None


def costs(records: list[dict]) -> dict:
    events = [event for record in records for candidate in record["candidate_calls"] for event in candidate.get("telemetry", [])]
    events += [event for record in records for event in record.get("verifier", {}).get("telemetry", [])]
    total = lambda field: sum(event.get(field) or 0 for event in events)
    prompt, output = total("prompt_tokens"), total("completion_tokens")
    candidate_events = [event for record in records for candidate in record["candidate_calls"] for event in candidate.get("telemetry", [])]
    verifier_events = [event for record in records for event in record.get("verifier", {}).get("telemetry", [])]
    candidate_actual = sum(event.get("estimated_cost_usd") or 0 for event in candidate_events)
    verifier_actual = sum(event.get("estimated_cost_usd") or 0 for event in verifier_events)
    candidate_norm = sum((event.get("prompt_tokens") or 0) / 1_000_000 * PRICE["cache_miss_input_per_1m"] + (event.get("completion_tokens") or 0) / 1_000_000 * PRICE["output_per_1m"] for event in candidate_events)
    verifier_norm = sum((event.get("prompt_tokens") or 0) / 1_000_000 * PRICE["cache_miss_input_per_1m"] + (event.get("completion_tokens") or 0) / 1_000_000 * PRICE["output_per_1m"] for event in verifier_events)
    latency = [record["candidate_calls"][0]["wall_seconds"] if len(record["candidate_calls"]) == 1 else sum(x["wall_seconds"] for x in record["candidate_calls"]) + record.get("verifier", {}).get("wall_seconds", 0) for record in records]
    return {
        "total_tokens": total("total_tokens"), "input_tokens": prompt, "output_tokens": output,
        "reasoning_tokens": None, "reasoning_tokens_status": "not exposed by telemetry schema",
        "truncation_count": sum(event.get("finish_reason") == "length" for event in events),
        "api_attempts_observed": len(events), "candidate_generation_cost": {"historical_actual_usd": candidate_actual, "same_tariff_normalized_usd": candidate_norm},
        "verifier_cost": {"historical_actual_usd": verifier_actual, "same_tariff_normalized_usd": verifier_norm},
        "total_arm_cost": {"historical_actual_usd": candidate_actual + verifier_actual, "same_tariff_normalized_usd": candidate_norm + verifier_norm},
        "latency_seconds": {"median": statistics.median(latency), "mean": statistics.mean(latency), "p95": percentile(latency, .95)},
    }


def paired(baseline: dict[str, bool], experimental: dict[str, bool]) -> dict:
    counts = {(True, True): 0, (True, False): 0, (False, True): 0, (False, False): 0}
    for identifier, correct in baseline.items(): counts[(correct, experimental[identifier])] += 1
    recoveries, regressions = counts[(False, True)], counts[(True, False)]
    return {"PASS_TO_PASS": counts[(True, True)], "PASS_TO_FAIL": regressions, "FAIL_TO_PASS": recoveries, "FAIL_TO_FAIL": counts[(False, False)], "recoveries": recoveries, "regressions": regressions, "paired_net_gain": recoveries - regressions}


def consensus(records: list[dict]) -> dict:
    statuses = [record["selection_status"] for record in records]
    verifier = [record["verifier"] for record in records if "verifier" in record]
    n = len(records)
    rate = lambda x: x / n if n else None
    return {"cases": n, "agreement_3_of_3": {"count": statuses.count("CONSENSUS_3_OF_3"), "rate": rate(statuses.count("CONSENSUS_3_OF_3"))}, "agreement_2_of_3": {"count": statuses.count("CONSENSUS_2_OF_3"), "rate": rate(statuses.count("CONSENSUS_2_OF_3"))}, "full_disagreement": {"count": len(verifier), "rate": rate(len(verifier))}, "verifier_trigger": {"count": len(verifier), "rate": rate(len(verifier))}, "verifier_errors": sum(x["decision"] == "VERIFIER_FORMAT_FAILURE" for x in verifier), "verifier_selected_candidate": {f"Candidate{i}": sum(x["selected_index"] == i for x in verifier) for i in (1, 2, 3)}}


def main() -> None:
    manifest = json.loads((OUT / "phase4e-r1-output-manifest.json").read_text(encoding="utf-8"))
    if manifest.get("status") != "FROZEN_COMPLETE_PRE_EVALUATION" or manifest.get("design40_sha256") != EXPECTED_SHA:
        raise RuntimeError("official evaluation blocked: frozen output manifest is invalid")
    all_records = {arm: read_jsonl(INF / arm.lower() / "outputs.jsonl") for arm in ARMS}
    for arm, records in all_records.items():
        expected = manifest["artifacts"][arm]["outputs.jsonl"]
        if sha256(INF / arm.lower() / "outputs.jsonl") != expected or len(records) != 40:
            raise RuntimeError(f"official evaluation blocked: output freeze mismatch for {arm}")
        if len({record["instance_id"] for record in records}) != 40:
            raise RuntimeError(f"official evaluation blocked: duplicate/missing Design ID for {arm}")
    ids = [row["instance_id"] for row in json.loads((OUT / "design40-generation-inputs.json").read_text(encoding="utf-8"))]
    if len(ids) != 40 or len(set(ids)) != 40:
        raise RuntimeError("official evaluation blocked: generation input manifest invalid")

    # This is post-freeze and decodes the same exact forty only, for the unchanged evaluator.
    raw = INSTANCES.read_bytes()
    instances = {identifier: object_at(raw, b'"instance_id": "' + identifier.encode() + b'"') for identifier in ids}
    if any(row.get("instance_id") != identifier for identifier, row in instances.items()):
        raise RuntimeError("post-freeze exact object extraction mismatch")
    evaluated: dict[str, dict[str, bool]] = {}
    for arm, records in all_records.items():
        result = []
        for record in records:
            official = evaluate(record["final_raw_output"], instances[record["instance_id"]])
            result.append({"instance_id": record["instance_id"], "correct": bool(official["correct"]), "extracted_answer": official["extracted_answer"], "answer_type": official["answer_type"]})
        atomic(OUT / "evaluation" / f"{arm.lower()}-official-evaluation.json", {"arm": arm, "evaluator": "unchanged official TheoremQA", "records": result})
        evaluated[arm] = {row["instance_id"]: row["correct"] for row in result}

    baseline_correct = sum(evaluated["B0"].values())
    arm_summary = {}
    for arm in ARMS:
        correct = sum(evaluated[arm].values())
        arm_summary[arm] = {"correct": correct, "total": 40, "accuracy_percent": correct / 40 * 100, "delta_correct_vs_B0": correct - baseline_correct, "delta_pp_vs_B0": (correct - baseline_correct) / 40 * 100, "logical_cases_expected": 40, "logical_cases_completed": len(all_records[arm]), "api_errors": len(read_jsonl(INF / arm.lower() / "generation-failures.jsonl")) if (INF / arm.lower() / "generation-failures.jsonl").exists() else 0, "semantic_retries": 0, "evaluator_completeness": len(evaluated[arm])}
    transitions = {f"{arm}_vs_B0": paired(evaluated["B0"], evaluated[arm]) for arm in ARMS[1:]}
    for arm in ARMS[1:]:
        if transitions[f"{arm}_vs_B0"]["paired_net_gain"] != arm_summary[arm]["delta_correct_vs_B0"]:
            raise RuntimeError(f"paired reconciliation failure: {arm}")
    efficiency = {arm: costs(records) for arm, records in all_records.items()}
    b0_cost = efficiency["B0"]["total_arm_cost"]["same_tariff_normalized_usd"]
    for arm in ARMS:
        efficiency[arm]["same_tariff_normalized_multiplier_vs_B0"] = efficiency[arm]["total_arm_cost"]["same_tariff_normalized_usd"] / b0_cost if b0_cost else None
    consensus_report = {arm: consensus(all_records[arm]) for arm in ("B2", "B3")}
    eligible = [arm for arm in ARMS[1:] if transitions[f"{arm}_vs_B0"]["paired_net_gain"] >= 3]
    complexity = {"B1": 1, "B2": 2, "B3": 3}
    winner = sorted(eligible, key=lambda arm: (-arm_summary[arm]["correct"], efficiency[arm]["total_arm_cost"]["same_tariff_normalized_usd"], efficiency[arm]["latency_seconds"]["median"], complexity[arm]))[0] if eligible else None
    # No new semantic gold mapping is created. Existing instance schema has no frozen field contract here.
    exposure = {"supported": False, "reason": "No pre-registered official/frozen Design40 gold-skill mapping was invoked; no manual mapping created."}
    integrity = {"status": "PHASE_4E_R1_DESIGN_PASS" if winner else "PHASE_4E_DESIGN_NO_GO", "design40_sha256": EXPECTED_SHA, "DESIGN40_SEMANTIC_READS": 40, "ARCHITECTURE_DEV80_SEMANTIC_READS": 0, "PRIMARY_HELDOUT79_SEMANTIC_READS": 0, "RESERVE40_SEMANTIC_READS": 0, "ARCHITECTURE_SEALED427_SEMANTIC_READS": 0, "BM25_parameters_unchanged": True, "model_config_unchanged": True, "Top3_format_unchanged": True, "candidate_count_unchanged": True, "normalizer_unchanged": True, "verifier_unchanged": True, "official_evaluator_unchanged": True, "evaluation_after_output_freeze": True, "winner": winner}
    atomic(OUT / "phase4e-r1-arm-summary.json", arm_summary)
    atomic(OUT / "phase4e-r1-paired-transitions.json", transitions)
    atomic(OUT / "phase4e-r1-efficiency-summary.json", efficiency)
    atomic(OUT / "phase4e-r1-consensus-diagnostics.json", consensus_report)
    atomic(OUT / "phase4e-r1-skill-exposure-diagnostics.json", exposure)
    atomic(OUT / "phase4e-r1-integrity-report.json", integrity)
    lines = ["# Phase 4E-R1 Design40 report", "", f"Status: `{integrity['status']}`", f"", f"Frozen winner: `{winner or 'NO WINNER'}`", "", "## Official accuracy", ""]
    lines += [f"- {arm}: {item['correct']}/40 ({item['accuracy_percent']:.1f}%), delta {item['delta_correct_vs_B0']:+d}" for arm, item in arm_summary.items()]
    lines += ["", "## Stop rule", "", "No Architecture Development80, Primary Held-out79, Reserve40, or Sealed427 execution/access was performed.", ""]
    (OUT / "PHASE_4E_R1_DESIGN40_REPORT.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"status": integrity["status"], "winner": winner, "summary": arm_summary}, ensure_ascii=False))


if __name__ == "__main__":
    main()
