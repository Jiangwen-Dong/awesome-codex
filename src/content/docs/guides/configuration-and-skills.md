---
title: Configuration and Skills
description: Check how project configuration changes a Codex setting, then add a reusable workflow.
---

This exercise builds on the [CSV task](../../start/first-session/) and its [project instructions](../project-instructions/). In that scratch repository, add a project setting and a reusable score-reporting skill. You can check each change independently.

## Decide what belongs where

Suppose you want every score report to exclude invalid rows, one model run to request less reasoning effort, and an analyst to be able to ask for a reproducible summary. Put the lasting convention in project instructions, apply a one-run setting on the command line, and give the analyst a skill they can name.

```text
codex-first-session/
├── AGENTS.md                         shared validation rule
├── scores.csv                        exercise input
├── .codex/config.toml                project defaults
└── .agents/skills/score-report/
    └── SKILL.md                      report procedure
```

The two hidden directories have different jobs. Keeping a skill under `.codex/` simply because the configuration lives there is an easy way to lose track of what the client discovers. Use the documented [repository skill location](https://learn.chatgpt.com/docs/build-skills) for this exercise.

## Set and inspect a project default

Create `.codex/config.toml` at the scratch repository root.

```toml
model_reasoning_effort = "medium"
```

After inspecting the files in this disposable repository, start Codex there and mark that project trusted if prompted. Run `/debug-config` to inspect the configuration layers. Check that the project file appears as an enabled layer. In `/status`, read the reasoning effort alongside the model name. For a model that supports it, this setting requests medium reasoning effort. Its effect depends on the selected model and the applicable managed requirements. [Config basics](https://learn.chatgpt.com/docs/config-file/config-basic) · [Inspect settings](https://learn.chatgpt.com/docs/developer-settings#inspect-your-settings)

Start a fresh session with an explicit override and compare the effort shown by `/status` with the first session, keeping the model fixed.

```sh
codex -c 'model_reasoning_effort="low"'
```

| Situation | Value selected by the config loader |
|---|---|
| User config says `low`, trusted project config says `medium` | `medium` |
| Same files with an explicit CLI override of `low` | `low` |
| User config says `low`, project is untrusted | `low` |

A project layer supplies defaults. CLI overrides take precedence over it, and managed requirements can constrain the valid settings. [Configuration precedence](https://learn.chatgpt.com/docs/config-file/config-basic#configuration-precedence)

## Package the score report as a skill

Run `mkdir -p .agents/skills/score-report` in the scratch project, then save the following as `.agents/skills/score-report/SKILL.md`. The description helps Codex decide when the workflow applies. The numbered instructions give the selected skill its procedure.

```markdown
---
name: score-report
description: Check a named score CSV when asked for a score report, including invalid IDs, count and valid mean.
---

1. Read the named CSV. If no file was named, ask which file to inspect.
2. Require id and score columns. Flag missing or nonnumeric scores separately.
3. List IDs outside [0, 1] in file order. Count both endpoints as valid.
4. Count valid rows and calculate their mean, rounded half up to two places.
   If none qualify, state that the mean is undefined.
5. Name the input, report the count, IDs and mean, and leave files unchanged.
```

In a fresh interactive session, enter `$score-report Give me the score report for scores.csv.` in the composer. For the scratch CSV, expect a valid count of `2`, invalid ID `r2` and mean `0.60`. The skill’s name and description support discovery. Its body describes the procedure Codex reads when it uses the skill. [Build skills and local discovery](https://learn.chatgpt.com/docs/build-skills)

| Use | Put it in |
|---|---|
| A repo convention that applies across tasks | `AGENTS.md` |
| A client setting, such as the requested reasoning effort | `.codex/config.toml` |
| A repeatable procedure with a clear trigger and output | `.agents/skills/<name>/SKILL.md` |

## Try a second input

Copy [boundaries.csv](/awesome-codex/labs/scores/boundaries.csv) into the scratch repo. In the interactive composer, send `$score-report Give me the score report for boundaries.csv.` Type the dollar sign in Codex. A shell could interpret it as a variable expansion.

- **A positive test** should give count `2`, invalid IDs `under` and `over`, and mean `0.50`.
- **A missing-input test** such as `$score-report Give me the score report.` in a fresh conversation should elicit a request for the filename under this skill’s first step.
- **A comparison** without the explicit skill name tests whether the description is enough for selection. A correct number alone cannot establish that the skill ran. The shared instructions already specify the arithmetic.

These are proposed behavior checks. A deterministic validation script is a better place to enforce the calculation in a pipeline. [Structured Output](../structured-output/)

## Diagnose discovery and execution separately

1. If the setting looks wrong, check `/debug-config` for the file and override that supplied it. Verify the session started in the intended project.
2. If the skill is missing from `/skills` or the `$` picker, check its folder, filename, and YAML frontmatter, then start a fresh session.
3. If the skill runs and the report is wrong, independently calculate `r2` and `0.60` from the scratch CSV. Discovery and correct execution are separate checks. [Inspect settings](https://learn.chatgpt.com/docs/developer-settings#inspect-your-settings) · [Skill invocation](https://learn.chatgpt.com/docs/build-skills#how-chatgpt-and-codex-use-skills)

**Evidence.** With native Codex CLI 0.172.0 and 0.179.0 on arm64 macOS, an isolated App Server `config/read` check returned `medium` for the trusted project, `low` with the CLI override, and `low` when the project was untrusted. The `skills/list` check returned the skill as enabled at its repo path in both trusted and explicitly untrusted projects. This measures discovery only. It leaves selection, execution and output accuracy untested. [Repeat the guide checks](../../research/#verify-the-cli-guides) · [Config read parameters](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/app-server-protocol/src/protocol/v2/config.rs#L391-L413) · [Skills list parameters](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/app-server-protocol/src/protocol/v2/plugin.rs#L18-L36)

Continue with [MCP Integration](../mcp-integration/) to connect an external tool, or read [Prompt Construction and Tool Declarations](../../book/prompt-construction-and-tool-declarations/) to see how another part of the runtime shapes model input.
