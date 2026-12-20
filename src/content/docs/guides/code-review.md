---
title: Review a Change
description: Review a small refactor of the tool lab, find a counterexample and verify the finding in a disposable Git repository.
---

A proposed refactor replaces an array search with a first-match lookup. It uses less code and the standard example still passes. Would you approve it?

This exercise uses the actual JavaScript behind the [Tool Call Lab](../../trace-lab/). You’ll map a feature in an unfamiliar repository, review a [candidate diff](/awesome-codex/labs/review/first-match.diff) and reproduce the smallest case that breaks. Use Git, Node.js 24, Python 3 and a clone of [Awesome Codex](https://github.com/Jiangwen-Dong/awesome-codex). No package install or account is needed for the local checks. The two model prompts are optional.

## Map the feature before reading the patch

From the root of the clone, locate the rule, the UI that reports it and a test of its behavior. Start with a string users can see.

```sh
grep -nE 'Duplicate results|inspectResult' src/lib/trace.mjs \
  src/components/TraceLab.astro scripts/tests/trace.test.mjs
```

The browser component calls `inspectResult`. The function checks an array of input items. The Node test changes one or more fields and compares the JavaScript result with both an expected boolean and a separate Python program. Before opening the diff, write down the requirement in your own words.

A useful first prompt for a larger project asks for a small map, with evidence for each step. In a signed-in client, you could run this from a clean clone.

```sh
codex exec --sandbox read-only 'Trace the "Duplicate results" message from
the browser control to the function that decides it. Identify the relevant
test and the independent checker. Cite files and symbols. Explain one
thing the automated test does not exercise. Leave the repository unchanged.'
```

Check the proposed map against the files. A Node test that imports the decision function can verify all its inputs while missing a stale display after a form reset. UI behavior needs a browser check too.

## Create a disposable review

The following Bash or Zsh block copies five files into a new directory, creates a local baseline commit **in that copy**, and runs the original test. The sample identity applies only to this commit. The original checkout stays untouched. Keep this shell open and stop if the baseline fails.

```sh
source_dir="$PWD" &&
review_dir=$(mktemp -d) &&
mkdir -p "$review_dir/src/lib" "$review_dir/scripts/tests" "$review_dir/public/labs/tool-call" &&
cp src/lib/trace.mjs "$review_dir/src/lib/" &&
cp scripts/tests/trace.test.mjs "$review_dir/scripts/tests/" &&
cp public/labs/tool-call/{01-provider-event.json,02-next-model-request.json,check.py} \
  "$review_dir/public/labs/tool-call/" &&
cd "$review_dir" &&
git init -q &&
git add -- src scripts public &&
git -c user.name="Review Lab" -c user.email="lab@example.invalid" \
  -c commit.gpgsign=false commit -qm "Record the working example" &&
node --test scripts/tests/trace.test.mjs
```

Confirm that `pwd` points to the temporary directory. Now apply the candidate in the copy. The first command checks that the patch fits without editing anything.

```sh
patch="$source_dir/public/labs/review/first-match.diff" &&
git apply --check "$patch" &&
git apply "$patch" &&
git status --short &&
git diff -- src/lib/trace.mjs
```

Expect one unstaged change, ` M src/lib/trace.mjs`. If you see other files, inspect the baseline before continuing. [Git status columns](https://git-scm.com/docs/git-status#_short_format) · [Git diff](https://git-scm.com/docs/git-diff)

## Ask for a review

Try the review yourself first. Which input could make `find` and `filter` lead to different decisions? What would the reader see? Would the original example catch it?

For a second opinion in the scratch repo, a signed-in Codex CLI can review the working tree. Check `codex review --help` on your version. This is a live request. The [review command](https://learn.chatgpt.com/docs/cli/reference#codex-review) can include staged, unstaged and untracked files, which is why the baseline above is committed.

```sh
codex --sandbox read-only review --uncommitted
```

The [pinned review entry point](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/cli/src/main.rs#L1229-L1251) builds an execution command and [inherits the root sandbox option](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/utils/cli/src/shared_options.rs#L137-L145). This is why `--sandbox` appears before `review` above.

For a focused follow-up, give the review a contract. Ask for one reproducible finding before requesting a fix.

```text
Review the unstaged diff in src/lib/trace.mjs. The lab accepts exactly one
matching result with exit code zero and the expected output. Give the
smallest input that changes the verdict. Name the affected function,
expected and actual outcomes, and a test command. Leave files unchanged.
```

This prompt reveals part of the answer. If you compare the two reviews, record that the second one received more information.

## Verify the finding

Run the same test on the candidate. **This run should fail.** Look for the combination containing `"copies":2`, `"exit":0` and `"text":"tool harness"`. A missing dependency would be a different failure.

```sh
node --test scripts/tests/trace.test.mjs
```

<details>
<summary>Compare your review with a worked finding</summary>

**The proposed lookup accepts duplicate results.** In `inspectResult`, `find` stops at the first matching output. With two identical successful outputs under the original call ID, the candidate reports “One matching result”. The lab requires exactly one and should report “Duplicate results”.

A single successful output still passes. A wrong ID still fails. A test with two outputs whose first copy already has a bad exit code could reject the input for the wrong reason. Two **valid** copies isolate the lost uniqueness check.

Keep the original count check or use a scan that rejects a second match. Retain the two-copy regression case. The [upstream Rust helper](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/common/responses.rs#L379-L387) also uses a first-match lookup. Its purpose is to retrieve one result in a fixture. The stronger uniqueness requirement belongs to this lab.

</details>

To return the scratch copy to its baseline, reverse **only** the example patch. The check fails if it no longer applies cleanly. This block assumes you have made no other edits.

```sh
git apply --reverse --check "$patch" &&
git apply --reverse "$patch" &&
git diff --exit-code &&
node --test scripts/tests/trace.test.mjs &&
cd "$source_dir"
```

**Evidence.** The baseline passes, the candidate fails on two identical successful outputs, and reversing it restores the passing test. The [offline test suite](https://github.com/Jiangwen-Dong/awesome-codex/blob/main/scripts/tests/test_labs.py) checks this sequence. The live review’s wording and findings are open outcomes.

## Take it back to your repository

Before reviewing an existing branch, identify the intended base and inspect the changed files. For a branch comparison, `codex review --base main` assumes the intended base really is `main`. For one commit use `codex review --commit SHA` with that commit’s ID. A working-tree review answers a different question. [Review options](https://learn.chatgpt.com/docs/cli/reference#codex-review)

For each finding, ask for the affected code, triggering input, observed consequence and smallest regression test. Remove claims you cannot reproduce or support from the source. If a project rule belongs in future tasks, document it in [Project Instructions](../project-instructions/).
