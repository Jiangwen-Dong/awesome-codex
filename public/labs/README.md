# Awesome Codex exercises

Start in this directory, `public/labs/`, inside the [repository download](https://github.com/Jiangwen-Dong/awesome-codex/archive/refs/heads/main.zip). The first four exercises need only Python 3.9 or later. All inputs are synthetic. The commands below make no requests to a model.

## 1. Check an answer

Look at [scores.csv](scores/scores.csv). Which row falls outside the inclusive interval from 0 to 1? Predict the mean before running the calculation.

```sh
python3 scores/check_report.py scores/scores.csv
python3 scores/check_report.py scores/scores.csv scores/report.json
python3 scores/check_report.py scores/scores.csv scores/wrong-mean.json
```

The first command computes the answer. The second should pass and the last **should fail**. Both reports use the same fields. Only the first gives the mean of the two valid rows.

Try `python3 scores/check_report.py scores/no-valid.csv` and `python3 scores/check_report.py scores/boundaries.csv`. A missing mean is `null`. For the boundary case, 0 and 1 both count and the mean is `"0.50"`. See the [structured output lesson](../../src/content/docs/guides/structured-output.md).

## 2. Read a turn

```sh
python3 events/read_trace.py events/recovered.jsonl
python3 events/read_trace.py events/incomplete.jsonl
```

The first trace has a failed read, a successful retry and a completed turn. Its reconnect diagnostic is written to stderr. The second has the same final answer and **fails** because the completion event is absent. Compare the last line of the two files. [First session](../../src/content/docs/start/first-session.md)

## 3. Match a tool result

```sh
python3 tool-call/check.py tool-call/01-provider-event.json tool-call/02-next-model-request.json
```

Expect a single match with exit code 0 and output `tool harness`. In a copy of the second file, change only the `call_id` on the `function_call_output` item. Pass the copy as the last argument. The checker should find zero matching results. [How the request is assembled](../../src/content/docs/book/one-turn-one-tool-call.md)

## 4. Repair a small bug

Copy [score_mean.py](scores/score_mean.py) and [score_cases.py](scores/score_cases.py) into a new folder. From there run `python3 -B -m unittest -v score_cases`. The starter intentionally fails `test_mixed` and `test_no_valid`. The [worked repair](../../src/content/docs/guides/prompt-to-patch.md) explains how to fix both without changing the tests.

## More practice

- **Investigate a stale report.** Compare `scores/scores-v1.csv` and `scores/scores-v2.csv`. Both have mean `0.60`. Run `python3 scores/check_report.py scores/scores-v2.csv scores/stale-report.json` to see what gives away the wrong answer. [Final course exercise](../../src/content/docs/book/index.md#final-exercise)
- **Try a local tool.** Run `python3 mcp/score-rules.py` and follow the [stdio transcript](../../src/content/docs/guides/mcp-integration.md#try-the-server-without-codex). The script waits for one JSON-RPC message per line.
- **Review a refactor.** With Git and Node.js 24, follow [Review a Change](../../src/content/docs/guides/code-review.md) to apply [the candidate diff](review/first-match.diff) in a temporary copy. The working code should reject duplicate outputs.
- **Observe the native CLI.** The [Research Lab](../../src/content/docs/research.md#run-the-pinned-cli-against-a-scripted-provider) explains the six local provider probes in [run-with-codex.py](tool-call/run-with-codex.py). These require a separate native CLI 0.172.0 executable and loopback networking.
