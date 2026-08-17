"""Local-only credential-chain and header-forwarding gate; never contacts DeepSeek."""
from __future__ import annotations

import http.client
import json
import os
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from openai import OpenAI
from phase0r.telemetry.deepseek_telemetry_proxy import TelemetryHTTPServer, TelemetryProxy

OUT = ROOT / "phase1h-r2" / "artifacts"


class MockHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def do_POST(self):
        self.server.authorization = self.headers.get("Authorization")
        self.server.body = self.rfile.read(int(self.headers.get("Content-Length", "0")))
        response = json.dumps({"id":"offline-auth","object":"chat.completion","created":0,"model":"deepseek-v4-flash","choices":[{"index":0,"message":{"role":"assistant","content":"OK"},"finish_reason":"stop"}],"usage":{"prompt_tokens":1,"prompt_cache_hit_tokens":0,"prompt_cache_miss_tokens":1,"completion_tokens":1,"total_tokens":2}}).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(response))); self.end_headers(); self.wfile.write(response)


class RelayHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", "0")))
        self.server.authorization = self.headers.get("Authorization")
        self.server.body = body
        connection = http.client.HTTPConnection("127.0.0.1", self.server.target_port)
        headers = {key: value for key, value in self.headers.items() if key.lower() not in {"host", "content-length"}}
        headers["Host"] = f"127.0.0.1:{self.server.target_port}"; headers["Content-Length"] = str(len(body))
        connection.request("POST", self.path, body=body, headers=headers)
        upstream = connection.getresponse(); response = upstream.read()
        self.send_response(upstream.status)
        for key, value in upstream.getheaders():
            if key.lower() not in {"connection", "content-length", "transfer-encoding"}: self.send_header(key, value)
        self.send_header("Content-Length", str(len(response))); self.end_headers(); self.wfile.write(response); connection.close()


def start(server):
    thread = threading.Thread(target=server.serve_forever, daemon=True); thread.start()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    openai_key = os.environ.get("OPENAI_API_KEY", "")
    deepseek_key = os.environ.get("DEEPSEEK_API_KEY", "")
    if not deepseek_key:
        raise RuntimeError("DEEPSEEK_API_KEY is missing or empty")
    mock = ThreadingHTTPServer(("127.0.0.1", 0), MockHandler); mock.authorization = None; mock.body = None; start(mock)
    proxy = TelemetryHTTPServer(("127.0.0.1", 0), TelemetryProxy(f"http://127.0.0.1:{mock.server_port}", OUT / "phase-1h-r2-offline-proxy-telemetry.jsonl", ROOT / "phase0r" / "telemetry" / "deepseek-v4-flash-pricing-snapshot.json")); start(proxy)
    relay = ThreadingHTTPServer(("127.0.0.1", 0), RelayHandler); relay.target_port = proxy.server_port; relay.authorization = None; relay.body = None; start(relay)
    try:
        client = OpenAI(base_url=f"http://127.0.0.1:{relay.server_port}/v1/", api_key=deepseek_key, max_retries=0)
        client.chat.completions.create(model="deepseek-v4-flash", messages=[{"role":"user","content":"Reply exactly: OK"}], temperature=0.7, max_tokens=4096, extra_body={"thinking":{"type":"disabled"}})
        client_auth = relay.authorization
        upstream_auth = mock.authorization
        result = {
            "client_authorization_present": bool(client_auth),
            "proxy_receives_authorization": bool(client_auth),
            "mock_upstream_receives_authorization": bool(upstream_auth),
            "authorization_preserved_exactly_in_memory": bool(client_auth and client_auth == upstream_auth),
            "authorization_scheme": "Bearer" if client_auth and client_auth.startswith("Bearer ") else "UNEXPECTED",
            "payload_preserved_exactly_in_memory": relay.body == mock.body,
            "real_deepseek_requests": 0,
        }
        audit = {
            "credential_source_present": {"OPENAI_API_KEY": bool(openai_key), "DEEPSEEK_API_KEY": bool(deepseek_key)},
            "credential_sources_equal": openai_key == deepseek_key,
            "r1_formal_credential_source": "OPENAI_API_KEY",
            "r2_candidate_credential_source": "DEEPSEEK_API_KEY",
            "endpoint_configuration": "https://api.deepseek.com",
            "authorization_present": result["client_authorization_present"],
            "authorization_forwarded": result["mock_upstream_receives_authorization"],
            "authorization_exact_forward_in_memory_check": result["authorization_preserved_exactly_in_memory"],
        }
        (OUT / "phase-1h-r2-auth-chain-audit.json").write_text(json.dumps(audit, indent=2, sort_keys=True) + "\n")
        (OUT / "phase-1h-r2-header-forwarding-test.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
        if not all((result["client_authorization_present"], result["mock_upstream_receives_authorization"], result["authorization_preserved_exactly_in_memory"], result["payload_preserved_exactly_in_memory"])):
            raise RuntimeError("offline authorization forwarding check failed")
        print("SKILLPILOT_PHASE_1H_R2_OFFLINE_HEADER_GATE_PASS")
    finally:
        relay.shutdown(); proxy.shutdown(); mock.shutdown(); relay.server_close(); proxy.server_close(); mock.server_close()


if __name__ == "__main__": main()
