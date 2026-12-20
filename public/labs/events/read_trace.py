"""Summarize one codex exec --json turn. This checks lifecycle, not task correctness."""

import argparse
import json
from pathlib import Path
import sys


def summarize(lines):
    state = "waiting"
    for number, line in enumerate(lines, 1):
        try:
            event = json.loads(line)
        except ValueError as error:
            raise ValueError(f"line {number}: invalid JSON ({error})")
        if not isinstance(event, dict) or not isinstance(event.get("type"), str):
            raise ValueError(f"line {number}: expected a typed event")
        kind = event["type"]
        if state == "done":
            raise ValueError(f"line {number}: unexpected event after turn.completed")
        if kind == "turn.started":
            if state != "waiting":
                raise ValueError("more than one turn.started")
            state = "active"
        elif kind == "turn.failed":
            raise ValueError(f"turn.failed: {event.get('error')}")
        elif kind == "error":
            print("Diagnostic:", event.get("message", "unknown"), file=sys.stderr)
        elif kind in ("item.completed", "turn.completed"):
            if state != "active":
                raise ValueError(f"line {number}: {kind} before turn.started")
            if kind == "turn.completed":
                state = "done"
                continue
            item = event.get("item")
            if not isinstance(item, dict) or "type" not in item:
                raise ValueError(f"line {number}: missing item or item type")
            if item["type"] == "command_execution":
                print(item["status"], item["exit_code"], item["command"])
            elif item["type"] == "agent_message":
                print(item["text"])
    if state != "done":
        raise ValueError("missing turn.completed")
    print("turn.completed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path)
    args = parser.parse_args()
    try:
        with args.trace.open(encoding="utf-8") as trace:
            summarize(trace)
    except (OSError, ValueError, KeyError) as error:
        raise SystemExit(f"FAIL: {args.trace}: {error}")
