---
title: Source Map
description: Find the files and functions behind the Codex harness.
---

Each pointer targets [Codex CLI 0.172.0](https://github.com/openai/codex/tree/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs). Start with a question and read the referenced function, then look at its callers or tests.

| Question | Where to start |
|---|---|
| How does a client start a turn? | App Server assembles a `TurnInputRequest` and calls `start_or_steer_turn`. [Turn processor](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/app-server/src/request_processors/turn_processor.rs#L722-L763) |
| Where does the prompt come from? | `build_prompt` takes history items and populates the model input, with tool declarations and base instructions handled according to the active mode. [Prompt construction](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/turn.rs#L1969-L2005) |
| How do tool declarations change? | The incremental path compares tool definitions with its previous catalog and emits changed declarations. [Catalog diff](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/context/world_state/top_level_tools.rs#L215-L260) · [Prompt walkthrough](../book/prompt-construction-and-tool-declarations/) |
| How does streamed text become a client item? | The core delta emitter attaches thread, turn, and item IDs. The non-tool output handler finalizes and records the completed response item. [Delta emitter](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/turn.rs#L2758-L2768) · [Streaming walkthrough](../book/model-requests-and-streaming/) |
| Where is a model tool call decoded? | `ToolRouter::build_tool_call` turns a model response into the harness’s call representation. [Router](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/tools/router.rs#L278-L309) |
| Where does a tool result enter history? | `drain_in_flight` collects output items and records them in the conversation. [Result recording](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/turn.rs#L2975-L2996) |
| How does a rejected call reach the model? | The direct runtime converts a nonfatal tool error into an output item keyed by the original call ID. [Failure output](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/tools/parallel.rs#L501-L525) · [Failure walkthrough](../book/tool-failures-and-continuation/) |
| Where do compaction and restart fit? | Start with the turn’s pre-sampling compaction check, then read how a context manager replays stored rollout items. [Compaction check](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/turn.rs#L1669-L1712) · [History replay](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/rollout_reconstruction.rs#L191-L225) |
| How does local memory reach a new request? | The extension checks the thread’s memory configuration, reads the selected summary, and contributes developer fragments. [Read path](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/ext/memories/src/extension.rs#L56-L103) · [Session History and Memory](../book/session-history-and-memory/) |
| How does a v1 subagent report completion? | The spawn path registers a status watcher. The watcher uses the child’s terminal status to construct a notification and inject it into the parent thread. [Watcher registration](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/agent/control/spawn.rs#L1033-L1049) · [Parent notification](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/agent/control.rs#L563-L587) |
| Where does a model-driven MCP call go? | The MCP handler binds the call to a server and wraps the result for the runtime. [MCP handler](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/tools/handlers/mcp.rs#L246-L274) · [MCP guide](../guides/mcp-integration/) |
| Where can I see an end-to-end assertion? | The tool harness fixture reads the second model request and looks for a command result under the original call ID. [Tool harness test](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/tool_harness.rs#L64-L136) |

Read [One Turn, One Tool Call](../book/one-turn-one-tool-call/) for the tool path, [Context Compaction and Resume](../book/context-compaction-and-resume/) for checkpoint replay, and [Subagent Handoffs](../book/subagent-handoffs/) for parent–child result delivery.

## Run the upstream fixtures

Check out [the pinned Codex revision](https://github.com/openai/codex/tree/3d86e43b075adeba2193ec5c22ac92f55afd82e6) and use the Rust toolchain specified there. From its `codex-rs` directory, run a test filter from the table. The `--nocapture` flag exposes skip messages. These mock-provider fixtures need local networking. [Pinned toolchain](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/rust-toolchain.toml#L1-L3) · [Integration test target](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/all.rs#L1-L8) · [Network skip guard](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/common/lib.rs#L626-L644)

```sh
cargo test --locked -p codex-core --test all exec_command_tool_executes_command_and_streams_output -- --nocapture
```

A reproduction passes when Cargo selects the intended test, the harness reports it passed, and the output contains no skip message. For the command above, look for the named test and `1 passed`. `0 tests` means the filter matched nothing. The network guard prints a skip message and can return success before executing the assertions. Some filters in the table match multiple parameterized cases. [Skip guard](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/common/lib.rs#L626-L644)

| Chapter | Filter | Observe |
|---|---|---|
| [One Turn, One Tool Call](../book/one-turn-one-tool-call/) | `exec_command_tool_executes_command_and_streams_output` | The original call ID, process exit status, and output in request two. |
| [Prompt Construction and Tool Declarations](../book/prompt-construction-and-tool-declarations/) | `incremental_tools_append_changed_catalog_without_rewriting_history` | Prefix preservation, the changed tool definition, and the renewed instructions after compaction. |
| [Model Requests and Streaming](../book/model-requests-and-streaming/) | `agent_message_content_delta_has_item_metadata` | Thread, turn, and item identity on the text delta, and the same item ID at completion. |
| [Tool Failures and Continuation](../book/tool-failures-and-continuation/) | `update_plan_tool_rejects_malformed_payload` | The parse error in request two and no checklist update event. |
| [Context Compaction and Resume](../book/context-compaction-and-resume/) | `compact_resume_and_fork_preserve_model_history_view` | The normalized input prefix after reopening and forking. |
| [Subagent Handoffs](../book/subagent-handoffs/) | `subagent_notification_is_included_without_wait` | The notification marker in the parent rollout and its content kind in at least one request during the parent’s follow-up turn. |
| [V2 Peer Follow-up](../book/subagent-handoffs/#route-a-v2-peer-follow-up) | `multi_agent_v2_peer_followup_completion_notifies_initiating_turn` | In the `live` case, the worker’s request, the initiating sibling’s completion event, and the result in a later root request. This filter also selects the `reloaded_sleep` case. |

The course’s verification status is **source inspected** for these Rust fixtures. The **CLI checks executed** in the user guides cover [project config and skill discovery](../guides/configuration-and-skills/#package-the-score-report-as-a-skill) and [MCP registration, discovery, and a direct call](../guides/mcp-integration/#register-and-discover-the-tool).

The memory contribution fixture is a unit test in a separate crate. It seeds a v1 summary and checks that the developer-policy fragment contains a known sentence. Use the same pass criteria. [Memory fixture](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/ext/memories/src/tests.rs#L174-L208)

```sh
cargo test --locked -p codex-memories-extension --lib prompt_contribution_uses_memory_summary_when_enabled -- --nocapture
```

## Choose the right evidence

Use a client event to check what the client displays, a captured provider request to check model input, and source inspection to explain the path between them. A scripted fixture can establish a harness contract for its inputs. For a model-behavior claim, define a separate observable outcome and report the model and experiment conditions. [Research Lab](../research/#turn-a-chapter-question-into-a-pilot)
