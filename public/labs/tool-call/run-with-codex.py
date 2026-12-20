"""Run the pinned Codex CLI against a local provider with fixed responses."""

import argparse
from copy import deepcopy
from dataclasses import dataclass
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread
from time import monotonic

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


@dataclass
class Capture:
    requests: list
    events: list
    last_message: str
    attempts: list
    event_times: list


def collect_events(command, root, env):
    """Timestamp each complete JSONL line on the same clock as the HTTP handler."""
    lines = []
    timestamps = []

    def read_stdout(stream):
        for line in stream:
            timestamps.append(monotonic())
            lines.append(line)

    # Drain stdout while the CLI runs. A separate file keeps stderr out of JSONL
    # and avoids blocking either stream on a full pipe.
    log = root / "stderr.log"
    with log.open("wb") as errors, subprocess.Popen(
        command, cwd=root, env=env, stdout=subprocess.PIPE, stderr=errors, encoding="utf-8",
    ) as process:
        reader = Thread(target=read_stdout, args=(process.stdout,), daemon=True)
        reader.start()
        try:
            process.wait(timeout=25)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
            raise SystemExit("FAIL: Codex did not finish within 25 seconds")
        finally:
            reader.join()
    if process.returncode:
        raise SystemExit(f"FAIL: Codex exited with status {process.returncode}\n{log.read_text(encoding='utf-8')}")
    return [json.loads(line) for line in lines], timestamps


def run_probe(codex, scripted_responses, *, use_memories=False, seed_summary=False,
              enable_plan=False, schema=None, fallback=False):
    requests = []
    attempts = []

    class Provider(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def do_GET(self):
            if self.path.split("?", 1)[0] == "/v1/responses":
                upgrade = self.headers.get("Upgrade", "").lower()
                attempts.append((monotonic(), "GET", upgrade))
            self.send_response(404)
            self.send_header("Content-Length", "0")
            self.send_header("Connection", "close")
            self.end_headers()

        def do_POST(self):
            if self.path.split("?", 1)[0] != "/v1/responses" or len(requests) >= len(scripted_responses):
                self.send_error(400, "Unexpected provider request")
                return
            attempts.append((monotonic(), "POST", ""))
            data = self.rfile.read(int(self.headers["Content-Length"]))
            body = scripted_responses[len(requests)]
            requests.append(json.loads(data))
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Connection", "close")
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
supports_websockets = {str(fallback).lower()}
request_max_retries = 0
stream_max_retries = {2 if fallback else 0}
"""
        (codex_home / "config.toml").write_text(config, encoding="utf-8")
        env = {"CODEX_HOME": str(codex_home), "HOME": str(home), "PATH": os.defpath}
        version = subprocess.check_output([codex, "--version"], env=env, cwd=root, text=True).strip()
        if version != "codex-cli 0.172.0":
            raise SystemExit(f"FAIL: expected codex-cli 0.172.0, got {version}")
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        extra = []
        if schema is not None:
            (root / "schema.json").write_text(json.dumps(schema), encoding="utf-8")
            extra = ["--output-schema", "schema.json", "-o", "last.json"]
        try:
            events, event_times = collect_events(
                [codex, "exec", "--ephemeral", "--skip-git-repo-check", "--json",
                 "--sandbox", "read-only", *extra, "Inspect this disposable session."],
                root, env,
            )
        finally:
            server.shutdown()
            worker.join()
        last = root / "last.json"
        last_message = last.read_text(encoding="utf-8") if last.exists() else ""

    if len(requests) != len(scripted_responses):
        raise SystemExit(f"FAIL: expected {len(scripted_responses)} provider requests, got {len(requests)}")
    lifecycle = [event["type"] for event in events if event["type"].startswith("turn.")]
    if lifecycle != ["turn.started", "turn.completed"]:
        raise SystemExit("FAIL: expected one completed CLI turn")
    return Capture(requests, events, last_message, attempts, event_times)


def check_fallback(codex):
    capture = run_probe(codex, [response("resp-1", FINAL_MESSAGE)], fallback=True)
    start = capture.attempts[0][0]
    timeline = [(t, f"{method} /v1/responses {upgrade}".rstrip())
                for t, method, upgrade in capture.attempts]
    notices = 0
    for t, event in zip(capture.event_times, capture.events):
        if event["type"] == "error" and event["message"].startswith("Reconnecting..."):
            notices += 1
            timeline.append((t, "CLI " + event["message"].split(" (", 1)[0]))
        elif event["type"] == "turn.completed":
            timeline.append((t, "CLI turn.completed"))
    for t, observation in sorted(timeline):
        print(f"{(t - start) * 1000:+8.1f} ms  {observation}")
    observed = [(method, upgrade) for _, method, upgrade in capture.attempts]
    if observed != [("GET", "websocket")] * 4 + [("POST", "")]:
        raise SystemExit("FAIL: expected four WebSocket upgrades then one HTTP POST")
    print(f"PASS: four WebSocket upgrade attempts, one HTTP POST, one completed turn, "
          f"{notices} reconnect notice(s)")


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
    capture = run_probe(codex, [response("resp-1", event), response("resp-2", FINAL_MESSAGE)])
    first, second = capture.requests
    if not any(tool.get("name") == "exec_command" for tool in first["tools"]):
        raise SystemExit("FAIL: expected exec_command in the first tool catalog")
    with TemporaryDirectory(prefix="codex-capture-") as work:
        request_path = Path(work) / "request.json"
        request_path.write_text(json.dumps(second), encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(LAB / "check.py"), str(event_path), str(request_path)],
        )
        if result.returncode:
            for item in second["input"]:
                if item["type"] == "function_call_output" and item.get("call_id") == expected_item["call_id"]:
                    print(item["output"], file=sys.stderr)
            raise SystemExit(result.returncode)
    print("PASS: two provider requests and one completed CLI turn")


def check_plan_error(codex, repair=False):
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
    responses = [response("resp-1", call)]
    if repair:
        corrected = deepcopy(call)
        corrected["item"]["call_id"] = "plan-repaired"
        corrected["item"]["arguments"] = json.dumps({
            "plan": [{"step": "Inspect scores", "status": "in_progress"}],
        })
        responses.append(response("resp-2", corrected))
    responses.append(response(f"resp-{len(responses) + 1}", FINAL_MESSAGE))
    capture = run_probe(codex, responses, enable_plan=True)
    first, second = capture.requests[:2]
    if not any(tool.get("name") == "update_plan" for tool in first["tools"]):
        raise SystemExit("FAIL: expected update_plan in the first tool catalog")
    outputs = [
        item["output"] for item in second["input"]
        if item.get("type") == "function_call_output" and item.get("call_id") == call_id
    ]
    if len(outputs) != 1 or "failed to parse function arguments" not in outputs[0]:
        raise SystemExit(f"FAIL: expected a matching plan validation error, got {outputs!r}")
    print(f"PASS: {call_id} returned {outputs[0]}")
    plans = [e["item"] for e in capture.events
             if e["type"] == "item.started" and e["item"]["type"] == "todo_list"]
    if repair:
        accepted = [
            item["output"] for item in capture.requests[2]["input"]
            if item.get("type") == "function_call_output" and item.get("call_id") == "plan-repaired"
        ]
        if accepted != ["Plan updated"] or len(plans) != 1:
            raise SystemExit(f"FAIL: expected one accepted plan, got {accepted!r}, {plans!r}")
        if plans[0]["items"] != [{"text": "Inspect scores", "completed": False}]:
            raise SystemExit(f"FAIL: unexpected checklist {plans[0]!r}")
        print("PASS: plan-repaired returned Plan updated and started one checklist")
    elif plans:
        raise SystemExit("FAIL: malformed call started a checklist")
    print(f"PASS: {len(capture.requests)} provider requests and one completed CLI turn")


def check_schema(codex, scores_dir):
    schema = json.loads((scores_dir / "report.schema.json").read_text(encoding="utf-8"))
    report = json.loads((scores_dir / "wrong-mean.json").read_text(encoding="utf-8"))
    message = deepcopy(FINAL_MESSAGE)
    message["item"]["content"][0]["text"] = json.dumps(report)
    capture = run_probe(codex, [response("resp-1", message)], schema=schema)
    expected = {"name": "codex_output_schema", "type": "json_schema", "strict": True,
                "schema": schema}
    if capture.requests[0].get("text", {}).get("format") != expected:
        raise SystemExit("FAIL: expected the supplied JSON schema in text.format")
    if not capture.last_message or json.loads(capture.last_message) != report:
        raise SystemExit("FAIL: the saved last message does not match the scripted answer")
    print(f"PASS: request declared the schema and -o saved the scripted mean {report['mean']}")


def check_memory(codex):
    for enabled in (True, False):
        capture = run_probe(
            codex, [response("resp-1", FINAL_MESSAGE)], use_memories=enabled, seed_summary=True,
        )
        request, = capture.requests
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
    parser.add_argument("probe", choices=("tool-call", "plan-error", "plan-repair", "memory",
                                          "schema", "fallback"))
    parser.add_argument("codex", help="Path to the native Codex CLI 0.172.0 executable")
    parser.add_argument("--scores-dir", type=Path, default=LAB.parent / "scores",
                        help="Directory containing report.schema.json and wrong-mean.json")
    args = parser.parse_args()
    codex = shutil.which(args.codex)
    if not codex:
        parser.error("Codex executable could not be found")
    codex = str(Path(codex).absolute())
    if args.probe == "tool-call":
        check_tool_call(codex)
    elif args.probe in ("plan-error", "plan-repair"):
        check_plan_error(codex, repair=args.probe == "plan-repair")
    elif args.probe == "schema":
        check_schema(codex, args.scores_dir)
    elif args.probe == "fallback":
        check_fallback(codex)
    else:
        check_memory(codex)


if __name__ == "__main__":
    main()
