---
title: Roadmap
description: The documentation plan, next pages, and evidence standards for Codex Internals.
---

The [DeepSeek Harness learning path](https://deepseekdocs.com/en/docs/getting-started/learning-path) gives readers a quickstart, a user guide, and a course on runtime mechanisms. Its [ecosystem directory](https://deepseekdocs.com/en/ecosystem) serves readers looking for a specific resource. Codex Internals follows the same progression, grounded in Codex CLI documentation and the public Rust source.

## Documentation plan

| Section | Reader task | Pages |
|---|---|---|
| **Getting Started** | Understand the CLI and complete a small task with a checkable answer. | [Start Here](../start/) and [Your First Session](../start/first-session/). |
| **User Guide** | Give a repo guidance, configure tools, and verify what the client can do. | [Project Instructions](../guides/project-instructions/), [Tools and Approvals](../guides/tools-and-approvals/), [Configuration and Skills](../guides/configuration-and-skills/), and [MCP Integration](../guides/mcp-integration/). |
| **Concepts Course** | Follow a request from the client through the agent harness. | [Architecture](../architecture/) and the [ordered walkthroughs](../book/) on prompt construction, tool outcomes, compaction, and subagent handoffs. |
| **Reference** | Locate a function, fixture, paper, or official guide. | [Source Map](../source-map/) and [Resources](../resources/). |

## Next pages

| Order | Page | Evidence to collect |
|---|---|---|
| 1 | **Model requests and response streaming** | Trace one serialized request and streamed response through the client. Identify which events become conversation items. |
| 2 | **Session history and longer-term memory** | Follow one stored record back into model input. Document its storage, retrieval, and lifetime, with evidence for each path covered. |
| 3 | **Subagent messaging and coordination** | Trace a v2 handoff and compare its message routing and scheduling with the existing v1 completion fixture. |

## Prepare each page

1. Pick one reader question and identify its prerequisites.
2. For a guide, check the documented CLI surface and verify the example’s commands and expected outcome. For a source walkthrough, pin the commit and trace one mechanism and one relevant assertion.
3. State how the evidence was obtained. An inspected fixture, an executed test, and a live trace support different claims.
4. Link the page into the sidebar and reading order. Build the site, resolve link and anchor checks, and verify the deployed page.

The first concepts series uses **Codex CLI 0.172.0** so readers can follow the same call paths and fixtures across chapters. The [fixture index](../source-map/#run-the-upstream-fixtures) gives the exact test filters and records the current scope of verification. Keep older commit links available when a chapter is reviewed against a new release. See the [contribution guide](https://github.com/Jiangwen-Dong/awesome-codex/blob/main/CONTRIBUTING.md).
