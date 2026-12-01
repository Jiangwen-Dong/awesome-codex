---
title: Source Map
description: Find the files and functions behind the Codex harness.
---

Each pointer targets [Codex CLI 0.172.0](https://github.com/openai/codex/tree/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs). Start with a question and read the referenced function, then look at its callers or tests.

| Question | Where to start |
|---|---|
| How does a client start a turn? | App Server assembles a `TurnInputRequest` and calls `start_or_steer_turn`. [Turn processor](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/app-server/src/request_processors/turn_processor.rs#L722-L763) |
| Where does the prompt come from? | `build_prompt` takes history items and populates the model input, with tool declarations and base instructions handled according to the active mode. [Prompt construction](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/turn.rs#L1969-L2005) |
| Where is a model tool call decoded? | `ToolRouter::build_tool_call` turns a model response into the harness’s call representation. [Router](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/tools/router.rs#L278-L309) |
| Where does a tool result enter history? | `drain_in_flight` collects output items and records them in the conversation. [Result recording](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/turn.rs#L2975-L2996) |
| Where do compaction and restart fit? | Start with the turn’s pre-sampling compaction check, then read how a context manager replays stored rollout items. [Compaction check](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/turn.rs#L1669-L1712) · [History replay](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/rollout_reconstruction.rs#L191-L225) |
| How does a v1 subagent report completion? | The spawn path registers a status watcher. The watcher uses the child’s terminal status to construct a notification and inject it into the parent thread. [Watcher registration](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/agent/control/spawn.rs#L1033-L1049) · [Parent notification](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/agent/control.rs#L563-L587) |
| Where can I see an end-to-end assertion? | The tool harness fixture reads the second model request and looks for a command result under the original call ID. [Tool harness test](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/tool_harness.rs#L64-L136) |

Read [One Turn, One Tool Call](../book/one-turn-one-tool-call/) for the tool path, [Context Compaction and Resume](../book/context-compaction-and-resume/) for checkpoint replay, and [Subagent Handoffs](../book/subagent-handoffs/) for parent–child result delivery.
