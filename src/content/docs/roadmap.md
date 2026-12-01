---
title: Roadmap
description: Planned chapters, evidence standards, and maintenance work for Codex Internals.
---

The book follows a request through the Codex harness, then studies what happens across a context boundary and a worker boundary. The initial series uses the same pinned revision so readers can follow the call paths and fixtures together.

## Available now

- [One Turn, One Tool Call](../book/one-turn-one-tool-call/) traces tool dispatch and matching output to the original call ID.
- [Context Compaction and Resume](../book/context-compaction-and-resume/) examines the replacement history and the input prefix presented after reopening.

## Next chapters

| Priority | Chapter | Evidence to collect |
|---|---|---|
| 1 | **Subagent handoffs.** Follow one child from creation to the delivery of its completion message. | Trace child input and the parent’s next request. Start with the upstream test for [notification without an explicit wait](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/subagent_notifications.rs#L981). |
| 2 | **Prompt construction and tool declarations.** Show what enters a request when available tools change. | Trace how the runtime updates the model-visible tool catalog. Start with the [incremental tool catalog test](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/scenarios_incremental_tools.rs#L168). |
| 3 | **Tool failures and continuation.** Follow a rejected or failed tool call and where its result appears. | Identify the error and cancellation paths. Pick one fixture that asserts what reaches model input or where the turn stops. |

## Verification and maintenance

- **Publish each chapter with one checked trace.** Include the surface and commit, the relevant structs or functions, an upstream assertion, and one research question. Update the reading order and source map when the chapter lands.
- **Reproduce the strongest examples.** Run the tool-call and compaction fixtures in a checkout with the pinned Rust toolchain. Record the commands, environment, and observed assertions so readers can distinguish source inspection from an executed test.
- **Review releases deliberately.** Compare the cited functions and tests when selecting a new Codex baseline. Keep existing commit links valid and record behavior changes when a chapter is updated to the new baseline.
- **Curate by teaching value.** Add resources that teach a mechanism or make a walkthrough reproducible. Give each entry a purpose and enough version information to check it again.

The [contribution guide](https://github.com/Jiangwen-Dong/awesome-codex/blob/main/CONTRIBUTING.md) describes how to submit a chapter, correction, or resource.
