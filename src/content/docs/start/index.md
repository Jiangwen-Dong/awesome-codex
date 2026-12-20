---
title: Start Here
description: Pick a first Codex CLI exercise, learn the agent loop, and choose evidence for your answer.
---

A coding agent can read a file, decide to run a command, see the result and revise its answer. Try that loop on three rows of data before asking it to change a project you care about. You can start with a browser alone.

## Choose a reading path

| What you have | Try this first | You’ll know you’re done when… |
|---|---|---|
| A browser | [Tool Call Lab](../trace-lab/) | You can break a result by changing only its ID, then explain why the right ID can still hide a failure. |
| A terminal, Git and a signed-in CLI | [Your First Session](./first-session/) | You can verify the reported mean and check the original file. |
| Git and Python 3 | [From Prompt to Patch](../guides/prompt-to-patch/) | You can reproduce two failing tests, repair the code and review the diff. |
| An interest in agent design | [Architecture](../architecture/) and the [Concepts Course](../book/) | You can point to the exact request or event that supports a claim. |
| A research question | [Research Lab](../research/#choose-a-check) | You can state the comparison, measurement and what would count against your hypothesis. |

## Meet the agent loop

The **model** proposes a next step. The **harness** is the surrounding software that prepares the input, routes tool requests, applies the active permissions and records observations. A **tool** connects that loop to something concrete, such as a file or a shell. The CLI is the terminal interface you use to start and inspect the work. [Official CLI guide](https://learn.chatgpt.com/docs/codex/cli) · [Architecture](../architecture/)

Imagine asking, “Which scores are invalid?” An agent could inspect `scores.csv`, see `1.20` in row `r2` and report it. Three questions are worth separating.

1. **Did it read the intended file?** Look for the path and the result of a file read or command.
2. **Did the model receive that result?** A provider request can answer this. The [tool fixture](../book/one-turn-one-tool-call/#what-the-test-checks) captures one.
3. **Is the answer right?** Check the row against a rule you know independently. An exit code of zero tells you nothing about the allowed range.

The [glossary](../glossary/) explains terms such as *turn*, *rollout* and *provider* when you meet them later.

## Use the same exercise throughout

The input has three scores, `0.80`, `1.20` and `0.40`. Valid scores include both endpoints of `[0, 1]`. The valid sum is `1.20`, exactly the same number as the outlier. That coincidence makes a useful trap. Ask for **which IDs** were included, as well as the final answer.

| What changes between exercises | Where to try it |
|---|---|
| Give the model a concrete acceptance test and review a small change. | [From Prompt to Patch](../guides/prompt-to-patch/) |
| Trace a browser feature through an unfamiliar project. Test a proposed refactor against a counterexample. | [Review a Change](../guides/code-review/) |
| Keep the rule across tasks. Check the directory that supplies it. | [Project Instructions](../guides/project-instructions/) |
| Decide which actions require writes. | [Tools and Approvals](../guides/tools-and-approvals/) |
| Ask for JSON and catch an answer that has the right fields but the wrong mean. | [Structured Output](../guides/structured-output/) |
| Package the workflow so you can invoke it again. | [Configuration and Skills](../guides/configuration-and-skills/) |
| Fetch the rule from a local server and verify the response. | [MCP Integration](../guides/mcp-integration/) |

## Know which version you are reading

The course follows the public [Codex CLI 0.172.0 source](https://github.com/openai/codex/tree/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs). The official documentation follows the current product. Run `codex --version` and `codex exec --help` before using a version-sensitive example. Keep your usual installation for everyday work. The [scripted probes](../research/#run-the-pinned-cli-against-a-scripted-provider) take a separate executable path when you want to reproduce the snapshot.

The guide examples use Bash or Zsh and synthetic files. A signed-in prompt can send context to a model provider. Use the sample data for practice.

## Take the exercises offline

[Download the project ZIP](https://github.com/Jiangwen-Dong/awesome-codex/archive/refs/heads/main.zip) and extract it, or use a clone. Open `public/labs/README.md` in the extracted folder for a [four-part workbook](https://github.com/Jiangwen-Dong/awesome-codex/blob/main/public/labs/README.md). It starts with Python 3 and needs no site build or model account.

From the project root, try `python3 public/labs/scores/check_report.py public/labs/scores/scores.csv`. If it reports `r2` and `0.60`, you’re ready to compare a passing and failing report. The articles themselves are in `src/content/docs/`.
