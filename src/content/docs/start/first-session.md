---
title: Your First Session
description: Ask Codex CLI to inspect a small file and check its answer independently.
---

In this walkthrough, Codex inspects a CSV and reports which rows fall outside an allowed range. The example gives you a small task with an answer you can check before studying how the harness performs it.

## Set up a scratch repo

Install Codex CLI and sign in using the [official CLI guide](https://learn.chatgpt.com/docs/codex/cli). Run `codex --version` to see your local release. The flags below were checked against CLI 0.172.0.

Choose a parent directory where you can create a new scratch repository. These commands create its only input file.

```sh
mkdir codex-first-session
cd codex-first-session
git init
cat > scores.csv <<'CSV'
id,score
r1,0.80
r2,1.20
r3,0.40
CSV
```

## Ask for the result

Run one non-interactive turn from that directory. The selected sandbox lets the CLI inspect the workspace with read-only access for shell commands. The prompt gives the task and specifies the expected output fields. [CLI command reference](https://learn.chatgpt.com/docs/developer-commands?surface=cli) · [Sandbox and approvals](https://learn.chatgpt.com/docs/agent-approvals-security)

```sh
codex exec --sandbox read-only \
  'Read scores.csv. List IDs with scores outside the inclusive range [0, 1].
   Report the mean of valid scores to two decimal places.
   Name the file you inspected and leave all files unchanged.'
```

## Check the answer

| Field | Expected value |
|---|---|
| Input | `scores.csv` |
| Invalid row IDs | `r2` |
| Valid scores | `0.80` and `0.40` |
| Mean of valid scores | `0.60` |

Compute the mean as `(0.80 + 0.40) / 2`. If the answer differs, inspect which rows were included and ask Codex to show the input values used for the arithmetic.

## Inspect the turn

Add `--json` to the `codex exec` command before the prompt to receive newline-delimited events on stdout. Look for a completed item corresponding to a command if the agent used one, then find the final assistant message. The prompt and the model can influence which steps actually appear. The expected answer above is derived from the fixture data. [Non-interactive mode and JSON output](https://learn.chatgpt.com/docs/developer-commands?surface=cli)

Continue with [Project Instructions](../../guides/project-instructions/) to make the validation rule reusable, or read [One Turn, One Tool Call](../../book/one-turn-one-tool-call/) to trace a command result through the Rust implementation.
