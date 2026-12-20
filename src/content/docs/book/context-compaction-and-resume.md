---
title: Context Compaction and Resume
description: Follow a Codex thread from a compacted history checkpoint to its next model request after reopening.
---

The preceding chapters follow work within an active turn. This chapter follows the history across a different boundary. Codex compacts the context, then reopens the thread and builds a new model request.

**Evidence.** This chapter follows the implementation and integration tests in [Codex CLI 0.172.0](https://github.com/openai/codex/tree/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs). The fixture supplies the summary, so its assertions can test reconstruction even when the quality of that summary is unknown.

## Start with a missing fact

Imagine the original thread said “Use `scores-v2.csv`, skip `r2`, and leave both versions on disk.” After compaction, the replacement says only “Use the latest scores.” After reopening, the request contains that replacement exactly. Has resume failed?

Two checks give different answers. The saved replacement survived. The instruction to skip `r2` did not survive **in that summary**. Inspect all retained items for the instruction before deciding whether the model lost access to it. This is a fictional example of why a successful replay test cannot score summary quality.

## Three pieces of state

| State | What it holds |
|---|---|
| **Model-visible history** | The ordered input items that feed the next request. The turn loop takes a fresh snapshot before sending one. [Request input](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/turn.rs#L657-L673) |
| **Rollout** | The persisted stream of thread records. The resume path reads these records to reconstruct the thread’s model-visible history. [Reconstruction entry](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/rollout_reconstruction.rs#L191-L225) |
| **Compaction checkpoint** | A rollout record that can contain the replacement history, its context-window number, and resume metadata. [CompactedItem](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/history/src/lib.rs#L549-L568) |

The useful distinction is between **producing the replacement history** and **reconstructing it later**. The main fixture compares request inputs across a legacy resume. A [separate paginated fixture](#check-the-storage-boundary) examines what the thread store loads.

## Follow the implementation

1. **Request compaction.** The fixture submits `Op::Compact` and waits for the compact turn to complete. Its mock provider answers the summary request with a fixed string. The production dispatcher also has provider-backed and token-budget branches. This walkthrough follows the local, model-backed branch used in the fixture. [Test helper](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/compact_resume_fork.rs#L652-L658) · [Scripted summary](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/compact_resume_fork.rs#L535-L546) · [Compaction dispatch](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/tasks/compact.rs#L52-L93)
2. **Build the replacement.** The local compactor snapshots history and adds the summarization request to the input it sends. It selects always-retained items and walks recent user messages from newest to oldest within an approximate token budget. Text-only messages that fit can retain their original content. Other selected messages contribute truncated text. The assembled replacement also includes the summary and refreshed context. [Summarization input](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/compact.rs#L285-L321) · [Retention logic](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/compact.rs#L733-L829) · [Assemble the replacement](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/compact.rs#L393-L470)
3. **Install and record it.** `replace_compacted_history` installs the new item list and captures a copy in the `CompactedItem`. The persistence call writes that checkpoint alongside its world-state and turn-context records. [Install and construct the checkpoint](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/mod.rs#L5076-L5109) · [Persist rollout items](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/mod.rs#L5128-L5142)
4. **Reconstruct on resume.** When the newest checkpoint qualifies as a replay boundary, reconstruction can begin at its replacement history and replay the later records. The boundary check requires a replacement and a window number, plus resume metadata for non-paginated histories. If that shortcut is unavailable, reconstruction considers the full supplied rollout when selecting what to replay. [Boundary selection](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/rollout_reconstruction.rs#L62-L92) · [Replay input selection](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/rollout_reconstruction.rs#L258-L264) · [Restore replacement and replay later records](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/rollout_reconstruction.rs#L525-L577)

## What the fixture checks

The test sends `hello world`, requests compaction, then sends `AFTER_COMPACT`. It shuts down the thread, reopens it from the recorded rollout path, and sends `AFTER_RESUME`. It also forks at the selected user-message boundary and sends `AFTER_FORK` on that branch. [Fixture flow](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/compact_resume_fork.rs#L196-L233) · [Resume helper](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/compact_resume_fork.rs#L661-L689)

```text
Before shutdown  [retained prefix, hello world, summary, AFTER_COMPACT]
After resume     [same input prefix, later items, AFTER_RESUME]
After fork       [same input prefix, branch-specific later items, AFTER_FORK]
```

This is a schematic of the input comparison. The test removes empty user messages and the compaction prompt before comparison, aligns the fork’s thread-scoped first item ID, and checks that the normalized post-compaction input is a prefix of both later requests. It separately checks the observed user-message order and the last message on each path. This is evidence about history reconstruction for the scripted fixture. Summary fidelity remains a separate evaluation question. [Normalization](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/compact_resume_fork.rs#L166-L191) · [Prefix assertions](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/compact_resume_fork.rs#L235-L265) · [Message assertions](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/compact_resume_fork.rs#L267-L328)

## Check the storage boundary

The resume-and-fork fixture opens history from a legacy rollout path. Its prefix assertion measures reconstructed input. The same prefix could come from reading the full rollout or a shorter suffix. [Legacy resume helper](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/compact_resume_fork.rs#L672-L689) · [Legacy history loader](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/thread_manager.rs#L1889-L1905)

The separate `paginated_compaction_cold_resume_from_bounded_suffix` fixture checks the loaded context directly. It expects session metadata followed by a compaction checkpoint with resume metadata, then checks that the first request after cold resume shares the replacement-history prefix of the pre-shutdown request. These two assertions cover the shape of the loaded context and the model input it produces. They leave bytes read, loading latency, and summary fidelity open. [Loaded context assertion](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/compact.rs#L5432-L5453) · [Provider request comparison](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/compact.rs#L5500-L5512)

## Follow a second checkpoint

A second upstream test goes one step further. It injects harness metadata into an existing checkpoint, resumes, forks, compacts again and reopens the fork. The test then checks both sides of a boundary.

| Observation point | Assertion |
|---|---|
| Stored checkpoint | The latest checkpoint still carries the seeded harness metadata for the retained user text. [Seeding and storage check](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/compact_resume_fork.rs#L374-L398) |
| Captured provider inputs | None of the inspected input items exposes either of the tested metadata keys. [Input assertion](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/compact_resume_fork.rs#L400-L415) |
| Last two requests | The post-compaction input is a prefix of the first request after the second resume. [Prefix comparison](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/compact_resume_fork.rs#L416-L433) |

A field can be useful to the harness when reconstructing a conversation without belonging in model input. This test checks those particular item keys. It does not establish a general privacy property for every field in a request.

## Decide what to compare

Start with the request containing `AFTER_COMPACT`. Its input was captured before the provider returned the answer to that prompt. After checking the common normalized prefix, inspect the remaining user text before `AFTER_RESUME` or `AFTER_FORK`. The assertion allows zero or more whole repeats of the seeded user prefix. For example, if the seed were `[A, B]`, a suffix of `[A, B]` would pass this check, while `[A]` would fail. With an empty seed, the suffix must also be empty. The letters are an illustration of the assertion. [Resume comparison](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/compact_resume_fork.rs#L267-L315) · [Fork comparison](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/compact_resume_fork.rs#L317-L345)

## Research question

**Which facts need to survive a context boundary verbatim?** Give an agent a versioned file and a known decision that depends on that version. Compare full-history continuation, summary-only continuation, and a summary with the version retained as a structured field. Measure whether the next action uses the correct version, keeping the model and task fixed.

## Check your understanding

1. Why does the test inspect the request after reopening the thread?
2. Could the prefixes match even if the summary omitted a key fact?
3. Would the same comparison show that the store read fewer bytes?

<details>
<summary>Compare your answers</summary>

1. The request observes the result of reconstruction. Finding a record on disk establishes only that it was saved.
2. Yes. A deliberately incomplete replacement could be replayed perfectly. Check task-critical facts against the original input.
3. No. A full replay and a bounded read can produce identical input. Instrument storage separately to measure bytes or elapsed time.

</details>

Continue with [Session History and Memory](../session-history-and-memory/) to distinguish saved thread history from cross-session reuse.
