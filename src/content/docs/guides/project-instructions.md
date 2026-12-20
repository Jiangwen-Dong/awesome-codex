---
title: Project Instructions
description: Put a reusable rule in AGENTS.md, test the directory scope and distinguish discovery from compliance.
---

A teammate should be able to ask for “the score report” without restating the calculation every time. Put that convention in `AGENTS.md`. Keep the filename for today’s report and any one-off exceptions in the task prompt. [Official instructions guide](https://learn.chatgpt.com/docs/agent-configuration/agents-md)

## Give the example repo a reusable rule

In the [CSV scratch repo](../../start/first-session/#set-up-a-scratch-repo), create `AGENTS.md` at the Git root. This example describes the rule and an observable output for the empty case.

```markdown
# Score reporting

- Treat scores outside the inclusive range [0, 1] as invalid.
- Exclude invalid values from both the sum and the count.
- Round the valid mean half up to two decimal places.
- If no scores qualify, report the mean as undefined.
- Name the input file and report invalid IDs in file order.
- Leave the source CSV unchanged.
```

Start a fresh run from the root. If Codex asks about trust, review the contents of the disposable project you created. Project trust also affects configuration and tools. [Configuration scope](https://learn.chatgpt.com/docs/config-file/config-basic#configuration-precedence)

```sh
codex exec --sandbox read-only 'Give me the score report for scores.csv.'
```

A correct report names `scores.csv`, identifies `r2` and shows `0.60`. This checks behavior on one input. A model could guess the correct range. To find out whether Codex loaded the file, inspect an instruction that would be difficult to guess.

## Understand the loading order

For this single-workspace example, think of discovery as a walk along the directories from project root to current working directory. Global guidance comes first. Each directory contributes **at most one** file, with `AGENTS.override.md` preferred over `AGENTS.md`, followed by configured fallback filenames. A child override replaces its same-directory candidate. Guidance already selected from the root remains in the combined input. [Discovery rules](https://learn.chatgpt.com/docs/agent-configuration/agents-md#how-codex-discovers-guidance) · [Pinned search path](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/agents_md.rs#L198-L225)

```text
codex-first-session/
├── AGENTS.md                  range, rounding, preservation
├── scores.csv
└── reports/
    ├── AGENTS.md              summary table
    └── AGENTS.override.md     plain-text list, added in step two
```

| Launch directory and state | Project instructions to expect |
|---|---|
| Root, trusted | Root rules only. Merely mentioning `reports/` in the prompt does not move the starting directory. |
| `reports/`, before adding the override | Root rules and the summary table. |
| `reports/`, after adding the override | Root rules and the plain-text list. |
| `reports/`, explicitly untrusted project | No project rules in this check. [Trust gate](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/agents_md.rs#L60-L69) |

## Inspect a nested instruction

Run these commands from the scratch repo root. They create a new `reports` directory and put the prompt captures in a private temporary directory. Captures can include global instructions and local paths. Keep them out of Git. The [experimental debug command](https://learn.chatgpt.com/docs/cli/reference#codex-debug-prompt-input) renders the assembled input locally. [Pinned implementation](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/cli/src/main.rs#L2235-L2244)

```sh
captures=$(mktemp -d) &&
mkdir reports &&
printf 'Include a summary table in score reports.\n' > reports/AGENTS.md &&
codex debug prompt-input 'Give me the score report.' > "$captures/root.json" &&
(cd reports && codex debug prompt-input 'Give me the score report.') > "$captures/nested.json"
```

Search without printing the full prompt. The first command should list both captures. The second should list only `nested.json`.

```sh
grep -lF 'Treat scores outside the inclusive range' "$captures"/*.json
grep -lF 'Include a summary table' "$captures"/*.json
```

Now add the override inside the new directory. In the new capture, expect the root rule and the plain-text instruction. The table rule should appear only in the earlier nested capture.

```sh
printf 'Use a plain-text list for score reports.\n' > reports/AGENTS.override.md &&
(cd reports && codex debug prompt-input 'Give me the score report.') > "$captures/override.json"
grep -lF 'Use a plain-text list' "$captures"/*.json
grep -lF 'Include a summary table' "$captures"/*.json
```

## Diagnose unexpected behavior

- **Both project rules are missing.** Check `pwd`, the Git root and the trust decision. An explicitly untrusted project and a zero instruction budget each stop project instruction loading.
- **The file starts correctly but its last rule is absent.** The pinned loader limits the combined bytes. A file can be truncated to the remaining budget. Move critical conventions earlier and shorten repeated material. [Budget and truncation](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/agents_md.rs#L143-L187)
- **The rule is present but the result is wrong.** Recheck the data and the requested format, then test a second input such as [no-valid.csv](/awesome-codex/labs/scores/no-valid.csv). More discovery debugging will not tell you whether the model applied the rule.

**Reproduced on arm64 macOS.** The [guide probe](../../research/#verify-the-cli-guides) checks all four rows of the table using temporary projects and native CLIs 0.172.0 and 0.179.0. It inspects the prompt input without asking a live model for a report.

Next, compare a written convention with an enforced execution boundary in [Tools and Approvals](../tools-and-approvals/).
