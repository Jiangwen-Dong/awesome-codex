---
title: Research Lab
description: Turn a Codex implementation claim into a checkable trace and a controlled research pilot.
---

Each chapter links a mechanism to an observable result. Use the checks here to verify a claim, identify what remains open, and choose one variable to test.

## Choose a check

- [Answer a chapter checkpoint](../book/) to practice reading code and test assertions. A browser and the linked source are enough.
- [Run the offline tool-result exercise](#practice-on-a-tool-result) to check a successful match and then change one field to make it fail. You need Python 3 and the three exercise files.
- [Run a CLI probe against a scripted provider](#run-the-pinned-cli-against-a-scripted-provider) to check successful output, a validation error, or seeded memory in a provider request. You need Python 3, the pinned native CLI, and local loopback networking.
- [Run a pinned upstream fixture](../source-map/#run-the-upstream-fixtures) to check the harness against a scripted provider. You need the pinned Codex checkout, its Rust toolchain, and local loopback networking.

## Practice on a tool result

In the upstream fixture, the model requests `exec_command`. Codex runs the command and sends the result to the model with the original `call_id`. This lab checks two reduced teaching examples based on that fixture. The request omits unrelated fields and uses an illustrative wall time. [Scripted call and assertion](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/tool_harness.rs#L78-L133)

1. Save the [provider event](/awesome-codex/labs/tool-call/01-provider-event.json), [next model request](/awesome-codex/labs/tool-call/02-next-model-request.json), and [checker](/awesome-codex/labs/tool-call/check.py) in the same directory.
2. With Python 3 installed, run this from that directory. The checker should print `PASS: exec-command-tool-call matched exit code 0 and output 'tool harness'` and exit with status `0`.

```sh
python3 check.py 01-provider-event.json 02-next-model-request.json
```

3. Copy the next request to `wrong-call.json`. In that copy, change only the `call_id` of the `function_call_output` item to `other-call`. The checker should print that it found zero matching results and exit with a nonzero status.

```sh
python3 check.py 01-provider-event.json wrong-call.json
```

This check runs offline and isolates call-to-result matching. To verify the runtime itself, use the [upstream fixture command and pass criteria](../source-map/#run-the-upstream-fixtures). That test executes the command through Codex and captures the actual second provider request.

## Run the pinned CLI against a scripted provider

Download the native [Codex CLI 0.172.0 release](https://github.com/openai/codex/releases/tag/rust-v0.172.0) for your system. Save the [runner](/awesome-codex/labs/tool-call/run-with-codex.py) beside the [provider event](/awesome-codex/labs/tool-call/01-provider-event.json) and [checker](/awesome-codex/labs/tool-call/check.py). Run the checks with Python 3 and pass the path to the extracted executable.

```sh
python3 run-with-codex.py tool-call /path/to/codex
python3 run-with-codex.py plan-error /path/to/codex
python3 run-with-codex.py memory /path/to/codex
```

The runner starts a temporary provider on loopback and gives Codex a fresh home and a read-only shell sandbox. The tool probe scripts a fixed `echo tool harness` and checks one completed CLI turn, two HTTP requests, and a matching result in the second request. The plan-error probe enables the checklist tool, supplies JSON missing its required `plan` field, and looks up the parse error by call ID in request two. The memory probe runs two fresh sessions with the same seeded summary and prompt. It changes only `memories.use_memories` and checks for the marker in the developer input. The scripted provider needs no account or credentials.

All three probes passed with the native 0.172.0 release on arm64 macOS. The memory result was `marker present` with reads enabled and `marker absent` with reads disabled. The tool probe needs a host that allows Codex to start its read-only sandbox. In a nested runner that rejected the sandbox, Codex returned the sandbox error under the original call ID.

## Turn a chapter question into a pilot

1. **State the claim.** Name the observed behavior and its boundary. For example, “at least one provider request in the parent’s follow-up turn includes the child’s completion notification.”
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
