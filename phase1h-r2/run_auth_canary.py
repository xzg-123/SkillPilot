"""One synthetic infrastructure canary; no benchmark input is read."""
from __future__ import annotations

import json
import os
from pathlib import Path

from openai import OpenAI

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "phase1h-r2" / "artifacts"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    result = {"artifact_type": "INFRASTRUCTURE_AUTH_CANARY_NOT_BENCHMARK", "executed": True, "model": "deepseek-v4-flash"}
    try:
        client = OpenAI(base_url=os.environ["OPENAI_API_BASE"], api_key=os.environ["OPENAI_API_KEY"])
        response = client.chat.completions.create(
            model="deepseek-v4-flash",
            messages=[{"role": "user", "content": "Reply exactly: OK"}],
            temperature=0.7,
            max_tokens=4096,
            extra_body={"thinking": {"type": "disabled"}},
        )
        result.update({"http_success": True, "valid_completion_present": bool(response.choices and response.choices[0].message.content), "authentication_error": False})
    except Exception as exc:  # No provider body or secret is persisted.
        status = getattr(exc, "status_code", None)
        result.update({"http_success": False, "valid_completion_present": False, "authentication_error": status == 401, "http_status": status, "error_type": type(exc).__name__})
    (OUT / "phase-1h-r2-auth-canary.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if not result["http_success"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
