---
title: Session History and Memory
description: Trace current context, saved thread history, and local memory across Codex turns and sessions.
---

A fact can reach Codex because it was in an active conversation, because a saved thread was reopened, or because an enabled local memory contributed a summary. These paths have different inputs and different evidence. This chapter follows the public [Codex CLI 0.172.0 source tree](https://github.com/openai/codex/tree/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs).

## Three places to look

| State | Storage and lifetime | How to observe it |
|---|---|---|
| Active context | The runtime prepares a model request from a thread history snapshot. Normalization depends on the model’s supported input modalities. Compaction can replace the active history. | Inspect the provider request’s ordered `input`. [Request preparation](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/turn.rs#L2066-L2091) · [Context normalization](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/context_manager/history.rs#L762-L793) |
| Saved thread history | A persistent thread records rollout items that can be replayed after the session closes. Replay can use a compaction checkpoint and then apply later records. | Reopen that thread and inspect the next request. [Resume branch](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/mod.rs#L1817-L1831) · [Checkpoint selection](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/rollout_reconstruction.rs#L62-L92) |
| Local memory | An optional background pipeline derives reusable artifacts from eligible prior chats. The selected memory version determines the store under `CODEX_HOME`. | In a later thread, look for a developer fragment derived from the selected store’s `memory_summary.md`. [Store paths](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/protocol/src/memory_version.rs#L15-L23) · [Memory contribution](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/ext/memories/src/extension.rs#L56-L103) |

## Follow one saved thread

1. **Resume the thread.** The resumed-history branch takes the saved rollout items and calls the reconstruction path. Reconstruction restores conversation history and related state such as previous turn settings and the context window. [Resume branch](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/mod.rs#L1817-L1831) · [Reconstruction fields](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/mod.rs#L1987-L2013)
2. **Start the next turn.** The runtime clones current history and normalizes the copy for the model. An unavailable attachment can become a text placeholder. Compare the outgoing request to see which information made it through. [Snapshot](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/turn.rs#L657-L673) · [Prompt normalization](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/context_manager/history.rs#L762-L793)
3. **Check the boundary.** The upstream compaction/reopen fixture compares the normalized prefix in a post-compaction request with that in the first request after resuming. The [previous chapter](../context-compaction-and-resume/) explains its exact comparison. [Prefix assertion](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/compact_resume_fork.rs#L231-L256)

## Follow one local memory summary

When eligible root sessions start, the runtime can run the memory write pipeline in the background. It extracts per-thread summaries from selected rollouts, then consolidates the outputs. Startup and selection depend on factors such as feature configuration, storage availability, and rollout age and idle time. A completed chat alone does not demonstrate that a memory artifact was produced. [Startup conditions and phase order](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/memories/write/src/start.rs#L20-L99) · [Rollout selection](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/memories/write/src/phase1.rs#L118-L145) · [Consolidation design](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/memories/README.md#L79-L107)

For the read path, the extension requires the memories feature and `memories.use_memories`. It reads the selected store’s `memory_summary.md`, trims and bounds the text, and renders developer instructions when there is content. The upstream v1 test seeds a temporary summary file and checks for a developer-policy fragment containing a known sentence. It tests the contribution step. Background generation and model recall are separate outcomes. [Read gate](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/ext/memories/src/extension.rs#L37-L53) · [Summary lookup](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/ext/memories/src/prompts.rs#L31-L63) · [V1 fixture](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/ext/memories/src/tests.rs#L174-L208)

### Select the memory store

A version-selection test starts with a summary only in the v1 store. Asking for v2 yields no instructions. After the test adds a v2 summary, the v2 instructions contain `new pipeline content` and exclude `legacy content`. A v1 read still returns the legacy marker. This checks which file supplies the rendered instructions. The CLI probe below follows the v1 marker one step further, into an actual provider request. [Version-specific directories](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/protocol/src/memory_version.rs#L15-L23) · [Store-selection fixture](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/ext/memories/src/prompts_tests.rs#L37-L66)

## Design a control for cross-session memory

The [memory probe](../../research/#run-the-pinned-cli-against-a-scripted-provider) puts a distinctive sentence into a temporary v1 summary. Both runs use a fresh thread, the same prompt, the same seeded text and disabled memory generation. The test searches **developer input**. Searching the whole request could return a false positive if the user had supplied the same sentence.

| Run | Summary in temporary home | `use_memories` | Observed marker |
|---|---|---|---|
| A | `memories/memory_summary.md` | `true` | Present |
| B | Identical file contents | `false` | Absent |

The marker is `violet canoe 172`. In a study of recall, putting those words in the test question would defeat the purpose. Use an unrelated prompt and a separate answer key. In a study of **generation**, start without a summary, let an eligible thread supply the fact and inspect the newly produced artifacts before running a recall trial.

You can combine two controls to diagnose a missing marker. Keep `use_memories` enabled and check the [selected directory](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/ext/memories/src/prompts_tests.rs#L37-L64). If the reader selects `memories_v2/` while the seed is only in `memories/`, a missing marker is expected. Then restore the matching directory and disable memory use. The marker should disappear for a different reason.

## Choose the right check

- To continue a specific saved conversation, use `codex resume` or App Server’s `thread/resume`. Inspect the reconstructed input when the exact context matters. [CLI resume](https://learn.chatgpt.com/docs/cli/reference#codex-resume) · [App Server threads](https://learn.chatgpt.com/docs/app-server#start-or-resume-a-thread)
- To study reuse across fresh conversations, hold the new prompt fixed and compare memory use enabled and disabled against the same seeded summary. Check for the summary in request input before scoring whether the model used it. [Local memory controls](https://learn.chatgpt.com/docs/customization/memories#control-local-memories-per-chat)
- For a project rule that should apply across work, keep it in versioned project instructions. [Project Instructions](../../guides/project-instructions/)

**Evidence.** The upstream unit test injects an enabled v1 extension config and checks the rendered fragment. A reproducible CLI 0.172.0 probe starts two fresh sessions with identical seeded v1 summaries and prompts. Both enable `features.memories` and disable `memories.generate_memories`. Changing only `memories.use_memories` makes the marker appear or disappear in the serialized developer input. To study recall, score a live model’s answer separately. [Unit test setup](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/ext/memories/src/tests.rs#L174-L208) · [Run the CLI probe](../../research/#run-the-pinned-cli-against-a-scripted-provider)

## Research question

When the same convention is available through several channels, which one actually supplied it? In isolated projects, vary one source at a time. Assign a different harmless marker to the project instructions, saved thread and seeded summary. Record each marker’s role and location in the first model request. A matching final answer cannot attribute the source on its own.

## Check your understanding

A fresh chat knows a team’s rounding rule. A resumed chat knows the file selected yesterday. A memory directory contains a summary. Which of these observations demonstrates **automatic memory generation for yesterday’s task**?

<details>
<summary>Compare your answer</summary>

None of them independently. The rounding rule might be in `AGENTS.md`. Resuming can reconstruct the old choice. A summary might have been seeded or produced earlier. Start with a known empty store, record the source thread and its eligibility, then trace a newly written artifact to that thread. To establish use, check the next request as well.

</details>

Continue with [Subagent Handoffs](../subagent-handoffs/) to see how a different thread can contribute a result during the parent’s follow-up turn.
