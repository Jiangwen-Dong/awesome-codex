"""Observe turn/steer admission, notification and provider input with native CLI 0.172.0."""

import argparse
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
from threading import Event, Thread

from app_server import app_server, require

ROOT = Path(__file__).resolve().parents[1]
CHAPTER = ROOT / "src/content/docs/book/steering-an-active-turn.md"
ORIGINAL = "Use scores-v1.csv for this report."
CORRECTION = "Use scores-v2.csv for this report."
IDLE = "Ignore this idle request."
STALE = "Ignore this stale request."


def answer(number):
    """A fixed text response with no tool calls. Each response and item gets its own ID."""
    events = [
        {"type": "response.created", "response": {"id": f"resp-{number}"}},
        {"type": "response.output_item.done", "item": {
            "type": "message", "id": f"msg-{number}", "role": "assistant",
            "content": [{"type": "output_text", "text": f"Scripted answer {number}"}],
        }},
        {"type": "response.completed", "response": {"id": f"resp-{number}"}},
    ]
    return "".join(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in events).encode()


def steer(client, arrived, release, accept):
    thread = client.request(2, "thread/start", {"ephemeral": True})["thread"]["id"]

    def reject(number, expected, text):
        return client.request(number, "turn/steer", {
            "threadId": thread, "expectedTurnId": expected,
            "input": [{"type": "text", "text": text}],
        }, error_code=-32600)["message"]

    try:
        require("no active turn" in reject(3, "idle", IDLE), "unexpected idle rejection")
        turn = client.request(4, "turn/start", {
            "threadId": thread, "input": [{"type": "text", "text": ORIGINAL}],
        })["turn"]["id"]
        require(arrived.wait(timeout=15), "no initial provider request")
        mismatch = reject(5, "stale", STALE)
        require("stale" in mismatch and turn in mismatch, "missing expected and actual turn IDs")
        if accept:
            # Substitute the live IDs into the chapter example before sending it.
            block = re.search(r"```json\n(.*?)```", CHAPTER.read_text(encoding="utf-8"), re.S)
            require(block, "missing chapter example")
            example = json.loads(block.group(1))
            require(example["method"] == "turn/steer", "expected a steering example")
            params = dict(example["params"], threadId=thread, expectedTurnId=turn)
            reply = client.request(example["id"], "turn/steer", params)
            require(reply["turnId"] == turn, "correction accepted on another turn")
    finally:
        release.set()

    completed = client.wait_for("turn/completed")
    require(completed["threadId"] == thread and completed["turn"]["id"] == turn
            and completed["turn"]["status"] == "completed", "unexpected turn completion")
    turns = [e["params"]["turn"]["id"] for e in client.notifications if e["method"] == "turn/started"]
    require(turns == [turn], "expected one turn start with the returned ID")
    started = [e["params"] for e in client.notifications if e["method"] == "item/started"]
    messages = [part["text"] for e in started if e["item"]["type"] == "userMessage"
                for part in e["item"]["content"] if part["type"] == "text"]
    require(messages == ([ORIGINAL, CORRECTION] if accept else [ORIGINAL]),
            "unexpected user message notifications")
    corrections = [e for e in started if e["item"].get("clientId") == "correction-1"]
    require(len(corrections) == int(accept), "wrong count of correction notifications")
    if accept:
        event, = corrections
        require(event["threadId"] == thread and event["turnId"] == turn
                and event["item"]["type"] == "userMessage"
                and [p.get("text") for p in event["item"]["content"]] == [CORRECTION],
                "wrong notification identity or content")
    return len(corrections)


def probe(binary, accept):
    arrived, release = Event(), Event()
    requests = []

    class Server(BaseHTTPRequestHandler):
        def do_POST(self):
            if self.path != "/v1/responses" or len(requests) >= 2:
                self.send_error(400, "Unexpected request")
                return
            requests.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
            if len(requests) == 1:
                arrived.set()
                if not release.wait(timeout=25):
                    self.send_error(504, "Steering did not finish")
                    return
            body = answer(len(requests))
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format, *args):
            pass

    with HTTPServer(("127.0.0.1", 0), Server) as server, TemporaryDirectory(prefix="steer-") as temp:
        home = Path(temp) / "home"
        config = home / ".codex"
        config.mkdir(parents=True)
        (config / "config.toml").write_text(f"""
model = "gpt-5-codex"
model_provider = "loopback"
approval_policy = "never"
sandbox_mode = "read-only"
check_for_update_on_startup = false
[analytics]
enabled = false
[features]
enable_request_compression = false
[model_providers.loopback]
name = "Local scripted provider"
base_url = "http://127.0.0.1:{server.server_port}/v1"
wire_api = "responses"
requires_openai_auth = false
supports_websockets = false
request_max_retries = 0
stream_max_retries = 0
""", encoding="utf-8")
        env = {"HOME": str(home), "CODEX_HOME": str(config), "PATH": os.defpath}
        version = subprocess.check_output([binary, "--version"], cwd=temp, env=env, text=True, timeout=10)
        require(version.strip() == "codex-cli 0.172.0", f"expected CLI 0.172.0, got {version.strip()}")
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            with app_server(binary, temp, env) as client:
                corrections = steer(client, arrived, release, accept)
        finally:
            release.set()
            server.shutdown()
            worker.join()

    expected = [[ORIGINAL], [ORIGINAL, CORRECTION]] if accept else [[ORIGINAL]]
    observed = []
    for request in requests:
        # Match these exact user text parts. Other user context can precede the task.
        observed.append([part["text"] for item in request["input"] if item.get("role") == "user"
                         for part in item.get("content", [])
                         if part.get("text") in (IDLE, STALE, ORIGINAL, CORRECTION)])
    require(observed == expected, f"unexpected provider inputs: {observed}")
    condition = "with correction" if accept else "control"
    print(f"PASS: {condition}, idle and stale rejected, correction events={corrections}, "
          f"provider requests={len(requests)}, one completed turn")
    for i, texts in enumerate(observed, 1):
        print(f"  Request {i}: {' | '.join(texts)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("codex", help="Native CLI 0.172.0 executable")
    args = parser.parse_args()
    cli = shutil.which(args.codex)
    if not cli:
        parser.error("Codex executable not found")
    for correct in (False, True):
        probe(str(Path(cli).absolute()), correct)
