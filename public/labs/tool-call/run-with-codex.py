"""Run the pinned Codex CLI against a local provider with fixed responses."""

import argparse
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread

LAB = Path(__file__).resolve().parent
MEMORY_MARKER = "Pinned memory probe marker: violet canoe 172."
FINAL_MESSAGE = {
    "type": "response.output_item.done",
    "item": {
        "type": "message",
        "role": "assistant",
        "id": "msg-1",
        "content": [{"type": "output_text", "text": "all done"}],
    },
}


def response(response_id, item):
    events = [
        {"type": "response.created", "response": {"id": response_id}},
        item,
        {
            "type": "response.completed",
            "response": {
                "id": response_id,
                "usage": {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0},
            },
        },
    ]
    return "".join(
        f"event: {event['type']}\ndata: {json.dumps(event)}\n\n" for event in events
    ).encode()


def run_probe(codex, scripted_responses, use_memories=False, seed_summary=False, enable_plan=False):
    requests = []

    class Provider(BaseHTTPRequestHandler):
        def do_POST(self):
            if self.path.split("?", 1)[0] != "/v1/responses" or len(requests) >= len(scripted_responses):
                self.send_error(400, "Unexpected provider request")
                return
            data = self.rfile.read(int(self.headers["Content-Length"]))
            body = scripted_responses[len(requests)]
            requests.append(json.loads(data))
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format, *args):
            pass

    with HTTPServer(("127.0.0.1", 0), Provider) as server, TemporaryDirectory(prefix="codex-probe-") as work:
        root = Path(work)
        home = root / "home"
        codex_home = home / ".codex"
        codex_home.mkdir(parents=True)
        if seed_summary:
            summary = codex_home / "memories" / "memory_summary.md"
            summary.parent.mkdir()
            summary.write_text(f"{MEMORY_MARKER}\n", encoding="utf-8")

        config = f"""
model = "gpt-5-codex"
model_provider = "loopback"
approval_policy = "never"
check_for_update_on_startup = false
[analytics]
enabled = false
[features]
enable_request_compression = false
memories = {str(seed_summary).lower()}
[tools.update_plan]
enabled = {str(enable_plan).lower()}
[memories]
version = "v1"
generate_memories = false
use_memories = {str(use_memories).lower()}
[model_providers.loopback]
name = "Local scripted provider"
base_url = "http://127.0.0.1:{server.server_port}/v1"
wire_api = "responses"
requires_openai_auth = false
supports_websockets = false
request_max_retries = 0
stream_max_retries = 0
"""
        (codex_home / "config.toml").write_text(config, encoding="utf-8")
        env = {"CODEX_HOME": str(codex_home), "HOME": str(home), "PATH": os.defpath}
        version = subprocess.check_output([codex, "--version"], env=env, cwd=root, text=True).strip()
        if version != "codex-cli 0.172.0":
            raise SystemExit(f"FAIL: expected codex-cli 0.172.0, got {version}")
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            result = subprocess.run(
                [codex, "exec", "--ephemeral", "--skip-git-repo-check", "--json",
                 "--sandbox", "read-only", "Inspect this disposable session."],
                cwd=root, env=env, capture_output=True, text=True, timeout=25,
            )
        finally:
            server.shutdown()
            worker.join()

    if result.returncode:
        raise SystemExit(f"FAIL: Codex exited with status {result.returncode}\n{result.stderr}")
    if len(requests) != len(scripted_responses):
        raise SystemExit(f"FAIL: expected {len(scripted_responses)} provider requests, got {len(requests)}")
    events = [json.loads(line) for line in result.stdout.splitlines()]
    if sum(event["type"] == "turn.completed" for event in events) != 1:
        raise SystemExit("FAIL: expected one completed CLI turn")
    return requests


def check_tool_call(codex):
    event_path = LAB / "01-provider-event.json"
    event = json.loads(event_path.read_text(encoding="utf-8"))
    # Keep the provider's only tool action fixed to the teaching command.
    expected_item = {
        "type": "function_call",
        "call_id": "exec-command-tool-call",
        "name": "exec_command",
        "arguments": '{"cmd":"echo tool harness","login":false}',
    }
    if event != {"type": "response.output_item.done", "item": expected_item}:
        raise SystemExit("FAIL: expected the original handbook provider event")
    first, second = run_probe(codex, [response("resp-1", event), response("resp-2", FINAL_MESSAGE)])
    if not any(tool.get("name") == "exec_command" for tool in first["tools"]):
        raise SystemExit("FAIL: expected exec_command in the first tool catalog")
    with TemporaryDirectory(prefix="codex-capture-") as work:
        capture = Path(work) / "request.json"
        capture.write_text(json.dumps(second), encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(LAB / "check.py"), str(event_path), str(capture)],
        )
        if result.returncode:
            for item in second["input"]:
                if item["type"] == "function_call_output" and item.get("call_id") == expected_item["call_id"]:
                    print(item["output"], file=sys.stderr)
            raise SystemExit(result.returncode)
    print("PASS: two provider requests and one completed CLI turn")


def check_plan_error(codex):
    call_id = "plan-tool-invalid"
    call = {
        "type": "response.output_item.done",
        "item": {
            "type": "function_call",
            "call_id": call_id,
            "name": "update_plan",
            "arguments": json.dumps({"explanation": "Missing plan data"}),
        },
    }
    first, second = run_probe(
        codex, [response("resp-1", call), response("resp-2", FINAL_MESSAGE)], enable_plan=True,
    )
    if not any(tool.get("name") == "update_plan" for tool in first["tools"]):
        raise SystemExit("FAIL: expected update_plan in the first tool catalog")
    outputs = [
        item["output"] for item in second["input"]
        if item.get("type") == "function_call_output" and item.get("call_id") == call_id
    ]
    if len(outputs) != 1 or "failed to parse function arguments" not in outputs[0]:
        raise SystemExit(f"FAIL: expected a matching plan validation error, got {outputs!r}")
    print(f"PASS: {call_id} returned {outputs[0]}")
    print("PASS: two provider requests and one completed CLI turn")


def check_memory(codex):
    for enabled in (True, False):
        request, = run_probe(
            codex, [response("resp-1", FINAL_MESSAGE)], use_memories=enabled, seed_summary=True,
        )
        found = any(
            MEMORY_MARKER in part.get("text", "")
            for item in request["input"] if item.get("role") == "developer"
            for part in item.get("content", [])
        )
        setting = str(enabled).lower()
        if found != enabled:
            raise SystemExit(f"FAIL: unexpected developer-message marker with use_memories={setting}")
        print(f"PASS: use_memories={setting}, marker {'present' if found else 'absent'}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("probe", choices=("tool-call", "plan-error", "memory"))
    parser.add_argument("codex", help="Path to the native Codex CLI 0.172.0 executable")
    args = parser.parse_args()
    codex = shutil.which(args.codex)
    if not codex:
        parser.error("Codex executable could not be found")
    codex = str(Path(codex).absolute())
    if args.probe == "tool-call":
        check_tool_call(codex)
    elif args.probe == "plan-error":
        check_plan_error(codex)
    else:
        check_memory(codex)


if __name__ == "__main__":
    main()
