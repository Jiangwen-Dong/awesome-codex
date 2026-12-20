"""Check a reduced single-call trace, including the reported command result."""

import argparse
import json
from pathlib import Path


def check(event, request):
    call = event.get("item")
    if event.get("type") != "response.output_item.done" or not isinstance(call, dict):
        raise ValueError("expected a completed output item")
    if call.get("type") != "function_call" or call.get("name") != "exec_command":
        raise ValueError("expected an exec_command function call")
    call_id = call.get("call_id")
    if not isinstance(call_id, str) or not call_id.strip():
        raise ValueError("expected a nonempty call_id")
    arguments = json.loads(call["arguments"])
    if not isinstance(arguments, dict) or arguments.get("cmd") != "echo tool harness":
        raise ValueError("expected the teaching command 'echo tool harness'")

    items = request.get("input")
    if not isinstance(items, list) or not all(isinstance(item, dict) for item in items):
        raise ValueError("expected an input array of items")
    outputs = [
        item.get("output") for item in items
        if item.get("type") == "function_call_output" and item.get("call_id") == call_id
    ]
    if len(outputs) != 1:
        raise ValueError(f"expected one result with call_id {call_id}, found {len(outputs)}")
    if not isinstance(outputs[0], str):
        raise ValueError("expected a text output")

    lines = outputs[0].splitlines()
    if lines.count("Output:") != 1:
        raise ValueError("expected one Output: line")
    boundary = lines.index("Output:")
    statuses = [line for line in lines[:boundary] if line.startswith("Process exited with code ")]
    if statuses != ["Process exited with code 0"]:
        raise ValueError("expected exit code 0 before the output")
    if lines[boundary + 1:] != ["tool harness"]:
        raise ValueError("expected output 'tool harness'")
    return call_id


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("provider_event", type=Path)
    parser.add_argument("next_request", type=Path)
    args = parser.parse_args()
    try:
        event = json.loads(args.provider_event.read_text(encoding="utf-8"))
        request = json.loads(args.next_request.read_text(encoding="utf-8"))
        if not isinstance(event, dict) or not isinstance(request, dict):
            raise ValueError("expected two JSON objects")
        call_id = check(event, request)
    except (KeyError, OSError, TypeError, ValueError) as error:
        raise SystemExit(f"FAIL: {error}")
    print(f"PASS: {call_id} matched exit code 0 and output 'tool harness'")


if __name__ == "__main__":
    main()
