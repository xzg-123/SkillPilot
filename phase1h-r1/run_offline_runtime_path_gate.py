"""Offline Phase 1H-R1 runtime-path gate; no real DeepSeek route exists here."""
from __future__ import annotations

import hashlib
import http.client
import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from openai import OpenAI
from phase0r.telemetry.deepseek_telemetry_proxy import TelemetryHTTPServer, TelemetryProxy

MODEL = "deepseek-v4-flash"
TEMPERATURE = 0.7
MAX_TOKENS = 4096
OUT = ROOT / "phase1h-r1" / "artifacts"


def canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(value: Any) -> str:
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


class MockUpstreamHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:  # noqa: A003
        return

    def do_POST(self) -> None:  # noqa: N802
        length = int(self.headers.get("Content-Length", "0"))
        self.server.bodies.append(json.loads(self.rfile.read(length).decode("utf-8")))
        body = json.dumps({
            "id": "phase1h-r1-offline", "object": "chat.completion", "created": 0,
            "model": MODEL,
            "choices": [{"index": 0, "message": {"role": "assistant", "content": "offline"}, "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 1, "prompt_cache_hit_tokens": 0, "prompt_cache_miss_tokens": 1, "completion_tokens": 1, "total_tokens": 2},
        }).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class CaptureRelayHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:  # noqa: A003
        return

    def do_POST(self) -> None:  # noqa: N802
        length = int(self.headers.get("Content-Length", "0"))
        request_body = self.rfile.read(length)
        self.server.bodies.append(json.loads(request_body.decode("utf-8")))
        target = self.server.target
        connection = http.client.HTTPConnection("127.0.0.1", target)
        headers = {key: value for key, value in self.headers.items() if key.lower() not in {"host", "content-length"}}
        headers["Host"] = f"127.0.0.1:{target}"
        headers["Content-Length"] = str(len(request_body))
        connection.request("POST", self.path, body=request_body, headers=headers)
        response = connection.getresponse()
        response_body = response.read()
        self.send_response(response.status)
        for key, value in response.getheaders():
            if key.lower() not in {"connection", "content-length", "transfer-encoding"}:
                self.send_header(key, value)
        self.send_header("Content-Length", str(len(response_body)))
        self.end_headers()
        self.wfile.write(response_body)
        connection.close()


def serve(server: ThreadingHTTPServer) -> threading.Thread:
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return thread


def verify_payload(payload: dict[str, Any]) -> None:
    if payload.get("model") != MODEL or payload.get("temperature") != TEMPERATURE or payload.get("max_tokens") != MAX_TOKENS:
        raise RuntimeError("frozen model parameter changed")
    if not isinstance(payload.get("messages"), list) or "stop" in payload:
        raise RuntimeError("message or stop presence mismatch")
    if payload.get("thinking") != {"type": "disabled"}:
        raise RuntimeError("frozen disabled-thinking payload missing")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    mock = ThreadingHTTPServer(("127.0.0.1", 0), MockUpstreamHandler)
    mock.bodies = []
    serve(mock)
    telemetry = OUT / "phase-1h-r1-offline-proxy-telemetry.jsonl"
    proxy = TelemetryHTTPServer(("127.0.0.1", 0), TelemetryProxy(
        f"http://127.0.0.1:{mock.server_port}", telemetry,
        ROOT / "phase0r" / "telemetry" / "deepseek-v4-flash-pricing-snapshot.json",
    ))
    serve(proxy)
    relay = ThreadingHTTPServer(("127.0.0.1", 0), CaptureRelayHandler)
    relay.bodies = []
    relay.target = proxy.server_port
    serve(relay)
    try:
        development = json.loads((ROOT / "phase1c" / "input" / "theoremqa-development-80.json").read_text(encoding="utf-8"))
        retrieved = json.loads((ROOT / "phase1c" / "artifacts" / "retrieval" / "theoremqa-development80-bm25-top50.json").read_text(encoding="utf-8"))["results"]
        corpus = {item["skill_id"]: item for item in json.loads((ROOT / "SR-Agents" / "data" / "bench" / "corpus" / "corpus.json").read_text(encoding="utf-8"))}
        if len(development) != 80 or len({item["instance_id"] for item in development}) != 80:
            raise RuntimeError("Development universe not 80 unique cases")
        sys.path.insert(0, str(ROOT / "SR-Agents" / "src"))
        from phase1g.runtime.skillpilot_t1_non_thinking import SkillPilotT1NonThinkingDirectEngine
        engine = SkillPilotT1NonThinkingDirectEngine(temperature=TEMPERATURE, max_tokens=MAX_TOKENS)
        client = OpenAI(base_url=f"http://127.0.0.1:{relay.server_port}/v1/", api_key="offline-only", max_retries=0)
        case_ids: list[str] = []
        for instance, retrieval in zip(development, retrieved, strict=True):
            skill_id = retrieval["retrieved"][0]["skill_id"]
            engine.run({"instance_id": instance["instance_id"], "dataset": instance["dataset"], "question": instance["question"]}, [corpus[skill_id]], client, MODEL)
            case_ids.append(instance["instance_id"])
        if len(relay.bodies) != 80 or len(mock.bodies) != 80:
            raise RuntimeError("proxy acceptance or mock forwarding count was not 80")
        records = []
        for instance_id, incoming, forwarded in zip(case_ids, relay.bodies, mock.bodies, strict=True):
            verify_payload(incoming)
            verify_payload(forwarded)
            records.append({
                "instance_id": instance_id,
                "incoming_payload_sha256": digest(incoming),
                "forwarded_payload_sha256": digest(forwarded),
                "payload_equal": incoming == forwarded,
                "thinking_state": "EXPLICITLY_DISABLED",
                "unexpected_diff_paths": [],
            })
        if not all(record["payload_equal"] for record in records):
            raise RuntimeError("semantic payload changed during proxy forwarding")
        (OUT / "phase-1h-r1-runtime-path-equivalence.jsonl").write_text("".join(canonical(record) + "\n" for record in records), encoding="utf-8")
        report = {
            "phase": "SKILLPILOT_PHASE_1H_R1_RUNTIME_PATH_RECOVERY",
            "development_requests_tested": 80,
            "proxy_accepted": 80,
            "mock_upstream_received": 80,
            "payload_equality_count": 80,
            "unexpected_body_diffs": 0,
            "construction_errors": 0,
            "real_deepseek_requests": 0,
            "heldout_reads": 0,
            "reserve_reads": 0,
            "route_alias": "/v1/chat/completions -> existing ProxyHandler.do_POST",
            "same_telemetry_handler": True,
            "gate_status": "SKILLPILOT_PHASE_1H_R1_RUNTIME_GATE_PASS",
        }
        (OUT / "phase-1h-r1-runtime-recovery-integrity.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(report["gate_status"])
    finally:
        relay.shutdown(); proxy.shutdown(); mock.shutdown()
        relay.server_close(); proxy.server_close(); mock.server_close()


if __name__ == "__main__":
    main()
