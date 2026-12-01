---
title: Research Lab
description: Turn a Codex implementation claim into a checkable trace and a controlled research pilot.
---

Each chapter links a mechanism to an observable result. Use the workflow here to verify a claim, spot what its evidence leaves unresolved, and choose one variable to test. Start with the [fixture index](../source-map/#run-the-upstream-fixtures) or pick a question from the [Concepts Course](../book/).

## Practice on a tool result

The upstream tool fixture looks for a function result with the original call ID in the second model request. The miniature exercise below isolates that lookup. Its two inputs are hand-written examples. Keep the output text fixed and change only the ID. The first check should pass and the second should miss the expected result. [Upstream assertion](../book/one-turn-one-tool-call/#what-the-test-checks)

```sh
python3 - <<'PY'
expected_id = "exec-command-tool-call"
baseline = {
    "type": "function_call_output",
    "call_id": expected_id,
    "output": "tool harness",
}
changed = {**baseline, "call_id": "other-call"}

for name, item in [("baseline", baseline), ("changed ID", changed)]:
    matched = item["type"] == "function_call_output" and item["call_id"] == expected_id
    print(f"{name}: {matched}")
PY
```

Expected output is `baseline: True` followed by `changed ID: False`. The exercise checks the lookup rule on two examples. The integration fixture adds actual command execution and a captured request. A model-behavior study would also need a real or controlled model decision to evaluate.

## Turn a chapter question into a pilot

1. **State the claim.** Name the observed behavior and its boundary. For example, “the parent’s next provider request includes the child’s completion notification.”
2. **Name the evidence.** Record the CLI version, commit, fixture or command, inputs, and observed result. For source inspection, cite the assertion and state what it measures. For an executed check, record its environment and any skipped cases.
3. **Change one variable.** Keep the baseline, task, and metric fixed. Define what result would count against your hypothesis before collecting runs.
4. **Record the result and its scope.** Log failures and ambiguous cases as well as successes. Use the result to decide whether to revise the hypothesis or expand the evaluation.

| Mechanism | Example comparison | Outcome to record |
|---|---|---|
| [Tool failure](../book/tool-failures-and-continuation/#research-question) | Generic rejection vs. the same rejection naming the missing field | First follow-up call has valid arguments. |
| [Compaction](../book/context-compaction-and-resume/#research-question) | Summary only vs. the same summary plus a structured version field | The next action uses the correct file version. |
| [Subagent handoff](../book/subagent-handoffs/#research-question) | Prose vs. structured handoff carrying the same evidence | Parent cites the evidence and uses the correct version. |

## Record a run

Use this checklist with your own inputs and expected outcome.

```text
Question and falsifying result:
Codex version, commit, model and mode:
Evidence source and command:
Inputs, baseline, and one change:
Expected outcome:
Observed outcome and deviations:
What this run supports:
```

For reproducible harness behavior, start with the fixed provider fixture. To study model behavior, keep the harness and prompts fixed across conditions and record the model, settings, and number of trials.

Continue with [Resources](../resources/#research-reading) for research vocabulary and related work, or [Contributing](https://github.com/Jiangwen-Dong/awesome-codex/blob/main/CONTRIBUTING.md) to submit a source trace or a reproducible result.
