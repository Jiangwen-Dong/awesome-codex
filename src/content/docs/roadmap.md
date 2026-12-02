---
title: Roadmap
description: What Codex Internals learned from DeepSeek Harness and what the handbook will cover next.
---

## What we learned from DeepSeek Harness

The DeepSeek site brings quickstart, usage, and a concepts course together. Its GitHub README leads with an install command and a categorized index. Its ecosystem page makes sense for readers seeking a specific plugin. These are useful documentation patterns for different reader goals. [DeepSeek learning path](https://deepseekdocs.com/en/docs/getting-started/learning-path) · [DeepSeek README](https://github.com/0xsline/awesome-deepseek-harness) · [DeepSeek ecosystem](https://deepseekdocs.com/en/ecosystem)

| What works in the reference | What we changed in Codex Internals |
|---|---|
| Quickstart and a deeper course have clear entry points. | The homepage and README now route readers to the first exercise, the source course, or the Research Lab. [Homepage](../) |
| The course breaks the harness into mechanisms and gives readers a next step. | The sidebar groups chapters by turn internals and by saved state and delegation. The course links directly to every chapter’s checkpoint. [Concepts Course](../book/) |
| The ecosystem and README organize resources by what readers need. | The Resources page maps a question to an official reference, upstream test, or paper. The Source Map starts from a behavior and links to the function and its evidence. [Resources](../resources/) · [Source Map](../source-map/) |

The handbook’s emphasis is traceability. Follow a running example, locate a versioned implementation path, and read the assertion that supports it. Then use the Research Lab to decide what a controlled experiment could establish. [Research Lab](../research/)

## Next pages

Start with one chapter that explains hooks and one exercise that a reader can run. Publish the evidence alongside each step.

1. **Explain hooks at the tool boundary.** Trace synchronous `PreToolUse` and `PostToolUse` hooks using a harmless command and a disposable directory. The before-execution check passes when the command leaves no marker and the next request carries the denial under the original call ID. The after-execution check passes when the hook sees the command’s output and the next request carries the hook reason in its place. [Hook reference](https://learn.chatgpt.com/docs/hooks) · [Before-execution fixture](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/hooks.rs#L3591-L3660) · [After-execution fixture](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/hooks.rs#L5577-L5631)
2. **Add a lab that runs a real harness trace.** Build on the current offline tool-result exercise by running the pinned tool fixture with its local scripted provider. Publish the exact command, toolchain, pass or skip status, and the assertion that links the shell result to its call ID. A reader should be able to reproduce the check with the same pinned revision and no live model credentials. [Offline exercise](../research/#practice-on-a-tool-result) · [Upstream fixture command](../source-map/#run-the-upstream-fixtures)
3. **Track what changes between source snapshots.** For the next version update, audit one fixture each for tools, state, and delegation. Record the old and new commits, which observations still hold, and which citations or conclusions changed. Link this record from the Source Map.

The [v2 peer follow-up walkthrough](../book/subagent-handoffs/#route-a-v2-peer-follow-up) already traces the requesting sibling’s completion event and the result the root can see in a later request.

## Prepare each page

1. Pick one reader question and name what the reader should be able to check by the end.
2. For guides, verify commands, prerequisites, and expected outcomes. For source walkthroughs, pin a commit and trace the claim to one relevant assertion.
3. Distinguish source inspection, executed probes, and illustrative exercises. Link the exact evidence near the claim.
4. Update the course, adjacent chapter links, and source map. Build the site and check its published links and reading path.

Start with an issue or a focused change described in the [contribution guide](https://github.com/Jiangwen-Dong/awesome-codex/blob/main/CONTRIBUTING.md). Use the [fixture index](../source-map/#run-the-upstream-fixtures) to reproduce a source check.
