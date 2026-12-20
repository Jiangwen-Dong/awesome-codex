---
title: Your First Session
description: Ask Codex CLI to inspect scores.csv, verify the answer by hand, and read one turn of JSONL events.
---

Your goal is a small, checkable report. Find the scores outside a specified range and calculate the mean of the rest. Keep the original data unchanged.

**Without a login**, start with the [CSV](/awesome-codex/labs/scores/scores.csv) and [check the answer](#check-the-answer) by hand. You can inspect [two saved teaching traces](#inspect-the-turn) with Python 3 or change a simulated tool result in the [browser lab](../../trace-lab/).

## Set up a scratch repo

For the live exercise, install Codex CLI and sign in using the [official CLI guide](https://learn.chatgpt.com/docs/codex/cli). Use Bash or Zsh with Git installed. The examples target CLI 0.172.0. Check the commands your own binary exposes.

```sh
codex --version
codex exec --help
git --version
```

Choose a parent directory where you can create a new scratch repo. This block stops if the directory already exists. In that case choose a fresh location before going on. Stay in the same shell for the later steps.

```sh
mkdir codex-first-session &&
cd codex-first-session &&
git init -q &&
cat > scores.csv <<'CSV'
id,score
r1,0.80
r2,1.20
r3,0.40
CSV
```

Run `pwd` and `cat scores.csv`. Check that this is the new repository and the data has exactly three rows after the header. A fresh scratch repo avoids unrelated project instructions and private input files.

## Ask for the result

The task names the input, defines validity, gives a denominator and specifies the side-effect limit. `codex exec` runs non-interactively. `--sandbox read-only` selects a read-only policy for model-generated shell commands. [Non-interactive CLI](https://learn.chatgpt.com/docs/non-interactive-mode) · [Sandbox and approvals](https://learn.chatgpt.com/docs/agent-approvals-security)

```sh
before=$(cksum scores.csv) &&
prompt='Read scores.csv. List IDs outside the inclusive range [0, 1].
List the valid scores and report their mean to two decimal places.
Name the file you inspected and leave all files unchanged.' &&
codex exec --sandbox read-only "$prompt"
```

If you prefer a conversation, start `codex --sandbox read-only` from the same directory and paste the prompt text into the composer. A live run might choose a different command or compute the mean directly after reading. Judge the contents of the answer.

## Check the answer

| Row | Value | Decision |
|---|---|---|
| `r1` | `0.80` | Include it. |
| `r2` | `1.20` | Exclude it because it exceeds 1. |
| `r3` | `0.40` | Include it. |

The answer should name **scores.csv**, flag **r2** and give **0.60**. Add `0.80 + 0.40` and divide by **two**. A result of `0.40` suggests the denominator was three. A result of `0.80` is consistent with averaging all three rows. Several bugs can produce the same number, so check the intermediate values.

```sh
after=$(cksum scores.csv) &&
test "$before" = "$after" && printf 'scores.csv unchanged\n'
git status --short
```

A fresh repository should still show `?? scores.csv`. The file is untracked, so `git diff` alone would miss changes to it. The checksum checks that file’s contents. Status helps you spot unexpected new files. Neither proves the absence of all other side effects.

<details>
<summary>What if all scores are invalid?</summary>

With no valid scores, the count is zero and the mean is undefined. A reported mean of zero would describe a different dataset. The [structured-output exercise](../../guides/structured-output/#test-the-hard-cases) uses `null` for this case and tests both endpoints separately.

</details>

## Inspect the turn

`--json` writes a sequence of client events, one JSON object per line. Start with [read_trace.py](/awesome-codex/labs/events/read_trace.py), [recovered.jsonl](/awesome-codex/labs/events/recovered.jsonl) and [incomplete.jsonl](/awesome-codex/labs/events/incomplete.jsonl) in the same directory. In a clone they live in `public/labs/events/`. These are synthetic traces. Open a second terminal for this offline step if you are keeping a live session open.

```sh
python3 read_trace.py recovered.jsonl
python3 read_trace.py incomplete.jsonl
```

The first trace contains a retry diagnostic and a failed read of `score.csv`. A second command uses `scores.csv`. Both commands have an `item.completed` event. Compare their status and exit codes.

```text
failed 1 cat score.csv
completed 0 cat scores.csv
scores.csv — invalid: r2. Valid mean: 0.60.
turn.completed
```

The diagnostic goes to standard error. The second trace has the same plausible answer but ends before `turn.completed`. The reader reports a missing completion and exits nonzero. This program checks the lifecycle of **one** turn. It permits a failed command in a completed turn. It cannot verify the arithmetic.

### Capture a real run

Back in the original scratch terminal, set `reader` to the absolute path of the saved script. The following block makes a **second** live request. The two runs can differ. It keeps the log outside the repo and preserves a nonzero exit from Codex.

```sh
reader=/path/to/read_trace.py
trace_file=$(mktemp) &&
if codex exec --sandbox read-only --json "$prompt" > "$trace_file"; then
  python3 "$reader" "$trace_file"
else
  codex_exit_code=$?
  printf 'Codex exited %s. Captured stdout: %s\n' "$codex_exit_code" "$trace_file" >&2
  (exit "$codex_exit_code")
fi
```

Keep logs private. They can include commands, paths and file contents. If no shell command appears, compare the final answer with your independent calculation. A client trace is a summary of runtime events. The [provider stream](../../book/model-requests-and-streaming/) is a different interface.

[Event types](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/exec/src/exec_events.rs#L10-L36) · [Command fields](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/exec/src/exec_events.rs#L148-L166) · [CLI error handling](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/exec/src/lib.rs#L1531-L1547) · [JSON event emission](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/exec/src/event_processor_with_jsonl_output.rs#L451-L462)

## If you get stuck

| Symptom | Check first |
|---|---|
| `codex` cannot be found or a flag is missing | Check `command -v codex`, the installed version and `codex exec --help` against the [CLI reference](https://learn.chatgpt.com/docs/cli/reference#codex-exec). |
| The task cannot find the input | Compare `pwd`, `git rev-parse --show-toplevel` and `ls -l scores.csv` in the same terminal. |
| The trace reader reports invalid JSON | Keep stderr separate. Redirecting a normal text answer or mixing diagnostics into JSONL breaks the format. |
| A command fails and the turn completes | Look for the next attempt and check the final answer. [Tool Failures and Continuation](../../book/tool-failures-and-continuation/) |

**Evidence.** The scratch setup, expected calculation and example trace outcomes are reproducible locally. The live prompt is for your signed-in client. Its wording and tool choices can vary.

Next, [repair a bug](../../guides/prompt-to-patch/) in a separate scratch project or keep this CSV repo for [Project Instructions](../../guides/project-instructions/).
