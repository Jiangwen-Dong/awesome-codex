---
title: Start Here
description: Learn what Codex CLI does and choose a path through the handbook.
---

Codex CLI is a coding agent you run from a terminal. You give it a task in a working directory. The runtime can give the model access to tools for reading files, running commands, and editing code, subject to the permissions in effect. [Official Codex CLI guide](https://learn.chatgpt.com/docs/codex/cli) · [Agent approvals and security](https://learn.chatgpt.com/docs/agent-approvals-security)

This handbook follows the public CLI harness from a user request to a model call, a tool action, and the next decision. The **User Guide** explains what you can do with the CLI. The **Concepts Course** uses pinned code and tests to explain how those actions work. [Public Codex source](https://github.com/openai/codex)

## Choose a reading path

| I want to… | Start with | Then read |
|---|---|---|
| Run the CLI on a small task | [Your First Session](./first-session/) | [Project Instructions](../guides/project-instructions/), then [Configuration and Skills](../guides/configuration-and-skills/) |
| Understand the implementation | [Architecture](../architecture/) | [The Concepts Course](../book/) |
| Check a claim or plan an experiment | [Research Lab](../research/#choose-a-check) | [Source Map](../source-map/#run-the-upstream-fixtures) |
| Find a file, fixture, or paper | [Source Map](../source-map/) | [Resources](../resources/) |

## Use the same exercise throughout

Create the scratch repository once. First check the CSV answer by hand, then see how adding a project instruction or skill changes the way you ask for it. The MCP guide returns the same validation rule as a tool result, so you can test that connection separately.

For an offline route, start with the [architecture](../architecture/), read the tool fixture in [One Turn, One Tool Call](../book/one-turn-one-tool-call/), and run the [Research Lab exercise](../research/#practice-on-a-tool-result) with Python 3. The source walkthroughs are pinned to a release. The CLI guides say which commands were executed and which outcomes are expected.
