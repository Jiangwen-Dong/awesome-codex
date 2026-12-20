---
title: From Prompt to Patch
description: Reproduce two bugs, ask Codex for a small fix, and check a Python patch with tests and a Git diff.
---

A score report says `0.40`. The two valid values are `0.80` and `0.40`. Before you ask for a fix, work backwards. Which denominator would turn their sum of `1.20` into `0.40`?

This exercise takes a bug from a symptom to a reviewed change. **Python 3 and Git are enough** to reproduce it and check the repair. A signed-in Codex CLI is optional for the editing step.

## Start with a failure you can repeat

Make a new directory outside your working repositories. In a Bash or Zsh terminal, run the following block. It downloads the [starter](/awesome-codex/labs/scores/score_mean.py) and [tests](/awesome-codex/labs/scores/score_cases.py) from the published site. Read both before running them. If you cloned Awesome Codex, you can instead copy those two files from `public/labs/scores/` into an empty Git repository.

```sh
mkdir codex-patch-lab &&
cd codex-patch-lab &&
git init -q &&
base=https://jiangwen-dong.github.io/awesome-codex/labs/scores &&
curl -fsS "$base/score_mean.py" -o score_mean.py &&
curl -fsS "$base/score_cases.py" -o score_cases.py
```

Stage the two original files in this disposable repository. This gives `git diff` a baseline without requiring a commit or a configured Git identity. `-B` keeps Python from creating a bytecode cache.

```sh
git add -- score_mean.py score_cases.py
python3 -B -m unittest -v score_cases
```

The first run **should fail**. Check the names and values before continuing. A missing import or an empty test run would describe a setup problem.

| Case | Starter result | Required result |
|---|---|---|
| Two valid scores and one outlier | `"0.40"` | `"0.60"` |
| All scores outside the range | `"0.00"` | `None` |
| Both endpoints, 0 and 1 | `"0.50"` | `"0.50"` |
| Empty input | `None` | `None` |
| One exact decimal, 0.125 | `"0.13"` | `"0.13"` |

## Give the agent a testable task

“Fix the average” leaves open whether to drop outliers, clamp them to the interval, or count them as zeros. State the rule, the permitted changes and the evidence you want back. This is an example prompt for [non-interactive Codex](https://learn.chatgpt.com/docs/non-interactive-mode).

```sh
codex exec --sandbox workspace-write 'Work only in score_mean.py.
Reproduce the failing tests with python3 -B -m unittest -v score_cases.
Include endpoints 0 and 1. Ignore outliers in both the sum and the count.
If no values qualify, return None. Preserve two-place half-up rounding.
Keep the tests and the Git index unchanged. Add no dependencies.
Run the same tests again. Explain the cause and report any remaining failures.'
```

The sandbox lets commands write within the configured scope. The file limit in the prompt is a request to the agent. Verify it with Git. If you want to inspect the diagnosis before allowing edits, first use `--sandbox read-only` and ask only for the cause and proposed change. [Tools and Approvals](../tools-and-approvals/)

<details>
<summary>Try the repair by hand or compare your diff</summary>

The starter filters the numerator but still divides by the original count. It also tests the original list for emptiness. Both conditions need to use the **same population**.

```diff
-    if not scores:
+    if not valid:
         return None
-    mean = sum(valid, Decimal(0)) / len(scores)
+    mean = sum(valid, Decimal(0)) / len(valid)
```

Changing the denominator alone would divide by zero on a nonempty list of outliers. Keeping `Decimal` and `ROUND_HALF_UP` preserves the specified tie behavior.

</details>

## Review the actual change

```sh
git status --short
git diff --check
git diff -- score_mean.py
git diff --exit-code -- score_cases.py
python3 -B -m unittest -v score_cases
```

The index contains two new files, so `A` in the first status column is expected. In the second column, only `score_mean.py` should have `M`. In this setup `git diff` shows **unstaged** edits. If the patch seems to have disappeared, inspect `git diff --cached` as well. Check `??` entries for new files. [Git status](https://git-scm.com/docs/git-status#_short_format) · [Git diff](https://git-scm.com/docs/git-diff)

Expect `Ran 5 tests` and `OK`. A clean test run on changed tests needs closer review. Compare the test file to the downloaded copy. A local green run covers these five cases. It leaves input parsing, duplicate IDs and non-finite values outside this helper’s contract.

## Challenge the patch

Try an example the prompt never gave the agent. Adding an outlier to a nonempty valid set should leave the result unchanged.

```sh
python3 -B - <<'PY'
from decimal import Decimal as D
from score_mean import score_mean

base = [D("0.10"), D("0.90")]
before = score_mean(base)
after = score_mean(base + [D("-4")])
if before != "0.50" or after != before:
    raise SystemExit(f"unexpected change: {before!r} -> {after!r}")
print("PASS: adding an outlier preserved 0.50")
PY
```

For a second review on a real branch with a commit, `codex review --uncommitted` includes staged, unstaged and untracked changes. In the scratch setup this would also include the original staged files. A reviewer needs to know what the baseline was. [CLI review options](https://learn.chatgpt.com/docs/cli/reference#codex-review)

**Evidence.** The starter and the two-line repair were run with Python 3.9 on macOS. The starter fails `test_mixed` and `test_no_valid`. The repair passes all five tests and the extra outlier check. The edited prompt is a suggested live task. The CLI 0.172.0 help lists the illustrated sandbox and review flags.

Next, [review a change in the tool lab](../code-review/) or use [Project Instructions](../project-instructions/) to save the scoring rule. If your next step depends on a machine-readable answer, try [Structured Output](../structured-output/).
