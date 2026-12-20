---
title: Tool Failures and Continuation
description: Follow a malformed checklist call from validation to the next model request.
---

[One Turn, One Tool Call](../one-turn-one-tool-call/) traces a successful command. This chapter follows a narrower failure case. The mock model calls `update_plan` with a valid JSON object that omits its required `plan` field. Codex can report that validation error and make another model request within the same turn. [Argument type](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/protocol/src/plan_tool.rs#L17-L29) · [Fixture call](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/tool_harness.rs#L230-L261)

**Evidence.** The Rust walkthrough follows the handler and a scripted integration test in [Codex CLI 0.172.0](https://github.com/openai/codex/tree/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs). The fixture scripts the model’s response to the failure. The pinned CLI reproduced the error in request two. A second probe [followed a repair](#follow-a-scripted-repair) into request three. [Run the plan-error probe](../../research/#run-the-pinned-cli-against-a-scripted-provider)

## Enable the fixture’s checklist tool

At this revision the base configuration leaves `update_plan` disabled. The upstream fixture sets the core flag directly. The CLI probe uses the equivalent TOML setting in its temporary home and verifies that request one actually declares the tool. The handler also checks the active mode before parsing. [Config cases](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/config/config_tests.rs#L640-L660) · [Fixture setup](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/tool_harness.rs#L231-L251) · [Handler mode check](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/tools/handlers/plan.rs#L78-L98)

```toml
[tools.update_plan]
enabled = true
```

## Trace the rejected call

1. **Reject the arguments before emitting a plan update.** `PlanHandler` deserializes the function arguments into `UpdatePlanArgs`. The missing field yields a `RespondToModel` error. The handler emits `PlanUpdate` only after parsing succeeds. [Handler and parser](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/tools/handlers/plan.rs#L78-L111)
2. **Turn the error into a tool observation.** The direct tool runtime converts the nonfatal error to a `FunctionCallOutput` with the original call ID and the error text. The Rust payload also carries `success = Some(false)`. Its serializer writes the body as the wire output, so the provider request carries the error text. [Error handling](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/tools/parallel.rs#L172-L199) · [Failure output](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/tools/parallel.rs#L501-L525) · [Payload serialization](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/protocol/src/models.rs#L2353-L2367)
3. **Record it and continue.** The response handler queues the invocation and marks follow-up work. The turn drains the resulting output into history. The next sampling iteration reads an updated history snapshot. [Queue and follow-up](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/stream_events_utils.rs#L383-L421) · [Record the output](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/turn.rs#L2975-L2996) · [Next history snapshot](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/turn.rs#L657-L673)

The second request contains an item shaped like this. The full error text includes parser details.

```json
{
  "type": "function_call_output",
  "call_id": "plan-tool-invalid",
  "output": "failed to parse function arguments: missing field ..."
}
```

## What the fixture checks

The test waits for `TurnComplete`, asserts that no `PlanUpdate` event occurred, then inspects the second provider request. The lookup checks the original call ID. The test requires the parse-error text and also checks that a success flag is false if the captured representation supplies one. Its second model response is scripted to complete the turn. [Output lookup](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/tool_harness.rs#L36-L47) · [Event and request assertions](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/tool_harness.rs#L292-L319)

A process exit after execution is a different failure stage. The direct runtime also has a fatal branch that returns a `CodexErr::Fatal` from the tool future. Cancellation can produce an aborted tool result. The trace above establishes continuation for this validation error. [Fatal branch](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/tools/parallel.rs#L176-L186) · [Aborted results](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/tools/parallel.rs#L528-L547)

## Follow a scripted repair

How would you know the next attempt actually repaired the problem? Compare the malformed argument object with a second, valid one.

```json
{"explanation": "Missing plan data"}
```

```json
{"plan": [{"step": "Inspect scores", "status": "in_progress"}]}
```

The handbook’s [plan-repair probe](../../research/#run-the-pinned-cli-against-a-scripted-provider) supplied both calls to CLI 0.172.0 on arm64 macOS. Each attempt has its own ID. All three HTTP requests belong to one CLI turn.

<ol class="exchange not-content" aria-label="Three requests in the plan repair example">
  <li><span>Request 1</span><div><strong>Tool offered</strong>The catalog contains <code>update_plan</code>. The provider returns a call with no <code>plan</code>.</div></li>
  <li><span>Request 2</span><div><strong>Error delivered</strong>The output for <code>plan-tool-invalid</code> reports a parse error. The provider supplies the corrected call.</div></li>
  <li><span>Request 3</span><div><strong>Repair accepted</strong>The output for <code>plan-repaired</code> reads <code>Plan updated</code>. The scripted provider finishes the turn.</div></li>
</ol>

The CLI stream also contained one `todo_list` start with the expected incomplete task. The [CLI mapper](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/exec/src/event_processor_with_jsonl_output.rs#L572-L595) emits a start for a new list and updates an existing list. The [separate upstream success fixture](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/tool_harness.rs#L204-L225) checks the core `PlanUpdate` event, its two steps and the matching tool output. Neither case measures how often a model **chooses** a valid retry after reading an error.

## Locate the failure

Check whether the call reached a handler, whether the handler changed state, and what arrived back in the next request. This fixture reaches argument validation. It emits no checklist update and returns an error string tied to the call. In a separate shell test, a command that cannot be found is accepted by the execution layer as a process result. The two tests inspect different failure stages. [Validation fixture](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/tool_harness.rs#L292-L319) · [Command-not-found case](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/exec.rs#L117-L127)

## Trace an approval decision

A proposed shell command can also stop while Codex is waiting for an approval reply. App Server matches the request to its thread, turn, and command item. Two upstream cases pass different replies to the same fixture. [Request identity](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/app-server/tests/suite/v2/turn_start.rs#L3383-L3403) · [Decision mapping](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/app-server/src/bespoke_event_handling.rs#L2133-L2148)

| Client reply | Completed command status | Text found in a provider request |
|---|---|---|
| Explicit decline | `Declined` | `rejected by user` |
| Object with an unexpected reply shape | `Failed` | `approval request failed` |

In both cases the fixture checks that the completed command item has the original item ID, an absent exit code, and absent aggregated output. It searches the captured Responses request bodies for the reason. That search establishes the presence of the text. The earlier plan-error fixture makes the stronger association between an output item and its call ID. [Cases](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/app-server/tests/suite/v2/turn_start.rs#L3267-L3287) · [Command and provider assertions](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/app-server/tests/suite/v2/turn_start.rs#L3425-L3449)

## Check when a hook changed the result

A tool hook can act before execution or change what the model sees afterward. Compare two synchronous hook fixtures.

| Hook | What the fixture observes |
|---|---|
| `PreToolUse` denies a proposed `git init` in a temporary directory | No `.git` marker exists afterward. The second provider request contains the pre-hook denial under the original call ID. [Command](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/hooks.rs#L3591-L3608) · [Assertions](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/hooks.rs#L3635-L3659) |
| `PostToolUse` blocks the output of `printf blocked-output` | The hook input contains the actual stdout, `blocked-output`. The output item in the second request contains the hook’s reason. [Command](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/hooks.rs#L5577-L5586) · [Assertions](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/hooks.rs#L5617-L5631) |

A model-visible rejection alone leaves execution ambiguous. Inspect the side effect or the hook input alongside the captured request to tell these cases apart.

## Research question

Do field-specific validation errors help a model recover within one attempt? Script the same bad call and return either a short generic rejection or an error naming the missing field. Hold the task, schema, and model fixed. Measure whether the next action supplies valid arguments, asks for missing user input, or gives up.

## Check your understanding

1. Which event would indicate that the checklist update took effect?
2. Which item lets the model associate the validation error with its rejected call?
3. If a provider request carries a hook’s rejection, what evidence would tell you the command actually ran?
4. Why does the repaired attempt need a different call ID?

<details>
<summary>Compare your answers</summary>

1. The core `PlanUpdate` event identifies an accepted change. The CLI exposes a checklist item through its own event mapper.
2. A `function_call_output` carrying the rejected call’s ID associates the error with that attempt.
3. The post-hook input includes actual stdout. For the pre-hook, the fixture checks that the expected filesystem effect is absent.
4. The new ID lets the reader associate the failure and the subsequent success with distinct invocations, even though they use the same tool in the same turn.

</details>

Continue with [Steering an Active Turn](../steering-an-active-turn/) to see how a client adds user input during an active turn.
