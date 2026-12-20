---
title: Glossary
description: Distinguish a thread from a turn, a call ID from an item ID, and a rollout from a memory summary.
---

Start with the question you are trying to answer. The same action can appear as a tool call, a process result, a client event and a recorded history item. Each describes a different part of the work.

## People and software

| Term | Meaning in this handbook |
|---|---|
| **Agent** | The system working toward a user’s goal over one or more steps. For a file inspection, the system can choose a tool, read its output and revise the answer. [Start Here](../start/#meet-the-agent-loop) |
| **Model** | The part that generates output from the current request. It can propose an action by emitting a tool call. |
| **Harness** | The runtime around the model. It prepares input, routes requests to tools, applies policy and records results. [Architecture](../architecture/) |
| **Provider** | The service that receives model requests and returns responses. A scripted provider can supply a fixed reply for a test without running a language model. [Research Lab](../research/) |
| **Client** | A program through which the user controls Codex, such as a terminal UI. **App Server** exposes requests and notifications for clients. [Client protocol](https://learn.chatgpt.com/docs/app-server) |
| **Subagent** | A worker with its own thread. A child ID tells the parent which worker was started. A completion event and the result itself can take separate paths. [Subagent Handoffs](../book/subagent-handoffs/) |

## Units of work

**Thread → turn → model request → response item** is a useful way to count work. One user task can yield one turn, two requests, a proposed command and an assistant message. See [the two-request example](../book/one-turn-one-tool-call/#one-turn-contains-two-model-requests).

| Identifier | Match these records |
|---|---|
| Thread ID | A continuing conversation and its later turns. A fork starts a distinct branch. |
| Turn ID | Input and events belonging to one unit of work. Steering can add input to the same turn. [Turn precondition](../book/steering-an-active-turn/) |
| Response ID | One provider response. A turn can include more than one, even with no retry. |
| Item ID | Start, update and completion events for one item in the relevant interface. Use the thread and turn as additional context where provided. |
| `call_id` | A particular model tool request and its corresponding tool output. [Try a mismatch](../trace-lab/) |
| RPC request ID | One protocol request and its reply, such as the client’s request to steer a turn. It does not identify the entire turn. [MCP example](../guides/mcp-integration/#where-this-fits-in-a-model-turn) |

Two IDs may happen to contain the same characters. Join records using the relationship defined by the interface. The `id` on a CLI JSONL item alone cannot establish the contents of a provider request.

## Data on the wire

- A **tool declaration** describes a capability and its accepted arguments. A **tool call** is a request to use it with particular arguments. A **tool output** records an observation, which may be an error. [Prompt Construction](../book/prompt-construction-and-tool-declarations/)
- A **delta** is an incremental update to a still-active item. **SSE** stands for server-sent events, one way the provider streams updates. [Model Requests and Streaming](../book/model-requests-and-streaming/)
- **JSONL** means one JSON value per line. The CLI’s `--json` flag exposes an event stream. A **JSON Schema** describes the structure of a JSON value, such as the final answer requested by `--output-schema`. [Structured Output](../guides/structured-output/)
- **MCP** stands for Model Context Protocol. A client discovers a server’s tools and can request a call. **stdio** means exchanging messages through the local process’s standard input and output. [MCP Integration](../guides/mcp-integration/)

## State across turns

| Term | Concrete example |
|---|---|
| **Context** | The information available for a model request, including current instructions and relevant conversation items. |
| **Rollout** | The stored record of a thread’s history. A later request may use only part of it. |
| **Compaction** | Replacing a longer context with selected items and a shorter representation. A **checkpoint** can record that replacement for subsequent reconstruction. [Compaction and Resume](../book/context-compaction-and-resume/) |
| **Resume** | Reopen an existing thread. **Fork** creates a separate continuation from a chosen point. Neither operation rolls back the working directory. Check the files separately. |
| **Memory** | Here, an optional local mechanism that can contribute information from earlier sessions to a new thread. A saved thread and a reusable memory have different read paths. [Session History and Memory](../book/session-history-and-memory/) |

## Guidance and permissions

**Project instructions** describe conventions. A **skill** packages a procedure that a task can invoke. **Configuration** sets client defaults. A **sandbox** limits what a command can do, and the **approval policy** governs when a review can be requested. **Trust** influences which project-supplied configuration is loaded. Keep these decisions separate when diagnosing a missing tool or an unexpected write. [Project Instructions](../guides/project-instructions/) · [Configuration and Skills](../guides/configuration-and-skills/) · [Tools and Approvals](../guides/tools-and-approvals/)

## Evidence terms

A **fixture** sets up controlled inputs and conditions. An **assertion** is the specific condition a test checks. A **probe** is a small program that observes a real executable at a chosen point. A **negative control** deliberately changes a condition so the check should fail or the measured effect should disappear. Without one, a test that always reports success can look convincing. [Experiment design](../research/#turn-a-chapter-question-into-a-pilot)
