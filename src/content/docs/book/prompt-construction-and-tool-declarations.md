---
title: Prompt Construction and Tool Declarations
description: Trace where Codex serializes instructions and tool schemas, then inspect what changes after a model switch.
---

The [tool-call chapter](../one-turn-one-tool-call/) starts when a model requests a tool. Here we follow what Codex sends before the model can make that choice. A prompt in the harness includes ordered conversation items, tool specifications, instructions, and response settings. [Prompt fields](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/client_common.rs#L21-L47)

**Evidence.** This chapter compares the Rust implementation, the test assertions and a checked-in request snapshot for [Codex CLI 0.172.0](https://github.com/openai/codex/tree/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs). The fixture varies both the provider configuration and the serialization mode. Its regular OpenAI Responses case disables incremental tools, while regular Responses cases for other providers exercise incremental declarations. Read the parameter values before applying a snapshot to a specific configuration. [Fixture cases](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/scenarios_incremental_tools.rs#L155-L175)

## Separate three questions

Suppose you ask for a score report. `AGENTS.md` may supply the range rule. An MCP server may advertise a `score_rule` tool. The tool might never be called. All three facts are compatible.

- **Instructions** describe how to act. Search the ordered input for a particular rule. [Project instruction probe](../../guides/project-instructions/#inspect-a-nested-instruction)
- **Declarations** describe callable operations. Find the name, description and argument schema for a tool in the applicable catalog.
- **Invocations** record a choice to use a tool. Look for an actual function call and then its output. [Call and observation](../one-turn-one-tool-call/#read-the-two-records-side-by-side)

Finding a name in the user’s message only proves it was mentioned. Inspect the item’s role and type, then the declaration itself.

## Where the declarations go

| Path in the pinned source | What the request carries |
|---|---|
| Regular Responses without incremental tools | `build_prompt` supplies the active tool specs and base instructions. The client serializes the specs into the request’s top-level `tools` field and inserts base instructions at the start of `input` when present. [Prompt builder](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/turn.rs#L1969-L2005) · [Request builder](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/client.rs#L1275-L1302) |
| Regular Responses with incremental tools | The prompt builder keeps hosted web search among the top-level tools when enabled. Other eligible direct declarations enter the model-visible history. The builder leaves its separate base-instructions field empty because the incremental path handles model instructions in history. [Prompt builder](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/turn.rs#L1969-L2005) · [Tool and model state assembly](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/world_state.rs#L204-L224) |
| Responses Lite serialization | The client can serialize tool specs still present on the prompt as a developer-role `additional_tools` input item and leaves the top-level `tools` value unset. This is a serialization choice. Test whether earlier inputs are preserved to establish that an update was incremental. [Request builder](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/client.rs#L1275-L1291) · [Prefix assertion](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/scenarios_incremental_tools.rs#L298-L311) |

## Follow an incremental update

1. **Build the active catalog.** The step’s router supplies the model-visible specs. The incremental path filters out hosted web search before constructing its catalog state. [Catalog construction](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/world_state.rs#L204-L224)
2. **Compare it with the previous catalog.** `TopLevelToolsState` stores hashes and compares each current definition with its previous entry. It collects changed standalone tools and changed members of namespaces. Removal handling runs separately. [Catalog diff](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/context/world_state/top_level_tools.rs#L165-L223) · [Changed definitions](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/context/world_state/top_level_tools.rs#L226-L260)
3. **Inspect the requests.** The fixture switches from its original model entry to one with a new description for `functions.exec` and replacement model instructions. The checked-in Regular Responses snapshot shows the previous input followed by a developer notice, an `additional_tools` item for the changed definition, the replacement instructions, and the current user message. [Model change](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/scenarios_incremental_tools.rs#L238-L288) · [Request snapshot](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/snapshots/all__suite__scenarios__incremental_tools__incremental_tools_regular_responses.snap#L44-L92)

## What the fixture checks

It compares the first four requests pairwise and requires each earlier `input` to be a prefix of the next. It finds the changed `functions.exec` declaration in request three and checks that the metrics register one schema change. After compaction, it checks that the updated model instructions appear and the old instructions are absent. These assertions establish request shape and history behavior for the fixture. Cache reuse and model compliance require separate measurements. [Prefix assertion](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/scenarios_incremental_tools.rs#L298-L311) · [Schema change and instructions assertions](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/scenarios_incremental_tools.rs#L396-L436)

## Compare requests two and three

Read the recorded Regular Responses snapshot side by side with the fixture. Request two adds the user message at index 05. In request three, indices 00–05 are still present. Item 06 announces an update, 07 declares the changed `functions.exec`, 08 carries the replacement instructions, and 09 holds the new user message. To reconstruct the available tools at item 09, apply the new definition to the earlier catalog. Item 07 alone contains only the change. [Snapshot excerpt](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/snapshots/all__suite__scenarios__incremental_tools__incremental_tools_regular_responses.snap#L44-L89)

## Reconstruct the effective catalog

Use a smaller catalog to practice the update rule. The following is a **teaching model** of replacing a named definition. It leaves out namespaces, hosted tools and removals. You can paste it into Python 3.

```python
initial = {"read": "Read a path", "exec": "Run a command"}
change = {"exec": "Review the command before running it"}
current = {**initial, **change}
assert current["read"] == initial["read"]
assert current["exec"] == change["exec"]

old = ["catalog", "instructions", "user A"]
new = old + ["update", "user B"]
assert new[:len(old)] == old
rewritten = ["new catalog", "instructions", "user A", "user B"]
assert rewritten[:len(old)] != old
```

Two requests can offer the same effective tools while having different prefixes. Conversely, a prefix can be preserved while a later item changes the effective definition. A comparison of `input` also says nothing about equality of top-level fields such as `model`.

The upstream case makes a stronger placement check. In the regular incremental branch it requires top-level hosted web search and excludes it from every `additional_tools` item. The test examines the **first four** requests for prefix preservation. It expects six captured requests on the incremental path and four on the other path. These are counts for this particular scripted conversation. [Counts, prefix and placement checks](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/scenarios_incremental_tools.rs#L298-L335)

## Research question

How does the placement of an updated tool schema affect argument validity? Hold tool semantics, user task, and model fixed. Change one required field, then compare requests that replace the full catalog with requests that append the same change. Measure whether the first attempted call uses the updated field and record request size separately.

## Check your understanding

1. Where would you look for the hosted web-search declaration in the Regular Responses incremental case?
2. What observation shows that the runtime appended the tool change without rewriting earlier inputs?
3. A tool is missing from the latest update. Does that show it was removed?

<details>
<summary>Compare your answers</summary>

1. Inspect `tools` for the hosted declaration in that branch. Search the input items separately for direct tool declarations.
2. Compare the complete earlier `input` array to the start of the later array. A shared final message or matching length is insufficient.
3. No. An incremental update can leave an unchanged tool implicit. Reconstruct the prior catalog and apply the update and any removal records.

</details>

Continue with [Model Requests and Streaming](../model-requests-and-streaming/) to follow the request and the response events.
