---
title: Tools and Approvals
description: Choose a sandbox for a task, inspect an approval request and distinguish permission failures from command failures.
---

A prompt can ask Codex to leave a file alone. A sandbox can restrict where a command may write. An approval policy controls when Codex can request a review. You need to know which of these controls you are looking at when a task stops.

## Choose a mode for the task

| Task | Interactive CLI example | Check before starting |
|---|---|---|
| Inspect the three-row CSV | `codex --sandbox read-only --ask-for-approval on-request` | The current folder contains only the intended exercise. No file needs to change. |
| Repair the mean helper | `codex --sandbox workspace-write --ask-for-approval on-request` | The writable roots include the scratch project. You know which files should change. |

A sandbox sets boundaries for model-generated commands. `on-request` lets the runtime request review in supported situations. The reviewer can depend on the effective configuration. A request outside the scope can be denied. A read-only session still lets the model read permitted data. Use synthetic files in the exercises. [Agent approvals and security](https://learn.chatgpt.com/docs/agent-approvals-security) · [CLI options](https://learn.chatgpt.com/docs/cli/reference)

## Check the effective scope

In the interactive CLI, use `/status` to compare the active directory and permissions with the task. Inspect `/permissions` for available modes. If a setting seems to have no effect, open `/debug-config` and check which configuration layers or managed requirements apply. [Inspect settings](https://learn.chatgpt.com/docs/developer-settings#inspect-your-settings) · [Status example](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/tui/src/status/snapshots/codex_tui__status__tests__status_snapshot_includes_reasoning_details.snap#L12-L15) · [Config display](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/tui/src/debug_config.rs#L122-L165)

**Before allowing edits**, save a baseline from a shell you control.

```sh
pwd
git status --short
git diff --stat
git diff --cached --stat
```

Together these reveal the location, untracked files and existing changes in the working tree and index. After the run, repeat them and inspect the relevant diffs. For a report that should leave no new file, check status as well as the source checksum. For a patch, [run the regression tests yourself](../prompt-to-patch/#review-the-actual-change).

### Whose action is it?

Consider `codex exec --sandbox read-only --json "$prompt" > "$trace_file"`. Your shell opens the trace file for redirection. A command proposed by the model runs under the selected policy. A separately launched MCP server has its own capabilities. Review a server’s executable and the resources it can reach before you configure it. [Non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode) · [MCP Integration](../mcp-integration/)

## Read an approval request

Compare the proposed action with the requested outcome. Check the working directory, arguments, redirections, chained commands and external destinations. Distinguish approval of a single action from a proposed persistent rule.

| Proposed action in a CSV inspection | How to reason about it |
|---|---|
| `cat scores.csv` | Reading the sample fits the task. Verify that the working directory is the scratch repo. |
| `python3 score_report.py > report.txt` | The redirect creates or replaces a file. Inspect the script too. If you only asked for a reply, request the result in chat. |
| Upload the CSV to a remote service | A local arithmetic check needs no upload. Decline that action and keep the work local. |
| Change permissions after an argument error | Check the tool schema first. A missing required field will remain missing under broader permissions. |

These are review exercises. Whether the CLI actually prompts for any particular command depends on the active policy, platform and rules. [Common combinations](https://learn.chatgpt.com/docs/agent-approvals-security#common-sandbox-and-approval-combinations)

## Locate a failure before retrying

| Observation | Evidence to inspect | Sensible next action |
|---|---|---|
| Handler rejected the input | Error names a missing field. No corresponding state update occurred. | Correct the arguments. [Plan repair](../../book/tool-failures-and-continuation/#follow-a-scripted-repair) |
| Approval was declined | A completed command item can have no exit code. The provider receives a reason in the [approval fixture](../../book/tool-failures-and-continuation/#trace-an-approval-decision). | Respect the decision and choose a permitted way to complete the task. |
| A command returned a nonzero code | Read stderr and the actual path. A wrapper or sandbox launcher can fail before the intended program starts. | Verify the environment and repair the specific failure. |
| The tool reported success | Compare the intended artifact with the baseline. | Run the acceptance test. An exit status alone cannot verify the user’s goal. |

<details>
<summary>Practice with a misleading result</summary>

An agent reports “done” and the provider request has the right call ID. The output says `sandbox_apply: Operation not permitted`. Which facts do you have?

The harness returned an observation associated with the call. The sandbox launcher reported an error. The intended command’s work remains unverified. This happened during a nested-sandbox run of the [tool probe](../../research/#run-the-pinned-cli-against-a-scripted-provider). Check the host’s support for the requested sandbox. Avoid widening access just to make a check pass.

</details>

Next, [check structured answers](../structured-output/) or [follow the approval and hook fixtures](../../book/tool-failures-and-continuation/#trace-an-approval-decision).
