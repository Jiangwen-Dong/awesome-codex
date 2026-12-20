import json
import sys

TOOL = {
    "name": "score_rule",
    "description": "Return the allowed score range.",
    "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    "annotations": {"readOnlyHint": True},
}

for line in sys.stdin:
    request = json.loads(line)
    if "id" not in request:
        continue

    method = request["method"]
    params = request.get("params", {})
    reply = {"jsonrpc": "2.0", "id": request["id"]}

    if method == "initialize":
        reply["result"] = {
            "protocolVersion": "2025-11-25",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "score-rules", "version": "1.0.0"},
        }
    elif method == "ping":
        reply["result"] = {}
    elif method == "tools/list":
        reply["result"] = {"tools": [TOOL]}
    elif method == "tools/call":
        if params.get("name") == TOOL["name"] and params.get("arguments", {}) == {}:
            reply["result"] = {
                "content": [{"type": "text", "text": "Valid scores are in [0, 1], inclusive."}]
            }
        else:
            reply["error"] = {"code": -32602, "message": "Expected score_rule with no arguments"}
    else:
        reply["error"] = {"code": -32601, "message": "Method not found"}

    print(json.dumps(reply), flush=True)
