# Awesome Codex

<img src="src/assets/agent-stack.svg" align="right" width="34%" alt="The Codex harness connects the model to tools and returns their results." />

[![Check and deploy documentation](https://github.com/Jiangwen-Dong/awesome-codex/actions/workflows/deploy.yml/badge.svg?branch=main)](https://github.com/Jiangwen-Dong/awesome-codex/actions/workflows/deploy.yml)

**Codex Internals** is an independent field guide to using coding agents and understanding the public Codex CLI.

Start with a three-row dataset. Ask for a report, catch a convincing wrong answer and review a two-line fix. Then follow a tool call through the Rust code to see exactly what the model receives.

**[Read the handbook](https://jiangwen-dong.github.io/awesome-codex/)** · **[Try the interactive lab](https://jiangwen-dong.github.io/awesome-codex/trace-lab/)** · **[Explore the course](https://jiangwen-dong.github.io/awesome-codex/book/)**

<br clear="right" />

## Start where you need to

| I want to… | Try this |
|---|---|
| See how a tool call works, without installing anything | In the [Tool Call Lab](https://jiangwen-dong.github.io/awesome-codex/trace-lab/), change the call ID, add a duplicate or return a failing exit code. Inspect the JSON after each change. |
| Use the CLI on a task I can check | Run [Your First Session](https://jiangwen-dong.github.io/awesome-codex/start/first-session/), then go [From Prompt to Patch](https://jiangwen-dong.github.io/awesome-codex/guides/prompt-to-patch/) with five tests and a Git diff. |
| Review code in an unfamiliar repository | [Review a Change](https://jiangwen-dong.github.io/awesome-codex/guides/code-review/) in a disposable copy of this lab. Find the input that breaks a seemingly equivalent refactor. |
| Give an agent a project rule and control its access | Compare [Project Instructions](https://jiangwen-dong.github.io/awesome-codex/guides/project-instructions/) with [Tools and Approvals](https://jiangwen-dong.github.io/awesome-codex/guides/tools-and-approvals/). Try a nested directory and a same-directory override. |
| Put a result into a script | [Structured Output](https://jiangwen-dong.github.io/awesome-codex/guides/structured-output/) separates the event log from the final JSON and checks the arithmetic independently. |
| Reuse or extend a workflow | Write a repository skill in [Configuration and Skills](https://jiangwen-dong.github.io/awesome-codex/guides/configuration-and-skills/). Register and call a local Python tool in [MCP Integration](https://jiangwen-dong.github.io/awesome-codex/guides/mcp-integration/). |
| Investigate a claim about agents | Use the [Source Map](https://jiangwen-dong.github.io/awesome-codex/source-map/) to find the relevant assertion. Use the [Research Lab](https://jiangwen-dong.github.io/awesome-codex/research/) to design a comparison. |

## Try an exercise offline

[Download the repository ZIP](https://github.com/Jiangwen-Dong/awesome-codex/archive/refs/heads/main.zip) or use a Git clone. From the project root, try these commands with Python 3. The [offline workbook](public/labs/README.md) and bundled examples need no Codex account, API key or Python packages.

```sh
python3 public/labs/scores/check_report.py public/labs/scores/scores.csv
python3 public/labs/events/read_trace.py public/labs/events/recovered.jsonl
python3 public/labs/tool-call/check.py \
  public/labs/tool-call/01-provider-event.json \
  public/labs/tool-call/02-next-model-request.json
```

The first command finds two valid scores and a mean of **0.60**. The second shows a failed file read followed by a successful retry and a completed turn. The third matches a command result to the original call ID.

Now try a report with the right fields and the wrong answer. **This command should fail.**

```sh
python3 public/labs/scores/check_report.py \
  public/labs/scores/scores.csv public/labs/scores/wrong-mean.json
```

The valid sum is `1.20`. Dividing by all three rows gives `0.40`. Dividing by the two valid rows gives `0.60`. [Repair the bug](src/content/docs/guides/prompt-to-patch.md) or [test the edge cases](src/content/docs/guides/structured-output.md).

## Inside the harness

Start with the [architecture](https://jiangwen-dong.github.io/awesome-codex/architecture/). The harness is the software around the model that prepares requests, routes tool calls and records results. Each chapter follows a question through source code and a test, then gives you a checkpoint with a worked answer.

| Chapter | Question |
|---|---|
| 01 · [One Turn, One Tool Call](https://jiangwen-dong.github.io/awesome-codex/book/one-turn-one-tool-call/) | How does a shell result get into the next request? |
| 02 · [Prompt Construction](https://jiangwen-dong.github.io/awesome-codex/book/prompt-construction-and-tool-declarations/) | What changes when the available tools change? |
| 03 · [Model Requests and Streaming](https://jiangwen-dong.github.io/awesome-codex/book/model-requests-and-streaming/) | Why can four connection attempts produce one reconnect notice? |
| 04 · [Tool Failures and Continuation](https://jiangwen-dong.github.io/awesome-codex/book/tool-failures-and-continuation/) | What reaches the model after a rejected call? |
| 05 · [Steering an Active Turn](https://jiangwen-dong.github.io/awesome-codex/book/steering-an-active-turn/) | How do you know a correction reached the intended turn? |
| 06 · [Context Compaction and Resume](https://jiangwen-dong.github.io/awesome-codex/book/context-compaction-and-resume/) | Which parts of a request survive reopening? |
| 07 · [Session History and Memory](https://jiangwen-dong.github.io/awesome-codex/book/session-history-and-memory/) | How could a new thread know an old fact? |
| 08 · [Subagent Handoffs](https://jiangwen-dong.github.io/awesome-codex/book/subagent-handoffs/) | Can a completion event and a result reach different recipients? |

[Glossary](https://jiangwen-dong.github.io/awesome-codex/glossary/) · [Final investigation](https://jiangwen-dong.github.io/awesome-codex/book/#final-exercise) · [Manuals and research papers](https://jiangwen-dong.github.io/awesome-codex/resources/) · [Open questions](https://jiangwen-dong.github.io/awesome-codex/roadmap/#next-pages)

## What the evidence shows

The source course follows [Codex CLI 0.172.0](https://github.com/openai/codex/tree/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs). The official manuals and your installed CLI can differ from this snapshot.

- **Source inspection** links an implementation claim to a file, line range and [test assertion](https://jiangwen-dong.github.io/awesome-codex/source-map/#run-the-upstream-fixtures). Inspecting an assertion and running it establish different things.
- **Executed CLI probes** use a disposable home and a local scripted provider. [Six experiments](https://jiangwen-dong.github.io/awesome-codex/research/#run-the-pinned-cli-against-a-scripted-provider) cover a command, rejection, repair, schema delivery, seeded memory and transport fallback. A [steering comparison](https://jiangwen-dong.github.io/awesome-codex/research/#compare-an-active-turn-with-an-idle-thread) follows a correction into a second request. Separate [guide checks](https://jiangwen-dong.github.io/awesome-codex/research/#verify-the-cli-guides) cover selected examples on versions 0.172.0 and 0.179.0.
- **Teaching examples** use small synthetic records. A scripted repair verifies what the harness does with a second call. Measuring how often a model chooses that repair needs a [different experiment](https://jiangwen-dong.github.io/awesome-codex/research/#turn-a-chapter-question-into-a-pilot).

## Build locally

Use Node.js 24, npm, Python 3.9 or later and Git. The handbook runs on Astro and Starlight.

```sh
npm ci
npm run dev
```

Open the address Astro prints with `/awesome-codex/` appended. For full-text search, build and preview the production site.

```sh
npm test
npm run preview
```

`npm test` checks the offline labs and source links, builds the site, then verifies the routes, anchors, navigation and search assets. With a separate [upstream checkout](https://jiangwen-dong.github.io/awesome-codex/source-map/#check-the-source-revision), use `npm run check:sources -- /path/to/codex-0.172.0` to check file ranges and test names. These commands require no signed-in model session.

The [articles](src/content/docs/), [course order](src/data/course.mjs), [lab files](public/labs/) and [checks](scripts/) are all in this repository. See [Contributing](CONTRIBUTING.md) for review criteria and how to add a walkthrough.

The site serves DM Sans and Newsreader locally. [Font credits and license](public/fonts/OFL.txt)
