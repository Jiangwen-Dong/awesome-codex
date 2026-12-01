---
title: Roadmap
description: What Codex Internals learned from DeepSeek Harness and what the handbook will cover next.
---

## What we learned from DeepSeek Harness

The DeepSeek site brings quickstart, usage, and a concepts course together. Its GitHub README leads with an install command and a categorized index. Its ecosystem page makes sense for readers seeking a specific plugin. These are useful documentation patterns for different reader goals. [DeepSeek learning path](https://deepseekdocs.com/en/docs/getting-started/learning-path) · [DeepSeek README](https://github.com/0xsline/awesome-deepseek-harness) · [DeepSeek ecosystem](https://deepseekdocs.com/en/ecosystem)

| What works in the reference | What we changed in Codex Internals |
|---|---|
| Quickstart and a deeper course have clear entry points. | The homepage and README now route readers to the first exercise, the source course, or the Research Lab. [Homepage](../) |
| The course breaks the harness into mechanisms and gives readers a next step. | The sidebar groups chapters by turn internals and by saved state and delegation. The course gives a sequence and every chapter links forward. [Concepts Course](../book/) |
| The ecosystem and README organize resources by what readers need. | The Resources page maps a question to an official reference, upstream test, or paper. The Source Map starts from a behavior and links to the function and its evidence. [Resources](../resources/) · [Source Map](../source-map/) |

The handbook’s emphasis is traceability. Follow a running example, locate a versioned implementation path, and read the assertion that supports it. Then use the Research Lab to decide what a controlled experiment could establish. [Research Lab](../research/)

## Next pages

| Order | Page | Evidence to collect |
|---|---|---|
| 1 | **Session history and longer-term memory** | Follow one stored record back into model input. Document its storage, retrieval, and lifetime for each path covered. |
| 2 | **Subagent messaging and coordination** | Trace a v2 handoff and compare its message routing and scheduling with the existing v1 completion fixture. |
| 3 | **Hooks and workflow control** | Follow one documented lifecycle hook from invocation to observable effect under the pinned runtime. Pair it with a small reproducible guide. |

## Prepare each page

1. Pick one reader question and name what the reader should be able to check by the end.
2. For guides, verify commands, prerequisites, and expected outcomes. For source walkthroughs, pin a commit and trace the claim to one relevant assertion.
3. Distinguish source inspection, executed probes, and illustrative exercises. Link the exact evidence near the claim.
4. Update the course, adjacent chapter links, and source map. Build the site and check its published links and reading path.

Start with an issue or a focused change described in the [contribution guide](https://github.com/Jiangwen-Dong/awesome-codex/blob/main/CONTRIBUTING.md). Use the [fixture index](../source-map/#run-the-upstream-fixtures) to reproduce a source check.
