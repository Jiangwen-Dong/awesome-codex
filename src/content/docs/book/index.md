---
title: Concepts Course
description: An ordered source walkthrough of the Codex harness.
---

Start with the [architecture overview](../architecture/) if you are new to the harness. The chapters below follow the same public [Codex CLI 0.172.0 snapshot](https://github.com/openai/codex/tree/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs).

1. [One Turn, One Tool Call](./one-turn-one-tool-call/) follows a proposed command to execution and the next model request.
2. [Prompt Construction and Tool Declarations](./prompt-construction-and-tool-declarations/) shows where instructions and tool schemas enter the request and how they change.
3. [Tool Failures and Continuation](./tool-failures-and-continuation/) follows a validation error back to the model within the same turn.
4. [Context Compaction and Resume](./context-compaction-and-resume/) follows a compacted context checkpoint through reopening and compares what the model sees.
5. [Subagent Handoffs](./subagent-handoffs/) follows delegated work into a child thread and its result back into the parent’s next model request.

Use the [source map](../source-map/) to find a function or reproduce a fixture and the [roadmap](../roadmap/) for the next pages.
