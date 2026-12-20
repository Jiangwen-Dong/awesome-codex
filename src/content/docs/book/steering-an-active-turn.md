---
title: Steering an Active Turn
description: Follow an App Server steering request into an active turn and inspect the next model input.
---

A tool may be running when a user adds a clarification. App Server’s `turn/steer` RPC lets the client target the current turn explicitly. The successful reply tells the client which turn accepted the input. A later provider request shows what the model can use. [App Server guide](https://learn.chatgpt.com/docs/app-server) · [Protocol types](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/app-server-protocol/src/protocol/v2/turn.rs#L323-L362)

**Evidence.** The upstream test in [Codex CLI 0.172.0](https://github.com/openai/codex/tree/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs) uses a local command and a scripted provider. We also [ran a separate App Server comparison](#hold-a-response-open) with that release and no shell command.

## A correction in flight

You requested a report for `scores-v1.csv`. While a command is running, you notice that the filename should be `scores-v2.csv`. The client already has the current thread and turn IDs. Here is an illustrative App Server request with shortened IDs, using the [pinned parameter names](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/app-server-protocol/src/protocol/v2/turn.rs#L323-L362).

```json
{
  "id": 41,
  "method": "turn/steer",
  "params": {
    "threadId": "thread-A",
    "expectedTurnId": "turn-7",
    "clientUserMessageId": "correction-1",
    "input": [
      {"type": "text", "text": "Use scores-v2.csv for this report."}
    ]
  }
}
```

`41` pairs the RPC request with its reply. `turn-7` protects against a stale correction arriving during turn 8. `correction-1` lets a client recognize the submitted user message when an item notification arrives. The [fixture](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/app-server/tests/suite/v2/turn_steer.rs#L336-L360) also supplies a separate context item. Use actual IDs from the running client to test this interface.

## Follow the steering request

1. **Name the thread and active turn.** App Server loads the thread, validates the input, and forwards the text, optional client message ID, and expected turn ID to core. A client can reuse the ID from the previous `turn/start` response as `expectedTurnId`. [RPC handler](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/app-server/src/request_processors/turn_processor.rs#L1121-L1172)
2. **Check the precondition and queue the input.** Core checks for an active task and rejects a mismatched turn ID before it queues the message. With an eligible active turn and valid input, core queues the input and returns the active turn’s ID. App Server maps a mismatch to an invalid request error. [Core admission](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/turn_input.rs#L1029-L1063) · [Queue and return](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/turn_input.rs#L1081-L1113) · [RPC errors](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/app-server/src/request_processors/turn_processor.rs#L1181-L1201)
3. **Observe the later input.** In the fixture, the first provider response requests a short sleep. The client sends the text `steer` with the active turn ID. Core’s turn loop can collect pending input as it prepares another request. The fixture checks that the last captured Responses request includes the steering text as a user item. [First tool call](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/app-server/tests/suite/v2/turn_steer.rs#L265-L289) · [Steer request](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/app-server/tests/suite/v2/turn_steer.rs#L330-L360) · [Read pending input](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/turn.rs#L553-L589) · [Captured request](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/app-server/tests/suite/v2/turn_steer.rs#L403-L445)

## Compare the three observations

| Observation | What the assertion measures |
|---|---|
| RPC response | The returned turn ID equals the ID from `turn/start`. [Response assertion](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/app-server/tests/suite/v2/turn_steer.rs#L336-L360) |
| Client notification | An `item/started` notification carries a user message with the submitted client message ID and text. [Notification assertion](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/app-server/tests/suite/v2/turn_steer.rs#L362-L388) |
| Model input | The last captured provider request contains the steering text as a user item. In both fixture cases, the supplied context item precedes it. The cases differ in how that context is represented. [Provider assertions](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/app-server/tests/suite/v2/turn_steer.rs#L409-L445) |

The fixture measures input delivery during an active turn. It scripts the final answer. To study how a model responds to a mid-turn correction, keep the original task and timing fixed, vary only the steering text, and score the model’s first action after it receives the new input. [Run the upstream fixture](../../source-map/#run-the-app-server-steering-fixture)

## What if the turn changed?

| State when the request arrives | What the pinned code or test checks |
|---|---|
| No active turn | The App Server fixture starts a thread without starting work. It expects RPC error `-32600` and a rejection reason of `no_active_turn` in a separate analytics event. [Idle-thread test](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/app-server/tests/suite/v2/turn_steer.rs#L60-L101) |
| Another regular turn is active | The core unit test submits a different expected ID and checks `ExpectedTurnMismatch` with both expected and actual IDs. [Mismatch assertion](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/turn_input_tests.rs#L940-L975) |
| A review or compaction task is active | The admission code rejects those task kinds as non-steerable before queuing the input. [Task-kind gate](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/turn_input.rs#L1047-L1063) |

A client should reconcile its state before trying again. Replacing the expected ID with the newest one automatically could send an old correction to an unrelated task. If the report is already finished, a new request to check v2 may be clearer.

## Hold a response open

Can the correction enter the same turn while the provider is still working on the **first** request? The [local steering experiment](../../research/#compare-an-active-turn-with-an-idle-thread) makes the timing reproducible without guessing how long a command will run.

1. Start an ephemeral thread. Send `turn/steer` before any turn exists. The client receives `-32600` with `no active turn to steer`.
2. Start a turn asking for v1. Wait until the local provider has read request one. Hold its response until the client finishes the next step.
3. Try the wrong `expectedTurnId`. The error again carries `-32600`, this time naming the expected and actual IDs. In the correction case, also submit the example above with the IDs from the running thread and turn.
4. Release the provider response. Compare the client’s user-message events and the exact user text in the captured requests.

| Observation | Only the rejected attempts | Also sent a valid correction |
|---|---|---|
| First provider request | v1 | v1 |
| `item/started` with client ID `correction-1` | None | One, on the original turn |
| Second provider request | None | v1 followed by v2 |
| Turn lifecycle | One start and one completion | One start and one completion |

The same error code described two different mistakes. After admission, the original instruction was still present alongside the correction in request two. A search for `scores-v1.csv` alone would have produced the same match in both runs. Check **order** as well as presence.

These outcomes repeated in three pairs on arm64 macOS with native CLI 0.172.0. The provider scripted text replies. It never asked for a file read. This comparison measures admission and delivery while the first response is pending. The upstream test covers the separate case of a running command.

## Interrupt a turn with a pending approval

Suppose the client has received an approval request for a command, and the user chooses to stop the turn. The client sends `turn/interrupt` with the thread and turn IDs. The fixture follows the pending approval across three observations. [Pending request and interrupt](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/app-server/tests/suite/v2/turn_interrupt.rs#L315-L335)

1. The `serverRequest/resolved` notification carries the original approval **request ID** and thread ID. This lets the client dismiss the correct pending prompt.
2. The `turn/completed` notification reports `Interrupted` on the thread.
3. The replayed trace identifies the tool call by **item ID** (`call_sleep_approval`) and records execution status `Aborted`. [Notification and trace assertions](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/app-server/tests/suite/v2/turn_interrupt.rs#L337-L365)

These observations answer three different questions. Did the pending request close? How did the turn end? What status was recorded for the command? The fixture interrupts while approval is pending. Interruption after a command has already produced side effects needs its own test.

## Research question

When a correction arrives during a read, which file supplies the eventual answer? Give v1 and v2 different known means. Fix the timing relative to the command’s start, record when the correction enters provider input and score the next read and final answer separately. If the provider never receives the correction, mark the run as a delivery failure before analyzing model behavior.

For a harder test, use the [two files in the final exercise](../#final-exercise). They have equal means and different invalid IDs. An evaluation that scores only the mean cannot distinguish them.

## Check your understanding

1. Which ID prevents a delayed client request from steering a different turn?
2. Where would you look to establish that the provider received the steering text?
3. Does an accepted steering message prove that the first command stopped?

<details>
<summary>Compare your answers</summary>

1. Use the originating turn’s ID as `expectedTurnId`. A thread can contain many turns.
2. Locate the new user item in a captured provider request. The RPC reply and client notification answer earlier questions about admission and display.
3. No. Steering adds input to ongoing work. To establish cancellation, inspect the command status and any real effects. An interrupt is a separate operation.

</details>

Continue with [Context Compaction and Resume](../context-compaction-and-resume/) to see how input survives across a different boundary.
