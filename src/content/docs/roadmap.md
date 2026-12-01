---
title: Roadmap
description: The documentation plan, next pages, and evidence standards for Codex Internals.
---

The [DeepSeek Harness learning path](https://deepseekdocs.com/en/docs/getting-started/learning-path) gives readers a quickstart, a user guide, and a course on runtime mechanisms. Its [ecosystem directory](https://deepseekdocs.com/en/ecosystem) serves readers looking for a specific resource. Codex Internals follows the same progression, grounded in Codex CLI documentation and the public Rust source.

## Documentation plan

| Section | Reader task | Pages |
|---|---|---|
| **Getting Started** | Understand the CLI and complete a small task with a checkable answer. | [Start Here](../start/) and [Your First Session](../start/first-session/). |
| **User Guide** | Give a repo durable guidance and understand what tools can do. | [Project Instructions](../guides/project-instructions/) and [Tools and Approvals](../guides/tools-and-approvals/). |
| **Concepts Course** | Follow a request from the client through the agent harness. | [Architecture](../architecture/) and the [ordered walkthroughs](../book/) on tool calls, compaction, and subagent handoffs. |
| **Reference** | Locate a function, fixture, paper, or official guide. | [Source Map](../source-map/) and [Resources](../resources/). |

## Next pages

| Order | Page | Evidence to collect |
|---|---|---|
| 1 | **Configuration and skills** | Use a small repo to demonstrate one scoped setting and one reusable skill. Cite the configuration and skill-discovery docs for the exact behavior. |
| 2 | **Prompt construction and tool declarations** | Show how changing the available tools changes the model request. Start with the [incremental tool catalog fixture](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/scenarios_incremental_tools.rs#L168). |
| 3 | **Tool failures and continuation** | Follow one failed or cancelled call. Identify which result reaches model input and when the turn ends. |
| 4 | **MCP integration** | Use a small read-only example to show how an external tool is discovered and invoked. Link the official setup guide and place the tool in the existing call trace. |
| 5 | **Model requests and response streaming** | Trace a serialized request and a streamed response through the client. Identify which events become conversation items. |
| 6 | **Session history and longer-term memory** | Follow one stored record back into model input. Document its storage, retrieval, and lifetime with evidence for each path covered. |

## Prepare each page

1. Pick one reader question and identify its prerequisites.
2. For a guide, check the documented CLI surface and verify the example’s commands and expected outcome. For a source walkthrough, pin the commit and trace one mechanism and one relevant assertion.
3. State how the evidence was obtained. An inspected fixture, an executed test, and a live trace support different claims.
4. Link the page into the sidebar and reading order. Build the site, resolve link and anchor checks, and verify the deployed page.

The first concepts series uses **Codex CLI 0.172.0** so readers can follow the same call paths and fixtures across chapters. Running those fixtures in the pinned Rust toolchain and recording the outcomes is the next verification step for the series. Keep older commit links available when a chapter is reviewed against a new release. See the [contribution guide](https://github.com/Jiangwen-Dong/awesome-codex/blob/main/CONTRIBUTING.md).
