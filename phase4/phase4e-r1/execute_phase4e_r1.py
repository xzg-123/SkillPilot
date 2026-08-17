"""Phase 4E-R1 generation only: frozen Design40 B0/B1/B2/B3 execution.

This module deliberately has no evaluator import and no outcome/accuracy logic.
It refuses to proceed unless the ID-only frozen split check passes first.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "SR-Agents" / "src"))
sys.path.insert(0, str(ROOT / "phase4"))

from openai import OpenAI
from sragents.corpus import skill_text
from sragents.infer.engines.direct import DirectEngine
from sragents.llm import chat
from sragents.retrieve.bm25 import BM25Retriever

from execution.verifier_contract import build_verifier_prompt, parse_verifier_response
from phase4e.rapid_capability import ARMS, consensus_gate, expose_bm25_skills, frozen_arm

OUT = ROOT / "phase4" / "phase4e-r1"
INF = OUT / "inference"
CORPUS = ROOT / "SR-Agents" / "data" / "bench" / "corpus" / "corpus.json"
INSTANCES = ROOT / "SR-Agents" / "data" / "bench" / "instances" / "theoremqa.json"
PRICE = ROOT / "phase0r" / "telemetry" / "deepseek-v4-flash-pricing-snapshot.json"
EXPECTED_DESIGN_SHA = "d9eb08b1b64547c5c5bf0302fa2a536af20128f6593fad80c4a4da2deaf19117"
MODEL, TEMPERATURE, MAX_TOKENS, PORT = "deepseek-v4-flash", 0.7, 4096, 8787


def atomic(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def append_jsonl(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n")
        handle.flush()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for part in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(part)
    return digest.hexdigest()


def design_ids() -> list[str]:
    # This reads only the frozen unused-ID manifest; no benchmark semantics.
    unused = json.loads((ROOT / "phase1a" / "unused-ids.json").read_text(encoding="utf-8"))
    identifiers = [str(row["instance_id"]) for row in unused]
    salt = "skillpilot-phase4-architecture-v2::unused-v1::"
    selected = sorted(identifiers, key=lambda x: (hashlib.sha256((salt + x).encode()).hexdigest(), x))[:40]
    observed = hashlib.sha256(("\n".join(selected) + "\n").encode()).hexdigest()
    if observed != EXPECTED_DESIGN_SHA:
        raise RuntimeError(f"BLOCKED frozen Design40 ID hash mismatch: {observed}")
    return selected


def object_at(raw: bytes, marker: bytes) -> dict:
    """Decode one exact object, never deserialize the containing benchmark file."""
    offset = raw.find(marker)
    if offset < 0:
        raise KeyError(marker.decode("utf-8"))
    start = raw.rfind(b"{", 0, offset)
    if start < 0:
        raise ValueError("benchmark object start missing")
    depth, quoted, escaped = 0, False, False
    for end in range(start, len(raw)):
        char = raw[end]
        if quoted:
            if escaped:
                escaped = False
            elif char == 92:
                escaped = True
            elif char == 34:
                quoted = False
            continue
        if char == 34:
            quoted = True
        elif char == 123:
            depth += 1
        elif char == 125:
            depth -= 1
            if depth == 0:
                return json.loads(raw[start : end + 1].decode("utf-8"))
    raise ValueError("benchmark object end missing")


def extract_design_generation_rows(ids: list[str]) -> list[dict]:
    """First semantic access: exactly the verified forty objects and public prompts only."""
    raw, rows = INSTANCES.read_bytes(), []
    for identifier in ids:
        row = object_at(raw, b'"instance_id": "' + identifier.encode() + b'"')
        if row.get("instance_id") != identifier or row.get("dataset") != "theoremqa":
            raise RuntimeError("exact Design40 extraction mismatch")
        rows.append({"instance_id": identifier, "dataset": row["dataset"], "question": row["question"]})
    atomic(OUT / "design40-generation-inputs.json", rows)
    atomic(OUT / "design40-access-manifest.json", {
        "allowed_semantic_population": "Architecture Design40 only",
        "ids": ids, "count": len(rows), "sha256": EXPECTED_DESIGN_SHA,
        "source": str(INSTANCES.relative_to(ROOT)), "other_instance_objects_decoded": 0,
        "generation_inputs_exclude_eval_data": True,
    })
    return rows


def proxy_server(log_path: Path):
    spec = importlib.util.spec_from_file_location("phase4e_proxy", ROOT / "phase0r" / "telemetry" / "deepseek_telemetry_proxy.py")
    if spec is None or spec.loader is None:
        raise RuntimeError("telemetry proxy implementation unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    proxy = module.TelemetryProxy("https://api.deepseek.com", log_path, PRICE)
    server = module.TelemetryHTTPServer(("127.0.0.1", PORT), proxy)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


def telemetry_count(log_path: Path) -> int:
    return len(log_path.read_text(encoding="utf-8").splitlines()) if log_path.exists() else 0


def telemetry_since(log_path: Path, offset: int) -> list[dict]:
    if not log_path.exists():
        return []
    return [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines() if line.strip()][offset:]


def direct_call(engine: DirectEngine, instance: dict, skills: list[dict], client: OpenAI, log_path: Path) -> dict:
    before, started = telemetry_count(log_path), time.perf_counter()
    result = engine.run(instance, skills, client, MODEL)
    return {
        "raw_output": result.raw_output,
        "transcript": result.transcript,
        "skill_ids_used": result.skill_ids_used,
        "wall_seconds": round(time.perf_counter() - started, 6),
        "telemetry": telemetry_since(log_path, before),
    }


def verifier_call(question: str, skills: list[dict], candidates: list[dict], client: OpenAI, log_path: Path) -> dict:
    from execution.answer_normalizer import normalize_outcome
    normalized = [normalize_outcome(candidate["raw_output"]) for candidate in candidates]
    context = "\n---\n".join(str(skill.get("content", "")) for skill in skills)
    prompt = build_verifier_prompt(question=question, exact_skills_context=context, candidates=normalized)
    before, started = telemetry_count(log_path), time.perf_counter()
    raw = chat(client, MODEL, prompt, temperature=TEMPERATURE, max_tokens=MAX_TOKENS)
    decision = parse_verifier_response(raw, normalized)
    return {
        "raw_output": raw, "decision": decision.status, "selected_index": decision.selected_index,
        "selected_raw": decision.selected_raw, "wall_seconds": round(time.perf_counter() - started, 6),
        "telemetry": telemetry_since(log_path, before),
    }


def run_arm(name: str, instances: list[dict], rankings: dict[str, list[dict]], corpus: dict[str, dict]) -> list[dict]:
    arm, arm_spec = INF / name.lower(), frozen_arm(name)
    output, log = arm / "outputs.jsonl", arm / "telemetry.jsonl"
    if output.exists() or log.exists():
        raise RuntimeError(f"refuse to overwrite immutable artifact for {name}")
    key = os.environ.get("DEEPSEEK_API_KEY")
    if not key:
        raise RuntimeError("DEEPSEEK_API_KEY missing")
    arm.mkdir(parents=True, exist_ok=True)
    server = proxy_server(log)
    client = OpenAI(base_url=f"http://127.0.0.1:{PORT}", api_key=key, max_retries=2)
    engine = DirectEngine(temperature=TEMPERATURE, max_tokens=MAX_TOKENS, thinking=False)
    records: list[dict] = []
    try:
        for logical_index, instance in enumerate(instances, start=1):
            selected = expose_bm25_skills(rankings[instance["instance_id"]], corpus, top_k=arm_spec["bm25_exposure"])
            record = {
                "instance_id": instance["instance_id"], "arm": name, "logical_case_index": logical_index,
                "retrieved_top50": rankings[instance["instance_id"]], "exposed_skill_ids": [x["skill_id"] for x in selected],
                "candidate_calls": [],
            }
            try:
                if arm_spec["candidate_count"] == 1:
                    candidate = direct_call(engine, instance, selected, client, log)
                    record["candidate_calls"] = [candidate]
                    record.update(final_raw_output=candidate["raw_output"], selection_status="SINGLE_GENERATION", selected_candidate_index=1)
                else:
                    candidates = [direct_call(engine, instance, selected, client, log) for _ in range(3)]
                    record["candidate_calls"] = candidates
                    gate = consensus_gate([candidate["raw_output"] for candidate in candidates])
                    record["normalized"] = [{"value": n.normalized, "kind": n.kind, "source": n.source} for n in gate["normalized"]]
                    if gate["requires_verifier"]:
                        verifier = verifier_call(instance["question"], selected, candidates, client, log)
                        record["verifier"] = verifier
                        record.update(final_raw_output=verifier["selected_raw"], selection_status=verifier["decision"], selected_candidate_index=verifier["selected_index"])
                    else:
                        decision = gate["decision"]
                        record.update(final_raw_output=decision.selected_raw, selection_status=decision.status, selected_candidate_index=decision.selected_index)
            except Exception as exc:
                append_jsonl(arm / "generation-failures.jsonl", {"instance_id": instance["instance_id"], "exception_type": type(exc).__name__, "message": str(exc)})
                raise
            append_jsonl(output, record)
            records.append(record)
    finally:
        server.shutdown()
        server.server_close()
    return records


def main() -> None:
    if (INF / "b0" / "outputs.jsonl").exists():
        raise RuntimeError("Phase 4E-R1 generation already started; no overwrite/resume is authorized")
    ids = design_ids()
    # The local Windows default code page is not a frozen corpus property.
    # Pin UTF-8 explicitly so the already-frozen JSON corpus is read unchanged.
    corpus_rows = json.loads(CORPUS.read_text(encoding="utf-8"))
    corpus = {str(row["skill_id"]): row for row in corpus_rows}
    tool_bearing = sum(bool(row.get("tools")) for row in corpus_rows)
    preflight = {
        "status": "PASS_PRE_SEMANTIC_ACCESS", "design40_id_hash": EXPECTED_DESIGN_SHA,
        "design40_count": len(ids), "corpus_count": len(corpus_rows), "tool_bearing_corpus_skills": tool_bearing,
        "bm25": {"k1": 1.5, "b": 0.75, "top_k": 50},
        "protected_semantic_reads": {"ARCHITECTURE_DEV80": 0, "PRIMARY_HELDOUT79": 0, "RESERVE40": 0, "ARCHITECTURE_SEALED427": 0},
    }
    if len(corpus_rows) != 26262:
        raise RuntimeError("BLOCKED corpus structural preflight failed")
    atomic(OUT / "phase4e-r1-pre-semantic-integrity.json", preflight)

    instances = extract_design_generation_rows(ids)
    bm25 = BM25Retriever()
    bm25.build_index([str(row["skill_id"]) for row in corpus_rows], [skill_text(row) for row in corpus_rows])
    retrieved = bm25.retrieve([row["question"] for row in instances], top_k=50)
    rankings = {
        row["instance_id"]: [{"skill_id": skill_id, "score": score} for skill_id, score in ranks]
        for row, ranks in zip(instances, retrieved)
    }
    if len(rankings) != 40 or any(len(ranks) != 50 for ranks in rankings.values()):
        raise RuntimeError("official BM25 Top50 retrieval completeness failure")
    atomic(OUT / "retrieval" / "bm25-design40-top50.json", {"metadata": {"retriever": "official BM25", "corpus_size": 26262, "k1": 1.5, "b": 0.75, "top_k": 50}, "results": [{"instance_id": row["instance_id"], "retrieved": rankings[row["instance_id"]]} for row in instances]})

    all_records: dict[str, list[dict]] = {}
    status = {"status": "GENERATION_IN_PROGRESS", "completed_arms": [], "semantic_retries": 0, "generation_evaluation_separation": "evaluation_not_invoked"}
    atomic(OUT / "generation-status.json", status)
    try:
        for name in ("B0", "B1", "B2", "B3"):
            all_records[name] = run_arm(name, instances, rankings, corpus)
            status["completed_arms"].append(name)
            atomic(OUT / "generation-status.json", status)
    except Exception as exc:
        status.update(status="GENERATION_FAILED_STOP", failure_type=type(exc).__name__, failure_message=str(exc))
        atomic(OUT / "generation-status.json", status)
        raise

    summaries, artifacts = {}, {}
    for name, records in all_records.items():
        candidate_count = sum(len(row["candidate_calls"]) for row in records)
        verifier_count = sum("verifier" in row for row in records)
        summaries[name] = {"logical_cases_expected": 40, "logical_cases_completed": len(records), "candidate_generation_calls": candidate_count, "verifier_calls": verifier_count, "missing_final_outputs": sum(not bool(row.get("final_raw_output")) for row in records)}
        artifacts[name] = {key: sha256(INF / name.lower() / key) for key in ("outputs.jsonl", "telemetry.jsonl")}
    manifest = {"status": "FROZEN_COMPLETE_PRE_EVALUATION", "design40_sha256": EXPECTED_DESIGN_SHA, "arms": summaries, "artifacts": artifacts, "generation_complete_before_evaluation": True, "semantic_retries": 0}
    atomic(OUT / "phase4e-r1-output-manifest.json", manifest)
    status.update(status="FROZEN_COMPLETE_READY_FOR_OFFICIAL_EVALUATION")
    atomic(OUT / "generation-status.json", status)
    print(json.dumps(manifest, ensure_ascii=False))


if __name__ == "__main__":
    main()
