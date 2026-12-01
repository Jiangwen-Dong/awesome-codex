---
title: Resources
description: A short annotated list of official Codex references, upstream tests, and research papers.
---

## Official Codex references

| Resource | What to look for |
|---|---|
| [Public Codex CLI source](https://github.com/openai/codex) | The Rust runtime and its tests. Use a commit link when citing behavior. |
| [Codex CLI guide](https://learn.chatgpt.com/docs/codex/cli) | Install and use the command-line client, then return to the handbook to trace a request. |
| [App Server protocol](https://learn.chatgpt.com/docs/app-server) | Learn the shape of thread, turn, and tool events that a client receives. |
| [MCP specification for tools](https://modelcontextprotocol.io/specification/2025-11-25/server/tools) | Compare tool discovery, arguments, and result types with the local exercise. |
| [OpenAI skills catalog](https://github.com/openai/skills) | Read concrete examples of skill instructions and supporting files. |

## Choose a resource by question

| Question | Primary reference |
|---|---|
| How does a project setting override my defaults? | [Codex configuration precedence](https://learn.chatgpt.com/docs/config-file/config-basic#configuration-precedence) for the layer order and trust scope. |
| Which protocol should I inspect? | [App Server](https://learn.chatgpt.com/docs/app-server) for client events, and the [streaming chapter](../book/model-requests-and-streaming/) for provider events and conversation items. |
| How do I author a portable skill? | [Agent Skills specification](https://agentskills.io/specification) for the file format and [Codex skill discovery](https://learn.chatgpt.com/docs/build-skills) for loading and invocation. |

## Upstream tests

The [fixture index](../source-map/#run-the-upstream-fixtures) links all six walkthroughs and gives a command for reproducing their source tests. Start with these two tests from the handbook’s source snapshot.

- [Tool harness](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/tool_harness.rs#L64-L136). Observe how the next model request carries the result of a tool call.
- [Compaction and resume](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/compact_resume_fork.rs). See how the tests inspect history after compaction, resumption, and forking.

## Research reading

Read ReAct alongside the tool loop, and CoALA alongside the context and delegation chapters. Use the papers for terminology and experimental questions. Use the Rust fixtures to establish claims about this implementation.

- [ReAct, Yao et al., v3](https://arxiv.org/html/2210.03629v3#S2). Use `2 for vocabulary about reasoning, environment actions, and observations.
- [CoALA, Sumers et al., v3](https://arxiv.org/html/2309.02427v3#S4). Use `4 for a framework for comparing memory, action spaces, and decision procedures.
