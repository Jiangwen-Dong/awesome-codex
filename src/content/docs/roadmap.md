---
title: Roadmap
description: Explore open Codex experiments, the evidence needed to complete them and the process for updating the handbook.
---

This roadmap tracks **questions the handbook can test**. It describes an independent documentation project. For product releases, see the [upstream Codex repository](https://github.com/openai/codex/releases).

## What you can do now

- [Use the CLI](../start/first-session/) to inspect a small dataset. [Repair a bug](../guides/prompt-to-patch/), then [check a structured answer](../guides/structured-output/) against the original data. The example files and checks also work offline.
- [Change a tool result](../trace-lab/) and see how identity, duplicate results and exit status affect the check. Follow the same call through the [Rust implementation](../book/one-turn-one-tool-call/).
- [Review a real code change](../guides/code-review/) in a disposable copy of the tool lab. Compare the proposed refactor with the written contract and the independent Python checker.
- Read [eight source chapters](../book/) and work through the final investigation. Each chapter connects a reader question to an upstream assertion and a limit on the conclusion.
- Run [six scripted CLI probes](../research/#run-the-pinned-cli-against-a-scripted-provider) and a [two-condition steering check](../research/#compare-an-active-turn-with-an-idle-thread). Recent additions include a rejected call followed by a repair, a schema with an incorrect answer, and a [shared timeline of network attempts and CLI notices](../book/model-requests-and-streaming/#measure-one-fallback-locally).

## Next pages

The [evidence review](../source-map/#what-the-evidence-leaves-open) records where the available checks stop. Each proposal below names an observation that would advance the corresponding chapter.

### Does an automatically created memory help a later task?

The [current probe](../book/session-history-and-memory/#design-a-control-for-cross-session-memory) supplies a summary. It checks that a setting changes the next request. To investigate automatic creation, give an eligible disposable thread a unique synthetic fact. Record whether a memory artifact was generated, whether the fact reached a fresh thread, and whether the answer used it.

A useful result reports all three stages separately. Include a control with no prior fact, a fixed waiting period and the count of runs where generation never completed. Avoid using facts that can be guessed from the prompt.

### Can a peer task be traced back to a single request?

The [peer follow-up fixture](../book/subagent-handoffs/#route-a-v2-peer-follow-up) checks a worker request, a completion event and delivery to the root. Extend the inspection to require one message containing the task, sender and recipient together. Compare the parent turn ID directly with the requesting sibling’s turn ID.

The result should include a negative case in which those strings occur in **different** items. Report the worker’s state and the exact case selected. A search over the entire request body can miss this distinction.

### What did the user see during recovery?

The [transport probe](../book/model-requests-and-streaming/#measure-one-fallback-locally) timestamps complete lines on stdout. A rendering client may delay or group those lines. Capture the first paint of a retry notice and the final message on the same clock, then compare the displayed sequence with the received events. Include an interrupted run that never receives a completed item.

A useful report lists the client and build, observation points and timing uncertainty. Preserve the difference between receiving a complete line and displaying a message.

## Updating the source snapshot

Keep the old and proposed revisions side by side. Choose one tool outcome, one state transition and one delegation case. For each, locate the new implementation and assertion before updating any links.

| What changed? | What to publish |
|---|---|
| Only the file moved | Record both revisions and the new line range. Check that setup, platform gates and assertions still match. |
| An assertion changed | Show one input that distinguishes the old behavior from the new one. Update the lesson and negative case. |
| A test disappeared or skipped | Mark the gap. Keep the earlier claim scoped to its old revision until a replacement check exists. |
| A CLI probe disagrees | Preserve the command, version, fixture and observed difference. Investigate before changing the expected value. |

Run the [source checker](../source-map/#check-the-source-revision) and the site tests after revising the references. The [guide comparison](../research/#verify-the-cli-guides) covers two releases for a few specific tasks. It cannot establish release-wide compatibility.

## What we learned from DeepSeek Harness

The community [DeepSeek Harness learning path](https://deepseekdocs.com/en/docs/getting-started/learning-path), [repository index](https://github.com/0xsline/awesome-deepseek-harness) and [ecosystem directory](https://deepseekdocs.com/en/ecosystem) inspired the separate routes for a first task, a longer course and a reference lookup. Here the same three-row dataset connects the practical guides, and the [Source Map](../source-map/) connects an implementation question to a versioned test. Codex-specific claims rely on the corresponding Codex sources.

## Prepare each page

1. Start with a reader question and a way to recognize a correct answer.
2. Supply the smallest example that can expose the relevant mistake. Include a failing case and explain why it fails.
3. Distinguish a reading of source code, an executed check and an illustrative exercise. State what the observation leaves open.
4. Update the relevant learning path, source links and tests. Check the rendered page, navigation and examples on a narrow screen.

Use the [contribution guide](https://github.com/Jiangwen-Dong/awesome-codex/blob/main/CONTRIBUTING.md) to propose a result, including a careful negative result or a correction.
