"""Offline Phase 1G request-shape equivalence gate.

The script reads only Phase 1C's Development-only subset and frozen retrieval
artifact.  It never invokes a real endpoint: OpenAI SDK calls are terminated by
an in-process httpx.MockTransport that records their serialized JSON bodies.
Artifacts intentionally contain hashes and metadata only, never prompts,
messages, skills, completions, answers, or scoring output.
"""

from __future__ import annotations

import copy
import hashlib
import json
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import httpx2 as httpx
from openai import OpenAI


WORKSPACE = Path(__file__).resolve().parent.parent
OFFICIAL_REPO = WORKSPACE / "SR-Agents"
OFFICIAL_SRC = OFFICIAL_REPO / "src"
PHASE1C = WORKSPACE / "phase1c"
OUTPUT_DIR = WORKSPACE / "phase1g" / "artifacts"
RUNTIME_DIR = WORKSPACE / "phase1g" / "runtime"

EXPECTED_OFFICIAL_SHA = "277fd8d2bbd7d3b81a5cf4ffa6e87e18c7906e4f"
EXPECTED_DEVELOPMENT_SHA = "dd9904b02fc83e9949bf816ab9dd77690f9e87aee7c49f36014b3394e37218fd"
EXPECTED_RETRIEVAL_SHA = "5056225f498f59513e5603556de0c11985d91d00c27310ae2d74388e7321282d"
MODEL = "deepseek-v4-flash"
TEMPERATURE = 0.7
MAX_TOKENS = 4096


class GateError(RuntimeError):
    """An integrity or request-construction failure that blocks Phase 1G."""


def canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha256_value(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def git_output(*args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(OFFICIAL_REPO), "-c", f"safe.directory={OFFICIAL_REPO.as_posix()}", *args],
        capture_output=True,
        check=True,
        text=True,
    )
    return result.stdout.strip()


def official_integrity() -> tuple[str, bool]:
    sha = git_output("rev-parse", "HEAD")
    clean = not git_output("status", "--short")
    if sha != EXPECTED_OFFICIAL_SHA:
        raise GateError(f"official repository SHA mismatch: {sha}")
    if not clean:
        raise GateError("official SR-Agents worktree is not clean")
    return sha, clean


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def diff_paths(left: Any, right: Any, prefix: str = "") -> list[str]:
    """Presence-sensitive recursive diff paths (absent is not null)."""
    if isinstance(left, dict) and isinstance(right, dict):
        paths: list[str] = []
        for key in sorted(set(left) | set(right)):
            path = f"{prefix}.{key}" if prefix else key
            if key not in left or key not in right:
                paths.append(path)
            else:
                paths.extend(diff_paths(left[key], right[key], path))
        return paths
    if isinstance(left, list) and isinstance(right, list):
        paths = []
        if len(left) != len(right):
            paths.append(f"{prefix}.length")
        for index, (left_item, right_item) in enumerate(zip(left, right)):
            paths.extend(diff_paths(left_item, right_item, f"{prefix}[{index}]"))
        return paths
    return [] if left == right else [prefix or "$value"]


def remove_expected_kwargs_treatment(value: dict[str, Any]) -> dict[str, Any]:
    shared = copy.deepcopy(value)
    extra = shared.get("extra_body")
    if extra != {"thinking": {"type": "disabled"}}:
        raise GateError("T1 SDK kwargs do not contain exactly the frozen extra_body")
    del shared["extra_body"]
    return shared


def remove_expected_body_treatment(value: dict[str, Any]) -> dict[str, Any]:
    shared = copy.deepcopy(value)
    if shared.get("thinking") != {"type": "disabled"}:
        raise GateError("T1 serialized body does not contain exactly disabled thinking")
    del shared["thinking"]
    return shared


@dataclass
class Capture:
    kwargs: list[dict[str, Any]] = field(default_factory=list)
    bodies: list[dict[str, Any]] = field(default_factory=list)
    real_deepseek_api_calls: int = 0


class RecordingCompletions:
    def __init__(self, client: OpenAI, capture: Capture):
        self._client = client
        self._capture = capture

    def create(self, **kwargs: Any) -> Any:
        self._capture.kwargs.append(copy.deepcopy(kwargs))
        return self._client.chat.completions.create(**kwargs)


class RecordingChat:
    def __init__(self, client: OpenAI, capture: Capture):
        self.completions = RecordingCompletions(client, capture)


class RecordingClient:
    def __init__(self, client: OpenAI, capture: Capture):
        self.chat = RecordingChat(client, capture)


def offline_client(capture: Capture) -> RecordingClient:
    def handler(request: httpx.Request) -> httpx.Response:
        # Any route to a real DeepSeek host is a gate failure even though this
        # mock transport prevents socket use.
        if request.url.host and "deepseek" in request.url.host.lower():
            capture.real_deepseek_api_calls += 1
            raise GateError(f"REAL_API_ATTEMPT_DETECTED: {request.url}")
        if request.url.host != "skillpilot-offline.invalid":
            raise GateError(f"unexpected offline capture host: {request.url}")
        capture.bodies.append(json.loads(request.content.decode("utf-8")))
        return httpx.Response(
            200,
            json={
                "id": "offline-capture",
                "object": "chat.completion",
                "created": 0,
                "model": MODEL,
                "choices": [
                    {
                        "index": 0,
                        "message": {"role": "assistant", "content": "offline capture"},
                        "finish_reason": "stop",
                    }
                ],
            },
            request=request,
        )

    sdk_client = OpenAI(
        api_key="offline-only",
        base_url="https://skillpilot-offline.invalid/v1/",
        http_client=httpx.Client(transport=httpx.MockTransport(handler)),
        max_retries=0,
    )
    return RecordingClient(sdk_client, capture)


def invoke(engine: Any, instance: dict[str, Any], skill: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any], Any]:
    capture = Capture()
    # The only object passed to prompt construction is a Development instance.
    engine.run(instance, [skill], offline_client(capture), MODEL)
    if capture.real_deepseek_api_calls:
        raise GateError("REAL_API_ATTEMPT_DETECTED")
    if len(capture.kwargs) != 1 or len(capture.bodies) != 1:
        raise GateError("request construction did not produce exactly one offline capture")
    return capture.kwargs[0], capture.bodies[0], capture


def validate_common_request_shape(kwargs: dict[str, Any], body: dict[str, Any]) -> None:
    required_kwargs = {"model": MODEL, "temperature": TEMPERATURE, "max_tokens": MAX_TOKENS}
    for key, expected in required_kwargs.items():
        if key not in kwargs or kwargs[key] != expected:
            raise GateError(f"SDK kwargs {key} differs from frozen value")
        if key not in body or body[key] != expected:
            raise GateError(f"serialized body {key} differs from frozen value")
    if "stop" in kwargs or "stop" in body:
        raise GateError("stop presence changed from frozen absent state")
    if sha256_value(kwargs["messages"]) != sha256_value(body["messages"]):
        raise GateError("SDK messages differ from serialized messages")


def build_record(
    instance: dict[str, Any], skill: dict[str, Any], baseline_engine: Any, treatment_engine: Any
) -> dict[str, Any]:
    baseline_kwargs, baseline_body, baseline_capture = invoke(baseline_engine, instance, skill)
    treatment_kwargs, treatment_body, treatment_capture = invoke(treatment_engine, instance, skill)
    validate_common_request_shape(baseline_kwargs, baseline_body)
    validate_common_request_shape(treatment_kwargs, treatment_body)

    unexpected: list[str] = []
    if "extra_body" in baseline_kwargs or "thinking" in baseline_body:
        unexpected.append("baseline.thinking_or_extra_body_present")
    try:
        treatment_kwargs_shared = remove_expected_kwargs_treatment(treatment_kwargs)
        treatment_body_shared = remove_expected_body_treatment(treatment_body)
    except GateError as error:
        unexpected.append(str(error))
        treatment_kwargs_shared = treatment_kwargs
        treatment_body_shared = treatment_body

    unexpected.extend(f"sdk_kwargs.{path}" for path in diff_paths(baseline_kwargs, treatment_kwargs_shared))
    unexpected.extend(f"serialized_body.{path}" for path in diff_paths(baseline_body, treatment_body_shared))
    if baseline_capture.real_deepseek_api_calls or treatment_capture.real_deepseek_api_calls:
        unexpected.append("REAL_API_ATTEMPT_DETECTED")

    messages_hash = sha256_value(baseline_kwargs["messages"])
    provider_output_hash = sha256_value(skill)
    classification = "ONLY_INTENTIONAL_DIFF_THINKING_MODE" if not unexpected else "UNEXPECTED_REQUEST_DIFF"
    return {
        "instance_id": instance["instance_id"],
        "selected_skill_id": skill["skill_id"],
        "baseline_messages_sha256": messages_hash,
        "treatment_messages_sha256": sha256_value(treatment_kwargs["messages"]),
        "provider_output_sha256": provider_output_hash,
        "baseline_shared_payload_sha256": sha256_value(baseline_body),
        "treatment_shared_payload_sha256": sha256_value(treatment_body_shared),
        "baseline_sdk_shared_payload_sha256": sha256_value(baseline_kwargs),
        "treatment_sdk_shared_payload_sha256": sha256_value(treatment_kwargs_shared),
        "baseline_thinking_state": "ABSENT_API_DEFAULT",
        "treatment_thinking_state": "EXPLICITLY_DISABLED",
        "sdk_kwargs_intentional_diff_paths": ["extra_body.thinking"],
        "serialized_body_intentional_diff_paths": ["thinking"],
        "unexpected_diff_paths": sorted(set(unexpected)),
        "classification": classification,
    }


def write_json(path: Path, value: Any) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def assert_artifacts(records_path: Path, report_path: Path) -> None:
    records = load_jsonl(records_path)
    report = load_json(report_path)
    allowed_keys = {
        "instance_id", "selected_skill_id", "baseline_messages_sha256", "treatment_messages_sha256",
        "provider_output_sha256", "baseline_shared_payload_sha256", "treatment_shared_payload_sha256",
        "baseline_sdk_shared_payload_sha256", "treatment_sdk_shared_payload_sha256",
        "baseline_thinking_state", "treatment_thinking_state", "sdk_kwargs_intentional_diff_paths",
        "serialized_body_intentional_diff_paths", "unexpected_diff_paths", "classification",
    }
    if len(records) != 80 or len({record["instance_id"] for record in records}) != 80:
        raise GateError("generated JSONL does not contain 80 unique Development records")
    if any(set(record) != allowed_keys for record in records):
        raise GateError("generated JSONL contains a non-approved field")
    hash_re = re.compile(r"^[0-9a-f]{64}$")
    hash_fields = [key for key in allowed_keys if key.endswith("sha256")]
    if any(not hash_re.fullmatch(record[field]) for record in records for field in hash_fields):
        raise GateError("generated JSONL contains an invalid SHA-256 value")
    only_count = sum(record["classification"] == "ONLY_INTENTIONAL_DIFF_THINKING_MODE" for record in records)
    if report["only_intentional_diff_count"] != only_count:
        raise GateError("integrity report does not match JSONL aggregation")
    artifact_text = records_path.read_text(encoding="utf-8")
    prohibited = ("raw_output", "extracted_answer", "eval_data", "TOOL_RESULT", "offline capture")
    if any(token in artifact_text for token in prohibited):
        raise GateError("generated JSONL contains prohibited non-provenance content")


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    official_sha, official_clean_before = official_integrity()

    development_path = PHASE1C / "input" / "theoremqa-development-80.json"
    retrieval_path = PHASE1C / "artifacts" / "retrieval" / "theoremqa-development80-bm25-top50.json"
    if sha256_file(development_path) != EXPECTED_DEVELOPMENT_SHA:
        raise GateError("frozen Development subset SHA-256 mismatch")
    if sha256_file(retrieval_path) != EXPECTED_RETRIEVAL_SHA:
        raise GateError("frozen retrieval artifact SHA-256 mismatch")

    development = load_json(development_path)
    retrieval = load_json(retrieval_path)["results"]
    development_ids = [item["instance_id"] for item in development]
    retrieval_ids = [item["instance_id"] for item in retrieval]
    if len(development_ids) != 80 or len(set(development_ids)) != 80:
        raise GateError("Development universe is not exactly 80 unique cases")
    if retrieval_ids != development_ids or any(not item.get("retrieved") for item in retrieval):
        raise GateError("frozen retrieval does not match the Development-only case universe")

    # The corpus is an official-repo frozen dependency.  We select only the
    # already-frozen rank-1 IDs; retrieval is neither run nor recomputed.
    corpus_path = OFFICIAL_REPO / "data" / "bench" / "corpus" / "corpus.json"
    corpus_sha256 = sha256_file(corpus_path)
    corpus = {item["skill_id"]: item for item in load_json(corpus_path)}
    selected_skill_ids = [item["retrieved"][0]["skill_id"] for item in retrieval]
    if any(skill_id not in corpus for skill_id in selected_skill_ids):
        raise GateError("a frozen selected Top-1 skill is absent from the frozen corpus")

    if str(OFFICIAL_SRC) not in sys.path:
        sys.path.insert(0, str(OFFICIAL_SRC))
    if str(WORKSPACE) not in sys.path:
        sys.path.insert(0, str(WORKSPACE))
    from sragents.infer.engines.direct import DirectEngine
    from phase1g.runtime.skillpilot_t1_non_thinking import SkillPilotT1NonThinkingDirectEngine

    baseline_engine = DirectEngine(temperature=TEMPERATURE, max_tokens=MAX_TOKENS, thinking=False)
    treatment_engine = SkillPilotT1NonThinkingDirectEngine(temperature=TEMPERATURE, max_tokens=MAX_TOKENS)

    # Phase 1F's synthetic self-test executes before Development-only capture;
    # it is not written to the case artifact.
    synthetic_instance = {"instance_id": "synthetic", "dataset": "theoremqa", "question": "Synthetic only."}
    synthetic_skill = {"skill_id": "synthetic_skill", "content": "Synthetic skill content."}
    synthetic_record = build_record(synthetic_instance, synthetic_skill, baseline_engine, treatment_engine)
    if synthetic_record["classification"] != "ONLY_INTENTIONAL_DIFF_THINKING_MODE":
        raise GateError("synthetic plugin request-shape self-test failed")

    records: list[dict[str, Any]] = []
    for instance, selected_skill_id in zip(development, selected_skill_ids, strict=True):
        request_instance = {
            "instance_id": instance["instance_id"],
            "dataset": instance["dataset"],
            "question": instance["question"],
        }
        records.append(build_record(request_instance, corpus[selected_skill_id], baseline_engine, treatment_engine))

    only_count = sum(record["classification"] == "ONLY_INTENTIONAL_DIFF_THINKING_MODE" for record in records)
    unexpected_count = sum(record["classification"] == "UNEXPECTED_REQUEST_DIFF" for record in records)
    construction_errors = len(records) - only_count - unexpected_count
    if only_count != 80 or unexpected_count or construction_errors:
        raise GateError("Development request comparison did not meet the 80/80 gate")

    official_sha_after, official_clean_after = official_integrity()
    if official_sha_after != official_sha or not official_clean_after:
        raise GateError("official repository integrity changed during Phase 1G")

    records_path = OUTPUT_DIR / "phase-1g-request-shape-equivalence.jsonl"
    report_path = OUTPUT_DIR / "phase-1g-integrity-report.json"
    human_report_path = WORKSPACE / "phase1g" / "PHASE_1G_TREATMENT_IMPLEMENTATION_GATE.md"
    records_path.write_text("".join(canonical_json(record) + "\n" for record in records), encoding="utf-8")
    report = {
        "phase": "SKILLPILOT_PHASE_1G_TREATMENT_IMPLEMENTATION_GATE",
        "treatment_id": "T1_NON_THINKING_EXECUTION",
        "implementation_plugin": "phase1g/runtime/skillpilot_t1_non_thinking.py",
        "official_repo_sha": official_sha,
        "official_worktree_clean_before": official_clean_before,
        "official_worktree_clean_after": official_clean_after,
        "development_subset_sha256": sha256_file(development_path),
        "retrieval_artifact_sha256": sha256_file(retrieval_path),
        "official_corpus_sha256": corpus_sha256,
        "development_expected": 80,
        "development_observed": len(records),
        "missing": 0,
        "duplicates": 0,
        "baseline_request_constructed": len(records),
        "treatment_request_constructed": len(records),
        "only_intentional_diff_count": only_count,
        "unexpected_diff_count": unexpected_count,
        "construction_error_count": construction_errors,
        "selected_skill_equality": True,
        "messages_hash_equality": True,
        "provider_output_hash_equality": True,
        "model_equality": True,
        "temperature_equality": True,
        "max_tokens_equality": True,
        "stop_equality": True,
        "real_deepseek_api_calls": 0,
        "heldout_reads": 0,
        "reserve_reads": 0,
        "official_source_modifications": 0,
        "benchmark_modifications": 0,
        "evaluator_modifications": 0,
        "sdk_kwargs_verification": "PASS",
        "serialized_body_verification": "PASS",
        "offline_capture": "OpenAI SDK httpx.MockTransport with fixed skillpilot-offline.invalid base URL",
        "synthetic_plugin_self_test": "PASS",
        "gate_status": "SKILLPILOT_PHASE_1G_PASS",
    }
    write_json(report_path, report)
    human_report_path.write_text(
        "# SkillPilot Phase 1G Treatment Implementation Gate\n\n"
        "`SKILLPILOT_PHASE_1G_PASS`\n\n"
        "The project-owned external plugin `phase1g/runtime/skillpilot_t1_non_thinking.py` "
        "implements the Phase 1F T1 engine. It preserves the direct engine request "
        "construction and adds only `thinking.type=disabled`.\n\n"
        "All 80 frozen Development requests were constructed offline for B0 and T1. "
        "An OpenAI SDK client using `httpx.MockTransport` captured both invocation kwargs "
        "and serialized HTTP JSON against the fixed non-routable `skillpilot-offline.invalid` "
        "base URL. No endpoint was contacted.\n\n"
        "For every case, the selected skill, provider-output hash, message hash, model, "
        "temperature, max_tokens, stop presence, and all remaining semantic payload fields "
        "matched after removing only the frozen treatment thinking field. The case artifact "
        "contains hashes and diff metadata only.\n\n"
        "No model completions, scoring outputs, or non-Development benchmark material were "
        "created or inspected by this gate. This is an implementation-equivalence check only.\n\n"
        "## Result\n\n"
        "`80 / 80 ONLY_INTENTIONAL_DIFF_THINKING_MODE`\n\n"
        "`READY_FOR_FORMAL_DEVELOPMENT_TREATMENT`\n",
        encoding="utf-8",
    )
    assert_artifacts(records_path, report_path)

    manifest_path = OUTPUT_DIR / "phase-1g-artifact-manifest.json"
    manifest_paths = [
        RUNTIME_DIR / "skillpilot_t1_non_thinking.py",
        WORKSPACE / "phase1g" / "run_phase_1g_gate.py",
        records_path,
        report_path,
        human_report_path,
    ]
    write_json(
        manifest_path,
        {
            "phase": "SKILLPILOT_PHASE_1G_TREATMENT_IMPLEMENTATION_GATE",
            "self_hash_excluded": "The manifest cannot include its own final hash without a circular dependency.",
            "artifacts": [
                {
                    "relative_path": str(path.relative_to(WORKSPACE)).replace("\\", "/"),
                    "byte_size": path.stat().st_size,
                    "sha256": sha256_file(path),
                }
                for path in manifest_paths
            ],
        },
    )
    print("SKILLPILOT_PHASE_1G_PASS")


if __name__ == "__main__":
    main()
