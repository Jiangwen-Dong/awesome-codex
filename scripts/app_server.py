"""Small synchronous stdio client shared by the local handbook probes."""

from contextlib import contextmanager
import json
from queue import Empty, Queue
import subprocess
from threading import Thread
from time import monotonic


def require(condition, message):
    if not condition:
        raise SystemExit(f"FAIL: {message}")


class Client:
    """One outstanding RPC at a time. Keep interleaved notifications for assertions."""

    def __init__(self, process):
        self.process = process
        self.queue = Queue()
        self.notifications = []

    def read_stdout(self):
        try:
            for line in self.process.stdout:
                self.queue.put(line)
        finally:
            self.queue.put(None)

    def send(self, message):
        self.process.stdin.write(json.dumps(message) + "\n")
        self.process.stdin.flush()

    def receive(self, method, deadline):
        try:
            line = self.queue.get(timeout=max(0, deadline - monotonic()))
        except Empty:
            raise SystemExit(f"FAIL: timeout waiting for {method}")
        require(line is not None, f"App Server closed before {method}")
        reply = json.loads(line)
        if "id" not in reply:
            self.notifications.append(reply)
        return reply

    def request(self, number, method, params, *, error_code=None):
        self.send({"id": number, "method": method, "params": params})
        deadline = monotonic() + 20
        while True:
            reply = self.receive(method, deadline)
            if "id" not in reply:
                continue
            require(reply["id"] == number, f"unexpected RPC id during {method}")
            if error_code is not None:
                require(reply.get("error", {}).get("code") == error_code, f"{method}: {reply}")
                return reply["error"]
            require("result" in reply, f"{method}: {reply}")
            return reply["result"]

    def wait_for(self, method):
        """Return the first matching notification, including ones received while waiting for a reply."""
        deadline = monotonic() + 20
        for event in self.notifications:
            if event.get("method") == method:
                return event["params"]
        while True:
            event = self.receive(method, deadline)
            require("id" not in event, f"unexpected RPC while waiting for {method}")
            if event.get("method") == method:
                return event["params"]


@contextmanager
def app_server(codex, repo, env, overrides=()):
    with subprocess.Popen(
        [codex, "app-server", "--listen", "stdio://", *overrides],
        cwd=repo, env=env, encoding="utf-8", stdin=subprocess.PIPE, stdout=subprocess.PIPE,
    ) as process:
        client = Client(process)
        worker = Thread(target=client.read_stdout, daemon=True)
        worker.start()
        try:
            client.request(1, "initialize", {
                "clientInfo": {"name": "handbook", "version": "1.0.0"},
                "capabilities": {"experimentalApi": True},
            })
            client.send({"method": "initialized"})
            yield client
        finally:
            process.stdin.close()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
            worker.join(timeout=2)
