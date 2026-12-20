---
title: Structured Output
description: Separate a CLI event log from a final JSON answer, then test the answer against the source data.
---

Both reports below have the right field names and types. Only one describes [the three-row CSV](../../start/first-session/). A schema can tell a program how to read a result. To decide whether to use it, check the data too.

| Field | Report A | Report B |
|---|---|---|
| `file` | `"scores.csv"` | `"scores.csv"` |
| `invalid_ids` | `["r2"]` | `["r2"]` |
| `valid_count` | `2` | `2` |
| `mean` | `"0.60"` | `"0.40"` |

## Check two answers offline

Download [scores.csv](/awesome-codex/labs/scores/scores.csv), [check_report.py](/awesome-codex/labs/scores/check_report.py), [report.json](/awesome-codex/labs/scores/report.json) and [wrong-mean.json](/awesome-codex/labs/scores/wrong-mean.json) into one folder. In a clone, use `public/labs/scores/`. Python 3 is the only dependency.

```sh
python3 check_report.py scores.csv
python3 check_report.py scores.csv report.json
python3 check_report.py scores.csv wrong-mean.json
```

The first command calculates a reference. The second passes. The third exits nonzero with `FAIL: mean: expected '0.60', got '0.40'`. Report B is consistent with dividing the valid sum by the total number of rows. See [From Prompt to Patch](../prompt-to-patch/) to repair that bug in code.

The checker targets these small CSVs. It requires the header `id,score`, unique nonblank IDs and finite decimal values. It rejects a malformed row instead of silently dropping it. It computes the valid count and mean independently, checks the filename, and compares invalid IDs in file order. A missing field, extra field or duplicated JSON key fails the check.

## Design the output contract

Save [report.schema.json](/awesome-codex/labs/scores/report.schema.json) next to the CSV. The report represents the rounded mean as a decimal **string** so `"0.60"` retains its trailing zero. A mean of zero is a real measurement. Use JSON `null` when there were no valid rows. Requiring the field makes an omitted value distinguishable from that case.

```json
{
  "type": "object",
  "properties": {
    "file": { "type": "string" },
    "invalid_ids": { "type": "array", "items": { "type": "string" } },
    "valid_count": { "type": "integer" },
    "mean": { "type": ["string", "null"] }
  },
  "required": ["file", "invalid_ids", "valid_count", "mean"],
  "additionalProperties": false
}
```

The schema permits any string for `mean`. The task and checker impose the two-decimal rule. A different consumer might prefer integer hundredths. Pick a representation with a documented rounding convention and absence case.

## Capture a live answer

Use your own signed-in CLI. In the [scratch repository](../../start/first-session/#set-up-a-scratch-repo), keep only `scores.csv`, `report.schema.json` and `check_report.py` for this experiment. Leave the reference answers outside the workspace so they cannot supply the requested result. The shell creates a fresh directory for each run to avoid accepting an old answer.

```sh
run_dir=$(mktemp -d) &&
codex exec --sandbox read-only --json \
  --output-schema report.schema.json \
  -o "$run_dir/answer.json" \
  'Read scores.csv. Use the file basename. Give invalid IDs in row order.
   Accept 0 through 1 inclusive. Count valid rows. Return their mean as
   a string rounded half up to two decimal places, or null if none qualify.
   Leave the workspace unchanged.' > "$run_dir/events.jsonl" &&
python3 check_report.py scores.csv "$run_dir/answer.json"
```

| Destination | Question it answers |
|---|---|
| `events.jsonl` via `--json` | Which client events arrived? Read one JSON object per line. [Trace reader](../../start/first-session/#inspect-the-turn) |
| `answer.json` via `-o` | What final message did the CLI save? Parse this file as one JSON document. |
| Checker’s exit status | Did every field agree with the data? A failed CLI run short-circuits the chain before the checker. |

The redirection and last-message file belong to the calling shell and CLI. The sandbox flag governs commands the model proposes. Treat both files as potentially sensitive. Check local option support with `codex exec --help`. [Non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode) · [CLI options](https://learn.chatgpt.com/docs/cli/reference#codex-exec)

## Test the hard cases

Run `python3 check_report.py boundaries.csv` and `python3 check_report.py no-valid.csv` after saving the two inputs. Predict the output first.

| Input | Invalid IDs | Count | Mean |
|---|---|---|---|
| [boundaries.csv](/awesome-codex/labs/scores/boundaries.csv) | `under`, `over` | 2 | `"0.50"` |
| [no-valid.csv](/awesome-codex/labs/scores/no-valid.csv) | `below`, `above` | 0 | `null` |

For a live comparison, replace the filename in **both** the prompt and checker. The second dataset catches programs that treat an undefined mean as zero. For a harder case, [check a stale report](../../book/#final-exercise) whose filename, count and mean all look correct.

## What the implementation checks

The [upstream fixture](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/exec/tests/suite/output_schema.rs#L9-L43) gives `codex exec` a schema and a scripted reply. Its [assertion](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/exec/tests/suite/output_schema.rs#L45-L59) inspects `text.format` in the provider request for `type: json_schema`, strict mode, the name and the schema itself. The scripted provider supplies plain text. This test measures request construction.

The handbook’s [schema probe](../../research/#run-the-pinned-cli-against-a-scripted-provider) ran a separate check with native CLI 0.172.0 on arm64 macOS. It captured the four-field schema in `text.format` and verified that `-o` saved Report B from a local scripted provider. The provider performed no inference or schema enforcement. The offline checker caught the wrong mean. A live model’s accuracy is a separate experiment.

Use [Configuration and Skills](../configuration-and-skills/) to save the reporting procedure, or [Research Lab](../../research/#turn-a-chapter-question-into-a-pilot) to design a comparison.
