---
title: Model Requests and Streaming
description: Follow a serialized model request and see how streaming text becomes an identifiable conversation item.
---

A client can display text before Codex has a completed assistant message to record. Start with [Prompt Construction](../prompt-construction-and-tool-declarations/) for the model input. This chapter follows the outgoing request and the incoming events in a scripted text response.

**Evidence.** Source and upstream assertions inspected at [Codex CLI 0.172.0](https://github.com/openai/codex/tree/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs). The server-sent events (SSE) below come from a mock provider.

## Separate requests, items, and turns

| Unit | What it identifies |
|---|---|
| Provider response | One response to a model request. A turn can require a second request when a tool result becomes available. [Tool-call fixture](../one-turn-one-tool-call/#what-the-test-checks) |
| Output item | One message, tool request, or other unit in that response. The text fixture uses the same message item ID at start and completion. [Item assertions](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/items.rs#L427-L456) |
| Codex turn | A unit of runtime work that can accept additional user input through steering. The fixture’s delta event identifies the thread, turn, and item together. [Delta event](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/turn.rs#L2758-L2768) |

## Follow the stream

1. **Build the request.** The provider client takes the formatted input and selected model slug. The request includes tool definitions where applicable and sets `stream: true`. [Responses request](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/client.rs#L1376-L1398)
2. **Decode the events.** The SSE parser maps `response.output_text.delta` to `OutputTextDelta` and parses `response.output_item.done` as a complete `ResponseItem`. An item can finish before the provider marks the response complete. [Event decoder](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/codex-api/src/sse/responses.rs#L400-L421) · [Fixture sequence](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/items.rs#L411-L418)
3. **Publish visible text.** In the ordinary assistant-message path, Codex uses the active item’s ID, parses the delta, and emits the visible text with its thread and turn IDs. The fixture observes this core event. [Active item handling](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/turn.rs#L3756-L3773) · [Delta emitter](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/turn.rs#L2758-L2768)
4. **Finalize and record the message.** When the finished item reaches the non-tool branch, Codex finalizes its client-facing item and records the completed response item for conversation history. A completed tool call follows a separate dispatch path. [Output item dispatch](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/turn.rs#L3457-L3475) · [Non-tool finalization](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/stream_events_utils.rs#L423-L467) · [History recording](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/stream_events_utils.rs#L93-L113)

## Read the fixture

The mock provider starts message `msg-1`, streams the text `streamed response`, completes that message with its full text, and then completes the response. The test waits for a started item, a text delta, and a completed item. It checks the delta’s exact text and thread, turn, and item IDs. It also checks that the completed item has the same ID as the started item. These assertions establish identity across the core event sequence. Inspect the recording code separately for the history claim. [Fixture input](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/items.rs#L399-L425) · [Fixture assertions](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/items.rs#L427-L458)

## Count transport attempts during recovery

The retry handler checks whether the stream error is retryable. On the bounded retry path, a required HTTP fallback or an exhausted retry budget can switch the session away from WebSockets. The model client disables WebSockets for that session and clears its cached WebSocket connection. [Retry decision](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/responses_retry.rs#L102-L115) · [Transport switch](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/responses_retry.rs#L135-L162) · [Session state](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/client.rs#L865-L885)

| What you count | What each fixture observes |
|---|---|
| Network attempts | With two stream retries and zero HTTP request retries configured, the two-turn fixture counts **four GETs and two POSTs** on `/responses`. Its comments attribute the GETs to a prewarm, an initial attempt, and two retries on the first turn. The assertions check aggregate counts across both turns. [Setup and assertions](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/websocket_fallback.rs#L267-L298) |
| Client-visible retry events | A separate single-turn fixture checks the messages emitted before completion. The release build reports the second reconnect. The debug build reports both. Counting those messages will undercount attempts in the release build. [Reporting rule](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/responses_retry.rs#L159-L178) · [Event assertions](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/websocket_fallback.rs#L228-L248) |

For a latency experiment, record transport attempts at the server and timestamp the client’s first delta separately. A connection attempt, a completed Responses request, and a user-visible turn measure different pieces of work.

## Research question

How does an event consumer behave when a stream breaks between the last text delta and item completion? Replay the same text twice, once with the terminal item and once with a controlled interruption. Compare time to first visible text and whether the consumer commits a final message. Keep the final text and event timestamps before the interruption fixed.

## Check your understanding

1. Which identifiers let a client attach a delta to the right item?
2. If the stream shows text, which event tells you that the item has finished?
3. Why would a release client show fewer reconnect messages than the server saw connection attempts?

**Answers.** Use the thread, turn, and item IDs in the core delta. For the text fixture, check the completed item event with the same item ID. The release build suppresses the first WebSocket retry notice, and a prewarm can also generate a network attempt.

Continue with [Tool Failures and Continuation](../tool-failures-and-continuation/) to follow a completed tool call that yields a validation error.
