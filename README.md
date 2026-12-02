# Awesome Codex

[![Docs build and deploy](https://github.com/Jiangwen-Dong/awesome-codex/actions/workflows/deploy.yml/badge.svg?branch=main)](https://github.com/Jiangwen-Dong/awesome-codex/actions/workflows/deploy.yml)

**Codex Internals** is an independent handbook for learning how the public Codex CLI agent works. Run a task you can check, trace it through the Rust source, then read the upstream assertion that supports the explanation.

[Read the handbook](https://jiangwen-dong.github.io/awesome-codex/) · [Run the first exercise](https://jiangwen-dong.github.io/awesome-codex/start/first-session/) · [Open the Research Lab](https://jiangwen-dong.github.io/awesome-codex/research/)

## Start where you need to

| Goal | Start with |
|---|---|
| Use Codex in a repository | [Getting Started](https://jiangwen-dong.github.io/awesome-codex/start/) for a CSV task, then [Project Instructions](https://jiangwen-dong.github.io/awesome-codex/guides/project-instructions/) and [Tools and Approvals](https://jiangwen-dong.github.io/awesome-codex/guides/tools-and-approvals/). |
| Understand what happens inside a turn | [Architecture](https://jiangwen-dong.github.io/awesome-codex/architecture/) and the [Concepts Course](https://jiangwen-dong.github.io/awesome-codex/book/) for prompts, response streaming, tool outcomes, compaction, memory, and delegation. |
| Verify a claim or test an idea | [Source Map](https://jiangwen-dong.github.io/awesome-codex/source-map/#run-the-upstream-fixtures) for exact test filters and [Research Lab](https://jiangwen-dong.github.io/awesome-codex/research/) for a controlled exercise and pilot checklist. |
| Configure and extend the CLI | [Configuration and Skills](https://jiangwen-dong.github.io/awesome-codex/guides/configuration-and-skills/) and [MCP Integration](https://jiangwen-dong.github.io/awesome-codex/guides/mcp-integration/) for a repo skill and a local tool call. |

## What the evidence shows

The source course follows [Codex CLI 0.172.0](https://github.com/openai/codex/tree/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs). Start with [One Turn, One Tool Call](https://jiangwen-dong.github.io/awesome-codex/book/one-turn-one-tool-call/#what-the-test-checks). Its mock provider checks that a shell result reaches the next request under the original `call_id`. Chapters state whether their evidence comes from source inspection, an executed CLI probe, or a teaching exercise.

Each [course checkpoint](https://jiangwen-dong.github.io/awesome-codex/book/) links to a question you can answer from the evidence. The delegation chapter shows why the requesting sibling sees a completion event while a later model request from the root carries the worker’s result. [V2 peer follow-up](https://jiangwen-dong.github.io/awesome-codex/book/subagent-handoffs/#route-a-v2-peer-follow-up)

The [roadmap](https://jiangwen-dong.github.io/awesome-codex/roadmap/#next-pages) covers the next chapter, the next lab, and how the evidence will be checked when the source version changes. The [resource index](https://jiangwen-dong.github.io/awesome-codex/resources/) links official references and research papers by use case.

The [evidence review](https://jiangwen-dong.github.io/awesome-codex/source-map/#what-the-evidence-leaves-open) records where the current assertions are narrow. The [pinned CLI probes](https://jiangwen-dong.github.io/awesome-codex/research/#run-the-pinned-cli-against-a-scripted-provider) let you reproduce the tool-result and seeded-memory observations locally.

## Build locally

Use Node.js 24 and npm. Append `/awesome-codex/` to the local URL printed by Astro.

```sh
npm ci
npm run dev
```

Build and check the site before submitting changes.

```sh
npm run build
npm run check:site
```

The handbook lives in [`src/content/docs/`](src/content/docs/). See [Contributing](CONTRIBUTING.md) for evidence standards and the workflow for adding a chapter or example.
