---
title: Architecture
description: The main components of the Codex CLI harness and how they exchange information.
---

This overview follows the public [Codex CLI 0.172.0 source tree](https://github.com/openai/codex/tree/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs). A **thread** carries conversation state. A **turn** starts with an input, can receive more input through steering, and may make several model requests before it completes. [App Server turn entry](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/app-server/src/request_processors/turn_processor.rs#L722-L763) · [Core turn loop](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/turn.rs#L657-L745)

## How a turn moves through the harness

The **harness** is the software between your client, the model and its tools. In this example a provider scripts one command followed by a final message. Follow the arrows by reading down the list. The second model request belongs to the same turn as the first.

<ol class="exchange not-content" aria-label="Sequence of one successful tool call">
  <li><span>Client → Core</span><div><strong>Start a turn</strong>Submit a user message on a thread.</div></li>
  <li><span>Core → Provider</span><div><strong>Send request 1</strong>Prepare the history, instructions and tool declarations.</div></li>
  <li><span>Provider → Core</span><div><strong>Receive a call</strong>The response proposes <code>exec_command</code> with a call ID.</div></li>
  <li><span>Core ↔ Tool</span><div><strong>Run and record</strong>Apply policy, execute the command and record the result under that ID.</div></li>
  <li><span>Core → Provider</span><div><strong>Send request 2</strong>The updated history now includes the observation.</div></li>
  <li><span>Core → Client</span><div><strong>Report completion</strong>After the provider answers and follow-up checks resolve, the turn can finish.</div></li>
</ol>

The [tool harness fixture](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/tool_harness.rs#L78-L135) fixes both provider responses. A plain text answer can finish without a tool. A [rejected call followed by a repair](../book/tool-failures-and-continuation/#follow-a-scripted-repair) can require more requests. Count actual requests instead of assuming a fixed number.

## Find the component that owns the work

| Component | Responsibility |
|---|---|
| **Client interface** | App Server turns a request into thread input and can send it to a turn already in progress. [Turn submission](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/app-server/src/request_processors/turn_processor.rs#L722-L763) |
| **Turn loop** | Takes a history snapshot for the next model request and tracks whether the response or queued input requires follow-up. [Turn loop](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/turn.rs#L657-L745) |
| **Model interface** | Represents model-visible input as a prompt with conversation items, tools, and instructions. The client formats those inputs into a provider request. [Prompt type](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/client_common.rs#L21-L47) · [Request builder](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/client.rs#L1240-L1307) |
| **Tool runtime** | Converts a returned function call into a tool invocation, preserving its arguments and call ID. The execution layer applies the applicable approval and sandbox rules. [Tool router](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/tools/router.rs#L278-L309) · [Tool orchestrator](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/tools/orchestrator.rs#L126-L175) |
| **History** | Records tool results for subsequent model calls. The runtime also has a path for reconstructing history from stored rollout items when a thread resumes. [Record results](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/turn.rs#L2975-L2996) · [History reconstruction](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/rollout_reconstruction.rs#L191-L225) |

## Choose an observation point

| When you need to know… | Look at… |
|---|---|
| Which context and tools reached the model | The provider request’s ordered `input` and, where present, its `tools` field. [Prompt Construction](../book/prompt-construction-and-tool-declarations/) |
| Which text and item updates core made available to a client | The emitted item lifecycle and delta events. To verify what a particular UI displayed, inspect that client as well. [Model Requests and Streaming](../book/model-requests-and-streaming/) |
| What command result the model could use | The tool-result item in the next provider request. Compare its `call_id` with the original call. [Tool-call assertion](../book/one-turn-one-tool-call/#what-the-test-checks) |
| Whether an active turn received a new user message | Match the steering reply’s turn ID, the notification’s client message ID, and the user item in a later provider request. [Steering an Active Turn](../book/steering-an-active-turn/) |
| Which context survived reopening the thread | Reconstructed model-visible input in the first request after resume. [Compaction and Resume](../book/context-compaction-and-resume/#what-the-fixture-checks) |

For the CSV exercise, the displayed score report is one observation point. The command exit status and the provider’s copy of its output are separate evidence. Start with the point that can answer your question.

## Work a diagnosis from the outside in

Suppose a score report says `0.40` instead of `0.60`. Start with the smallest observation that would change the diagnosis. The following are fictional cases using the [CSV exercise](../start/first-session/).

- The command reads `score.csv` and returns an error. Check the working directory and path before inspecting the model’s math.
- The command reads `scores.csv` successfully, but request two has no matching result. Investigate routing and history recording. Check the [call ID](../trace-lab/).
- The provider receives all three rows and the correct rule. The report divides by three. Test the calculation or revise the task. A capture can establish which information was supplied, even when it cannot explain how the model used it.

These cases require different evidence. A command event can expose the first problem. The second requires a provider-side view. The third needs an independent answer key.

Start with [One Turn, One Tool Call](../book/one-turn-one-tool-call/) to see what the mock provider receives. Use the [source map](../source-map/) to look up a specific component.
