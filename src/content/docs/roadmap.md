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

The [evidence review](../source-map/#what-the-evidence-leaves-open) records what the current checks establish. The [steering chapter](../book/steering-an-active-turn/) now covers accepted input during a turn, and the [pinned CLI lab](../research/#run-the-pinned-cli-against-a-scripted-provider) checks tool results and seeded memory. These are the next public-source topics to cover.

1. **Trace approval and interruption.** Compare a client’s explicit decline with a malformed reply to an approval request. Check the final command item, the reason that reaches the provider, and the absence of command output. Then trace what happens to a pending approval when the client interrupts the turn. [Paired approval fixtures](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/app-server/tests/suite/v2/turn_start.rs#L3267-L3287) · [Interrupt fixture](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/app-server/tests/suite/v2/turn_interrupt.rs#L245-L366)
2. **Explain hooks at the tool boundary.** Trace synchronous `PreToolUse` and `PostToolUse` hooks in a disposable directory. The before-execution check passes when the command leaves no marker and the next request carries the denial under the original call ID. The after-execution check records actual stdout and checks the reason that replaces it in the next request. [Hook reference](https://learn.chatgpt.com/docs/hooks) · [Before-execution fixture](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/hooks.rs#L3591-L3660) · [After-execution fixture](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/hooks.rs#L5577-L5631)
3. **Explain provider recovery.** Trace a WebSocket failure through retry and HTTP fallback. Count upgrade attempts and HTTP requests by turn, and identify which outcomes the client can observe. [Fallback fixture](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/websocket_fallback.rs#L254-L298)

For the next version update, audit at least one fixture each for tool outcomes, state, and delegation. Record the old and new commits and flag changed assertions. For a stronger v2 delegation check, inspect the live worker’s exact follow-up item and parent turn ID. [Open v2 check](../source-map/#what-the-evidence-leaves-open)

## Prepare each page

1. Pick one reader question and name what the reader should be able to check by the end.
2. For guides, verify commands, prerequisites, and expected outcomes. For source walkthroughs, pin a commit and trace the claim to one relevant assertion.
3. Distinguish source inspection, executed probes, and illustrative exercises. Link the exact evidence near the claim.
4. Update the course, adjacent chapter links, and source map. Build the site and check its published links and reading path.

Start with an issue or a focused change described in the [contribution guide](https://github.com/Jiangwen-Dong/awesome-codex/blob/main/CONTRIBUTING.md). Use the [fixture index](../source-map/#run-the-upstream-fixtures) to reproduce a source check.
