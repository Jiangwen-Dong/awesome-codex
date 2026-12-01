---
title: Codex Internals
description: Follow the public Codex agent harness through real code paths and upstream tests.
template: splash
hero:
  tagline: Follow a Codex turn through the Rust source and see what the tests verify.
  actions:
    - text: Read the book
      link: /awesome-codex/book/one-turn-one-tool-call/
    - text: Browse resources
      link: /awesome-codex/resources/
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
| [Architecture](./architecture/) | How the client, turn loop, model, tools, and history exchange information. |
| [One Turn, One Tool Call](./book/one-turn-one-tool-call/) | The first walkthrough, from a proposed command to the next model request. |
| [Source Map](./source-map/) | The files and functions that answer common implementation questions. |

Codex Internals is an independent community handbook about the public Codex implementation.
