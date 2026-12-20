---
title: One Turn, One Tool Call
description: Trace one Codex tool call from the mock model's request to the result sent in the next request.
---

How does a model’s proposed action become an observation the model can use? This chapter follows one integration test in the public Rust source for [Codex CLI 0.172.0](https://github.com/openai/codex/tree/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs). Read the [architecture overview](../../architecture/) for the surrounding components.

**Evidence.** This walkthrough follows the Rust implementation and its upstream test. A separate 0.172.0 CLI probe ran the teaching command against a local scripted provider and checked result delivery in the second request. [Run the CLI probe](../../research/#run-the-pinned-cli-against-a-scripted-provider)

## One turn contains two model requests

A **thread** holds the conversation state. A **turn** starts work against that state and can make several model requests before it completes. Additional [steering input](../steering-an-active-turn/) can join the same turn. App Server submits input through `start_or_steer_turn`. The integration test uses the same core method directly, and the regular task runs the turn through `run_turn`. [App Server submission](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/app-server/src/request_processors/turn_processor.rs#L722-L741) · [Regular task](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/tasks/regular.rs#L137-L174)

The fixture scripts two responses from a mock model server. The first requests `exec_command` with `echo tool harness`. The second returns the assistant message “all done.” Codex executes the command between those responses. [Test setup](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/tool_harness.rs#L64-L124)

```text
User input
  → model request 1
  ← function_call: exec_command, call_id = exec-command-tool-call
  → command execution: echo tool harness
  → model request 2 includes function_call_output with the same call_id
  ← final assistant message
  → TurnComplete
```

## Read the two records side by side

The provider event travels **into** the harness. The next request travels **out**. These excerpts omit unrelated fields. The first `arguments` value is JSON encoded inside a string. The second `output` value is a human-readable transcript.

```json
{
  "type": "function_call",
  "name": "exec_command",
  "call_id": "exec-command-tool-call",
  "arguments": "{\"cmd\":\"echo tool harness\",\"login\":false}"
}
```

```json
{
  "type": "function_call_output",
  "call_id": "exec-command-tool-call",
  "output": "Wall time: 0.01 seconds\nProcess exited with code 0\nOutput:\ntool harness\n"
}
```

An ID search alone would find the original call as well as its result. First filter on `type`. Then compare `call_id`. Only then read the status and text. [Change these fields in the lab](../../trace-lab/).

## Follow the implementation

| Step | What the code does |
|---|---|
| Build the request | `run_turn` takes a snapshot of conversation history for the sampling request. The `Prompt` type holds ordered input items, tool definitions, and base instructions. [History snapshot](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/turn.rs#L657-L673) · [Prompt fields](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/client_common.rs#L21-L47) |
| Decode the call | `ToolRouter::build_tool_call` converts the model’s `FunctionCall` into a `ToolCall`, carrying forward the tool name, arguments, and `call_id`. The output handler records the call, queues execution, and marks the turn as needing follow-up. [Call conversion](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/tools/router.rs#L278-L309) · [Output handler](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/stream_events_utils.rs#L354-L421) |
| Execute the action | `ExecCommandHandler` selects the execution environment, parses the arguments, and prepares the command for the process manager. The command’s output becomes the observation for this call. [Command handler](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/tools/handlers/unified_exec/exec_command.rs#L129-L225) |
| Feed back the result | The sampling code drains tool results into conversation history. The next iteration takes a new history snapshot, now including the tool output. Once the turn has resolved its follow-up work, the loop enters its completion checks. [Collect results](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/turn.rs#L3928-L3940) · [Record results](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/turn.rs#L2975-L2996) · [Completion path](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/turn.rs#L852-L865) |

## What the test checks

After receiving `TurnComplete`, the test inspects the mock server’s captured **second request**. It looks for an input item of type `function_call_output` with the expected `call_id` and verifies that the returned text reports exit code `0` and contains the line `tool harness`. The assertion checks delivery at the provider boundary, where the next model call receives its input. This chapter traces the fixture and its assertions from source. [Request lookup](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/common/responses.rs#L359-L386) · [Test assertions](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/tool_harness.rs#L126-L135)

The mock supplies both the tool choice and final wording. The test therefore isolates the harness’s execution and result delivery. A live-model evaluation would answer a different question about whether the model selects an appropriate tool and interprets its output correctly.

## Trace the identifiers

In the downloadable example, look up `exec-command-tool-call` in two places. The provider event’s `item.arguments` names the command. In the next request, the `input` item with type `function_call_output` carries the exit status and output as text. A call ID can match even when execution fails. The checker therefore verifies both the ID and the reported outcome. [Provider event](/awesome-codex/labs/tool-call/01-provider-event.json) · [Next request](/awesome-codex/labs/tool-call/02-next-model-request.json)

The [Research Lab](../../research/#practice-on-a-tool-result) lets you change the ID while keeping the output fixed. [Scripted call](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/tool_harness.rs#L78-L95) · [Call ID lookup](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/tool_harness.rs#L36-L47)

## Test a stronger claim

The Rust [lookup helper](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/common/responses.rs#L379-L387) uses `find`. It returns the first item with the matching type and call ID. The [output assertion](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/tool_harness.rs#L126-L133) checks the format of the transcript, including the wall time, exit line and exact output. It allows optional chunk and token-count lines.

| Change to the reduced request | What to expect |
|---|---|
| Change only the output’s call ID | No matching result. The original request item still exists. |
| Keep the ID but report exit code 1 | The lookup succeeds and the transcript check fails. |
| Append a second identical matching output | The first-match lookup can still succeed. The [Python checker](/awesome-codex/labs/tool-call/check.py) deliberately rejects duplicates. |

The duplicate case shows why **found a result** and **found exactly one result** are different claims. The same distinction matters with multiple workers and retries. Always identify the unit the test is counting. In [Review a Change](../../guides/code-review/), use this distinction to find a regression in a proposed simplification.

## Research question

**What makes a tool result usable at the next decision?** In a task that reads a versioned data file, a read could return successfully with the correct call ID and still contain the wrong file version. A controlled study could hold the call ID and response shape fixed while changing only the version, then measure whether a consumer proceeds, requests the right input, or flags the mismatch.

## Check your understanding

1. Why does the fixture need two model requests within one turn?
2. Which assertion would fail if the command ran but its output was recorded under a different call ID?
3. Why could a first-match check pass even if the result was recorded twice?

<details>
<summary>Compare your answers</summary>

1. The model proposes an action in response one. Only after it runs can the harness put the observation in request two.
2. A changed result ID breaks the output lookup before the transcript is checked.
3. A first-match search stops on the first valid item. To test uniqueness, collect and count every matching output.

</details>

Continue with [Prompt Construction and Tool Declarations](../prompt-construction-and-tool-declarations/) to see how the available tools reach the model in the first place.
