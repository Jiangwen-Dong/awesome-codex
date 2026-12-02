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

The course now covers [approval decisions and hooks](../book/tool-failures-and-continuation/#trace-an-approval-decision), [interruption during approval](../book/steering-an-active-turn/#interrupt-a-turn-with-a-pending-approval), and [transport recovery](../book/model-requests-and-streaming/#count-transport-attempts-during-recovery). The next experiments would extend the evidence in three places.

1. **Record per-attempt recovery timing.** Capture connection attempts with timestamps and turn IDs, then reconcile the server record with the reconnect events a client receives. The existing test asserts totals across two turns.
2. **Measure recall after automatic memory creation.** Start with a known fact in an eligible thread, record which artifacts the background pipeline produces, and score recall on a fresh task. The current CLI probe seeds the summary directly.
3. **Follow a peer task in the live worker request.** Assert that one message item carries the sender, recipient, and task payload together. Compare the worker request’s parent turn ID with the initiating sibling’s turn ID. [Open checks](../source-map/#what-the-evidence-leaves-open)

For the next version update, audit at least one fixture each for tool outcomes, state, and delegation. Record the old and new commits and flag changed assertions.

## Prepare each page

1. Pick one reader question and name what the reader should be able to check by the end.
2. For guides, verify commands, prerequisites, and expected outcomes. For source walkthroughs, pin a commit and trace the claim to one relevant assertion.
3. Distinguish source inspection, executed probes, and illustrative exercises. Link the exact evidence near the claim.
4. Update the course, adjacent chapter links, and source map. Build the site and check its published links and reading path.

Start with an issue or a focused change described in the [contribution guide](https://github.com/Jiangwen-Dong/awesome-codex/blob/main/CONTRIBUTING.md). Use the [fixture index](../source-map/#run-the-upstream-fixtures) to reproduce a source check.
