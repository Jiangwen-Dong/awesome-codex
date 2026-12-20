---
title: Research Lab
description: Run six scripted CLI exercises and an App Server steering experiment, reproduce a source check and design a paired study.
---

Start with the smallest observation that could prove you wrong. To check that a tool output reached the provider, capture the next request. To check that an agent used the right data, trace the file read and verify its answer against the data as well.

## Choose a check

| Check | Requirements | What you can learn |
|---|---|---|
| [Interactive tool result](../trace-lab/) | Browser | Which changes break identity, uniqueness or output checks. |
| [Offline checker](#practice-on-a-tool-result) | Python 3 | Whether two reduced records satisfy a specific contract. |
| [Guide checks](#verify-the-cli-guides) | Python 3, Git, native CLI, handbook checkout | Which instructions, config and skill are found, and whether a local MCP tool responds. |
| [Scripted provider](#run-the-pinned-cli-against-a-scripted-provider) | Python 3, native 0.172.0 CLI, loopback networking | What the real CLI sends and emits for controlled provider responses. |
| [Steering comparison](#compare-an-active-turn-with-an-idle-thread) | Pinned native CLI, Python 3, handbook checkout, loopback | How the same client distinguishes an idle thread, a stale ID and an accepted correction. |
| [Upstream tests](../source-map/#run-the-upstream-fixtures) | Pinned Codex source, Rust toolchain, fixture prerequisites | Whether a specific upstream assertion passes in your environment. |
| [Paired pilot](#turn-a-chapter-question-into-a-pilot) | An explicit task set, model, settings and rubric | How measured behavior differs across two conditions. |

The first five require no signed-in model session. The two projects have different roles. Run the Python examples in **awesome-codex**. Run Cargo commands in the upstream **openai/codex** checkout.

## Practice on a tool result

The [tool harness test](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/tool_harness.rs#L78-L133) scripts an `exec_command` call and checks a provider request. Here we use two reduced teaching records. The request omits unrelated fields and has an illustrative wall time.

Save the [provider event](/awesome-codex/labs/tool-call/01-provider-event.json), [next model request](/awesome-codex/labs/tool-call/02-next-model-request.json) and [checker](/awesome-codex/labs/tool-call/check.py) together, or use `public/labs/tool-call/` in your clone. Read the program before running it.

```sh
python3 check.py 01-provider-event.json 02-next-model-request.json
```

Expect `PASS: exec-command-tool-call matched exit code 0 and output 'tool harness'`. Next, change only the **output** ID in a copy. The code uses exclusive creation so an existing file is preserved.

```sh
python3 - <<'PY'
import json
from pathlib import Path

next_request = json.loads(Path("02-next-model-request.json").read_text())
output, = [item for item in next_request["input"] if item["type"] == "function_call_output"]
output["call_id"] = "other-call"
with open("wrong-call.json", "x", encoding="utf-8") as f:
    json.dump(next_request, f)
PY
python3 check.py 01-provider-event.json wrong-call.json
```

The checker should exit nonzero and report zero matches. If both examples pass, inspect which records the checker searches. Changing both sides to the same new ID would preserve their association. The [browser lab](../trace-lab/) lets you try more changes without editing files.

## Verify the CLI guides

From the handbook root, pass the path to a **native executable**. The probes use a minimal environment. A shell wrapper or npm launcher may require a Node executable outside its `PATH`. You can unpack the [0.172.0 release](https://github.com/openai/codex/releases/tag/rust-v0.172.0) separately without changing your main installation.

```sh
cli=/absolute/path/to/codex
"$cli" --version
python3 scripts/check-guides.py "$cli"
```

The [guide checker](https://github.com/Jiangwen-Dong/awesome-codex/blob/main/scripts/check-guides.py) creates a disposable Git repository and a temporary Codex home. It reads the actual example blocks from the guides. It registers and calls the included [local server](/awesome-codex/labs/mcp/score-rules.py). It never submits a prompt to a model. The explicitly untrusted case can produce a diagnostic about disabled project configuration.

| Observation | Expected result on both tested releases |
|---|---|
| [Prompt discovery](../guides/project-instructions/#inspect-a-nested-instruction) | Root only, root plus nested, root plus same-directory override, then no project markers when explicitly untrusted. |
| [Configuration](../guides/configuration-and-skills/#set-and-inspect-a-project-default) | `low` in the untrusted project, `low` with an explicit override, `medium` in the trusted project without an override. |
| Skill discovery | `skills/list` reports the enabled `score-report` skill at the repository path for both trust settings. |
| [MCP verification](../guides/mcp-integration/#register-and-discover-the-tool) | Registration, discovery of `score_rule`, the expected text from a direct call and removal from the list. |

These checks passed with native CLIs **0.172.0 and 0.179.0** on arm64 macOS using Python 3.9.6. This is a narrow comparison of these guide examples. The Rust course and provider checks remain pinned to 0.172.0.

## Run the pinned CLI against a scripted provider

From the handbook root, keep `cli` set to the native 0.172.0 executable. The [runner](/awesome-codex/labs/tool-call/run-with-codex.py) rejects different versions, binds a server to `127.0.0.1` on a temporary port and gives Codex a fresh home. It selects a read-only shell sandbox and supplies no account credentials. Run a single line after setting the variables to isolate a case.

```sh
cli=/absolute/path/to/codex
runner=public/labs/tool-call/run-with-codex.py
python3 "$runner" tool-call "$cli"
python3 "$runner" plan-error "$cli"
python3 "$runner" plan-repair "$cli"
python3 "$runner" schema "$cli"
python3 "$runner" memory "$cli"
python3 "$runner" fallback "$cli"
```

For a standalone download, put the [event](/awesome-codex/labs/tool-call/01-provider-event.json) and [checker](/awesome-codex/labs/tool-call/check.py) next to the runner. For `schema`, save [report.schema.json](/awesome-codex/labs/scores/report.schema.json) and [wrong-mean.json](/awesome-codex/labs/scores/wrong-mean.json) in a directory and pass its path with `--scores-dir`.

| Case | What was observed with the pinned release |
|---|---|
| [tool-call](../book/one-turn-one-tool-call/#what-the-test-checks) | Two requests and one turn. The first declares `exec_command`. The second carries a matching output, exit 0 and the expected text. |
| [plan-error](../book/tool-failures-and-continuation/#trace-the-rejected-call) | With `update_plan` enabled, a missing `plan` leads to a parse error in request two. No checklist start appears in CLI events. |
| [plan-repair](../book/tool-failures-and-continuation/#follow-a-scripted-repair) | The provider supplies a valid replacement under a new ID. A checklist starts once. Request three carries `Plan updated` for the second call. |
| [schema](../guides/structured-output/#what-the-implementation-checks) | The request’s `text.format` contains the supplied schema and `-o` saves the scripted answer. The independent checker rejects its mean of `0.40`. |
| [memory](../book/session-history-and-memory/#design-a-control-for-cross-session-memory) | Two fresh sessions have the same seeded v1 summary. Its marker appears in developer input only when `use_memories` is true. |
| [fallback](../book/model-requests-and-streaming/#measure-one-fallback-locally) | Four WebSocket upgrade attempts arrive before the successful HTTP POST. A single CLI reconnect notice appeared in each of three release runs. |

**Environment.** These outcomes were observed on arm64 macOS with native Codex CLI 0.172.0 and Python 3.9.6. A host that prevented nested sandbox creation returned a sandbox error under the right call ID in `tool-call`. On a host that allowed the CLI’s read-only sandbox, the fixed command succeeded. Report that distinction if your environment blocks the command.

The scripted provider decides every reply, including the repaired call. The runs check what the harness does with those inputs. They supply no estimate of how often a model would repair a mistake by itself.

## Compare an active turn with an idle thread

The [steering checker](https://github.com/Jiangwen-Dong/awesome-codex/blob/main/scripts/check-steering.py) uses the same pinned executable through App Server. Run it from the handbook root. It reads the published `turn/steer` JSON example, substitutes the current thread and turn IDs, and uses a local provider with fixed text responses. Each condition has its own temporary home.

```sh
python3 -B scripts/check-steering.py "$cli"
```

Look for these **observed** differences. The output shows only the task and correction texts, omitting unrelated request context.

```text
PASS: control, idle and stale rejected, correction events=0, provider requests=1, one completed turn
  Request 1: Use scores-v1.csv for this report.
PASS: with correction, idle and stale rejected, correction events=1, provider requests=2, one completed turn
  Request 1: Use scores-v1.csv for this report.
  Request 2: Use scores-v1.csv for this report. | Use scores-v2.csv for this report.
```

In both conditions, the runtime rejects a message on an idle thread and one with the wrong active turn ID. Only the second condition submits the valid correction. See [the timing and notification checks](../book/steering-an-active-turn/#hold-a-response-open).

## Turn a chapter question into a pilot

**Question.** Does naming the missing field help a model repair a malformed call on the next attempt?

1. **Define the unit.** Each paired task starts with the same invalid call. Give one condition a generic rejection and the other an error naming the missing field. Both receive the same tool definition.
2. **Hold the rest fixed.** Use fresh sessions, the same task, model version, settings, tool catalog and time budget. Counterbalance which condition goes first. Record retries and any excluded runs.
3. **Score before looking at the aggregate.** Count success only when the next action calls the intended tool with valid arguments. A clarification or stop is a separate category and counts as zero for this metric. Record delivery failures separately. A task that genuinely lacks user information may need a different rubric.
4. **State a falsifier.** Equal or lower success in the field-specific condition goes against the predicted direction for this sample. A higher rate alone cannot establish that the difference generalizes.

### Work a paired example

These six pairs are **invented for arithmetic practice**. They are not results from a Codex model.

| Outcome on the same task | Pairs |
|---|---|
| Both attempts succeeded | 2 |
| Only the generic condition succeeded | 1 |
| Only the field-specific condition succeeded | 2 |
| Neither succeeded | 1 |

The generic condition succeeds on `(2 + 1) / 6 = 50%`. The field-specific condition succeeds on `(2 + 2) / 6 ≈ 66.7%`. The paired difference is `(2 − 1) / 6 ≈ 16.7` percentage points. Only three tasks distinguish the conditions. One changed outcome could erase the lead. Keep the per-task results and investigate the reversals before expanding the pilot.

### Adapt the design

| Mechanism | Change one thing | Score separately |
|---|---|---|
| [Compaction](../book/context-compaction-and-resume/#research-question) | Add a structured version field to a fixed summary. | Whether v2 reached input and whether the agent read v2. |
| [Steering](../book/steering-an-active-turn/#research-question) | Deliver a correction before or after the first read begins. | Admission, provider delivery and the next action. |
| [Delegation](../book/subagent-handoffs/#research-question) | Keep the same facts but change prose into a structured handoff. | Whether the parent uses the right version and cites the evidence. |

## Record a run

Use a row for each task and condition. Keep identifiers consistent across paired runs. Record failed checks and skipped runs as explicitly as successes. Share only redacted or synthetic excerpts.

```text
Task ID and condition
Question and falsifying result
Codex release, source commit, model, settings, platform
Command, inputs and baseline
Evidence location and expected observation
Actual observation and deviations
Score, exclusion reason if any, and limits of the conclusion
```

See [Resources](../resources/#research-reading) for research context. The [contribution guide](https://github.com/Jiangwen-Dong/awesome-codex/blob/main/CONTRIBUTING.md) describes what to include with a new result.
