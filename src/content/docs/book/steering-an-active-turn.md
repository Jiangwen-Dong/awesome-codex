---
title: Steering an Active Turn
description: Follow an App Server steering request into an active turn and inspect the next model input.
---

A tool may be running when a user adds a clarification. App Server’s `turn/steer` RPC lets the client target the current turn explicitly. The successful reply tells the client which turn accepted the input. A later provider request shows what the model can use. [App Server guide](https://learn.chatgpt.com/docs/app-server) · [Protocol types](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/app-server-protocol/src/protocol/v2/turn.rs#L323-L362)

**Evidence.** Source and upstream fixture inspected at [Codex CLI 0.172.0](https://github.com/openai/codex/tree/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs). The fixture uses a local command and a scripted provider.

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

## Interrupt a turn with a pending approval

Suppose the client has received an approval request for a command, and the user chooses to stop the turn. The client sends `turn/interrupt` with the thread and turn IDs. The fixture follows the pending approval across three observations. [Pending request and interrupt](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/app-server/tests/suite/v2/turn_interrupt.rs#L315-L335)

1. The `serverRequest/resolved` notification carries the original approval **request ID** and thread ID. This lets the client dismiss the correct pending prompt.
2. The `turn/completed` notification reports `Interrupted` on the thread.
3. The replayed trace identifies the tool call by **item ID** (`call_sleep_approval`) and records execution status `Aborted`. [Notification and trace assertions](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/app-server/tests/suite/v2/turn_interrupt.rs#L337-L365)

These observations answer three different questions. Did the pending request close? How did the turn end? What status was recorded for the command? The fixture interrupts while approval is pending. Interruption after a command has already produced side effects needs its own test.

## Check your understanding

1. Which ID prevents a delayed client request from steering a different turn?
2. Where would you look to establish that the provider received the steering text?

**Answers.** Use the active `turnId` as `expectedTurnId`. Check the user item in the captured provider request.

Continue with [Context Compaction and Resume](../context-compaction-and-resume/) to see how input survives across a different boundary.
