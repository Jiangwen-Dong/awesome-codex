---
title: Concepts Course
description: Learn eight mechanisms inside the public Codex harness by following requests, reading assertions and testing counterexamples.
prev: false
---

You can finish this course with a browser and the linked source files. Start with [Architecture](../architecture/) for the parts of the system. Then follow one question through each chapter. You do not need to compile Rust or pay for a model call.

## How to read the code

Each chapter uses the same [CLI 0.172.0 revision](https://github.com/openai/codex/tree/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs). If you’re new to Rust, start at the **end of a test**. Read `assert_eq!(actual, expected)` as “these two values must agree”. Work backward to the line that obtains `actual`. That tells you where the observation came from.

| Pattern in a fixture | A useful question |
|---|---|
| `.find(...)` or `.any(...)` | Is one matching item enough? Could there be two? |
| `.starts_with(prefix)` | What later items could be present without breaking the test? |
| `.await` on an event or request | Which observation has to arrive before the test continues? |
| A fixed response in a mock server | Which decision did the test author supply in advance? |

Try this once in the [Tool Call Lab](../trace-lab/). Select two identical outputs. The exercise requires exactly one. The [upstream helper](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/common/responses.rs#L379-L387) uses a first-match search. That single difference changes what a passing test proves.

## Inside a turn

1. **[One Turn, One Tool Call](./one-turn-one-tool-call/)**
   Follow a shell command across two provider requests. [Match the result to its call](./one-turn-one-tool-call/#check-your-understanding).
2. **[Prompt Construction and Tool Declarations](./prompt-construction-and-tool-declarations/)**
   Reconstruct a tool catalog after a model switch. [Test whether the old input survived](./prompt-construction-and-tool-declarations/#check-your-understanding).
3. **[Model Requests and Streaming](./model-requests-and-streaming/)**
   Separate a visible text fragment from a completed item. [Connect a delta to its message](./model-requests-and-streaming/#check-your-understanding).
4. **[Tool Failures and Continuation](./tool-failures-and-continuation/)**
   Follow a rejected checklist update and a scripted repair. [Locate the failed step](./tool-failures-and-continuation/#check-your-understanding).
5. **[Steering an Active Turn](./steering-an-active-turn/)**
   Trace a mid-turn correction and an interrupt. [Identify the turn that accepted the input](./steering-an-active-turn/#check-your-understanding).

## State and delegation

6. **[Context Compaction and Resume](./context-compaction-and-resume/)**
   Compare model inputs before shutdown and after reopening. [Explain why a matching prefix can hide lost information](./context-compaction-and-resume/#check-your-understanding).
7. **[Session History and Memory](./session-history-and-memory/)**
   Distinguish a resumed thread from a new one with a seeded memory. [Choose the right evidence](./session-history-and-memory/#choose-the-right-check).
8. **[Subagent Handoffs](./subagent-handoffs/)**
   Follow a result across three threads. [Identify who sees completion and who receives the answer](./subagent-handoffs/#check-your-understanding).

## Read and verify a chapter

For each chapter, write a short explanation. Name the input, the change in state, the observable result and a claim that remains untested. The [Source Map](../source-map/) gives the corresponding fixture commands. Use the [glossary](../glossary/) to look up protocol terms.

**Example.** A scripted provider asks for `echo tool harness`. Codex records the output. The second request contains the expected words under the original call ID. The test cannot tell us whether an unscripted model would have chosen that command.

## Final exercise

A teammate asked for `scores-v1.csv` and then corrected the filename to `scores-v2.csv` while a command was running. After the thread was reopened, a worker reported a mean of `0.60`. The final answer also says `0.60`. Would you accept the report?

Here are the notes from a **fictional** investigation. The two CSVs and the candidate report are real exercise files. Treat the notes as observations from different points in the system.

| Observation | What you found |
|---|---|
| [Steering](./steering-an-active-turn/#a-correction-in-flight) | The request names `turn-7` and the reply returns `turn-7`. |
| [Resume](./context-compaction-and-resume/) | The first captured input after resume includes “Use scores-v2.csv for this report.” |
| [Worker result](./subagent-handoffs/#write-a-handoff-someone-can-verify) | The worker names v2, excludes `r3` and reports two valid rows. The file-read trace is missing. |
| [Parent answer](./subagent-handoffs/#reconstruct-the-route) | The parent repeats the worker’s mean of `0.60`. |

Download [scores-v1.csv](/awesome-codex/labs/scores/scores-v1.csv), [scores-v2.csv](/awesome-codex/labs/scores/scores-v2.csv), [stale-report.json](/awesome-codex/labs/scores/stale-report.json) and [check_report.py](/awesome-codex/labs/scores/check_report.py) together. In a clone, work in `public/labs/scores/`. Before running the commands, predict whether checking only the mean would catch a stale report.

```sh
python3 check_report.py scores-v1.csv
python3 check_report.py scores-v2.csv
python3 check_report.py scores-v2.csv stale-report.json
```

Which field breaks the tie? Decide what you can conclude about the report, what remains uncertain about the worker’s actions and what you would inspect next.

<details>
<summary>Compare with a worked investigation</summary>

1. **Check the data.** In v1, `0.30 + 0.90` gives a valid sum of `1.20`. In v2, `0.80 + 0.40` gives the same sum. Both have count `2` and mean `0.60`. V1 excludes `r3`. V2 excludes `r2`.
2. **Reject the candidate.** The last command exits nonzero with `FAIL: invalid_ids: expected ['r2'], got ['r3']`. The filename and aggregate values are plausible, but this report is wrong for v2.
3. **Locate the uncertainty.** The reply supports admission of the correction. The later input supports its survival through resume. The worker’s answer is consistent with v1, but a mistaken calculation on v2 could also produce it. Ask for the worker’s actual input, the read path and the returned rows.
4. **Close the loop.** Verify a corrected report against v2. Find the worker’s message in a parent request if you also need evidence of delivery. Agreement between the two final numbers alone cannot establish which evidence the parent used.

</details>

Use the [Research Lab](../research/#turn-a-chapter-question-into-a-pilot) to turn one remaining uncertainty into a controlled comparison.
