---
title: Codex Internals
description: Follow the public Codex agent harness through real code paths and upstream tests.
template: splash
hero:
  tagline: Run your first Codex task, then follow the agent through the Rust source.
  actions:
    - text: Get started
      link: /awesome-codex/start/
    - text: Read the course
      link: /awesome-codex/book/
      variant: minimal
---

## Follow one action through the runtime

```text
User request
  → first model request
  ← tool call
  → Codex executes the tool and records its result
  → next model request carries the result
  ← assistant response
```

The first chapter follows this loop through an upstream test that matches a shell result to the model’s original call ID. The handbook uses **Codex CLI 0.172.0** as its first source snapshot. Each walkthrough links to the exact revision and states how its claims were checked.

| Where to start | What you will find |
|---|---|
| [Your First Session](./start/first-session/) | Run a small CLI task and check its result. |
| [Project Instructions](./guides/project-instructions/) and [Tools and Approvals](./guides/tools-and-approvals/) | Reuse repo guidance and understand tool permissions. See also [Configuration and Skills](./guides/configuration-and-skills/) and [MCP Integration](./guides/mcp-integration/). |
| [Concepts Course](./book/) | Learn how prompts, tool results, context compaction, and subagent handoffs shape model input. |
| [Source Map](./source-map/) | Find the files and tests behind a specific mechanism. |

Codex Internals is an independent community handbook about the public Codex implementation.
