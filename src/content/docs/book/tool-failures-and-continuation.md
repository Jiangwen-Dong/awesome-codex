---
title: Tool Failures and Continuation
description: Follow a malformed checklist call from validation to the next model request.
---

[One Turn, One Tool Call](../one-turn-one-tool-call/) traces a successful command. This chapter follows a narrower failure case. The mock model calls `update_plan` with a valid JSON object that omits its required `plan` field. Codex can report that validation error and make another model request within the same turn. [Argument type](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/protocol/src/plan_tool.rs#L17-L29) · [Fixture call](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/tool_harness.rs#L230-L261)

**Evidence.** Source and upstream integration fixture inspected for [Codex CLI 0.172.0](https://github.com/openai/codex/tree/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs). The fixture scripts the model’s response to the failure.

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

## Locate the failure

Check whether the call reached a handler, whether the handler changed state, and what arrived back in the next request. This fixture reaches argument validation. It emits no checklist update and returns an error string tied to the call. In a separate shell test, a command that cannot be found is accepted by the execution layer as a process result. The two tests inspect different failure stages. [Validation fixture](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/tool_harness.rs#L292-L319) · [Command-not-found case](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/exec.rs#L117-L127)

## Research question

Do field-specific validation errors help a model recover within one attempt? Script the same bad call and return either a short generic rejection or an error naming the missing field. Hold the task, schema, and model fixed. Measure whether the next action supplies valid arguments, asks for missing user input, or gives up.

## Check your understanding

1. Which event would indicate that the checklist update took effect?
2. Which item lets the model associate the validation error with its rejected call?

**Answers.** `PlanUpdate` indicates an accepted checklist update. The `function_call_output` ties the error to the call through `call_id`.

Continue with [Context Compaction and Resume](../context-compaction-and-resume/) to see how later turns recover history across a restart.
