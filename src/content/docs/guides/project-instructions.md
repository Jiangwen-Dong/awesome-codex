---
title: Project Instructions
description: Give Codex repo-specific guidance with AGENTS.md and verify which scope applies.
---

Use `AGENTS.md` for rules that should carry across tasks in a repository, such as validation commands and the files a task is expected to preserve. Use the task prompt for the current request. [Official AGENTS.md guide](https://learn.chatgpt.com/docs/agent-configuration/agents-md)

## Give the example repo a reusable rule

In the scratch repo from [Your First Session](../../start/first-session/), create an `AGENTS.md` at the repository root.

```markdown
# Score reporting

- Treat scores outside the inclusive range [0, 1] as invalid.
- Exclude invalid scores from the mean and round the result to two decimal places.
- Report the file name and the invalid row IDs.
```

Start a new run from that repository. The prompt can now ask for the report without repeating the validation rule.

```sh
codex exec --sandbox read-only 'Give me the score report for scores.csv.'
```

For the running example, compare the result with `r2` as the invalid row and `0.60` as the valid mean. If you are testing instruction discovery, check whether the answer follows the rule and whether the run started in the directory you intended.

## Understand the loading order

Codex collects global guidance, then starts at the project root and walks down to the current working directory. It picks at most one instructions file per directory. `AGENTS.override.md` takes precedence over `AGENTS.md` in the same directory, and configured fallback filenames come after them. More specific guidance appears later in the combined instructions. [Discovery and overrides](https://learn.chatgpt.com/docs/agent-configuration/agents-md#how-codex-discovers-guidance)

If one part of a larger repository has its own validation command, give that directory its own instructions and start the run there. An instruction file in a child directory lies outside the startup discovery path when Codex starts at the root. [Project instruction scope](https://learn.chatgpt.com/docs/agent-configuration/agents-md#layer-project-instructions)

## Diagnose unexpected behavior

Check the working directory, any `AGENTS.override.md` along its path, and the instructions-size budget if a file is long. Start a fresh run in the target directory when comparing different instruction files. [Discovery troubleshooting](https://learn.chatgpt.com/docs/agent-configuration/agents-md#troubleshoot-discovery-issues)

Read [Tools and Approvals](../tools-and-approvals/) for runtime permissions or [Configuration and Skills](../configuration-and-skills/) to turn the score-report procedure into a reusable skill.
