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

## Upstream tests

The [fixture index](../source-map/#run-the-upstream-fixtures) links all five walkthroughs and gives a command for reproducing their source tests. Start with these two tests from the handbook’s source snapshot.

- [Tool harness](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/tool_harness.rs#L64-L136). Observe how the next model request carries the result of a tool call.
- [Compaction and resume](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/compact_resume_fork.rs). See how the tests inspect history after compaction, resumption, and forking.

## Research reading

- [ReAct, Yao et al., v3](https://arxiv.org/html/2210.03629v3#S2). Use §2 for vocabulary about reasoning, environment actions, and observations.
- [CoALA, Sumers et al., v3](https://arxiv.org/html/2309.02427v3#S4). Use §4 for a framework for comparing memory, action spaces, and decision procedures.
