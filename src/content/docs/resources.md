---
title: Resources
description: Find the right manual, protocol, Rust assertion or research paper for a question about coding agents.
---

Choose a source that can answer your question. For a flag on your machine, start with `codex --version` and `codex exec --help`. For a disagreement about how the harness behaves, start with the exact release and the observation you want to explain.

## Official Codex references

| OpenAI reference | What to do with it |
|---|---|
| [CLI quickstart](https://learn.chatgpt.com/docs/codex/cli) and [command reference](https://learn.chatgpt.com/docs/cli/reference) | Install the client, check authentication and look up the command you intend to run. Confirm version-sensitive options in your installed help. |
| [Non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode) | Compare the event stream, schema option and saved final message with the [two example reports](../guides/structured-output/). |
| [Project instructions](https://learn.chatgpt.com/docs/agent-configuration/agents-md) and [configuration order](https://learn.chatgpt.com/docs/config-file/config-basic#configuration-precedence) | Check the working directory and project trust. Instructions and configuration use different lookup rules. [Test the distinction](../guides/project-instructions/#inspect-a-nested-instruction). |
| [Approvals and sandboxing](https://learn.chatgpt.com/docs/agent-approvals-security) | Identify where a command can run and when a decision is requested. Rehearse the [permission examples](../guides/tools-and-approvals/) in a scratch repository. |
| [Skills guide](https://learn.chatgpt.com/docs/build-skills) and [OpenAI skills catalog](https://github.com/openai/skills) | Compare a skill’s description with its actual procedure and supporting files. Try the [score-report skill](../guides/configuration-and-skills/#package-the-score-report-as-a-skill) before adopting a larger example. |
| [MCP configuration](https://learn.chatgpt.com/docs/extend/mcp?surface=cli) and [App Server](https://learn.chatgpt.com/docs/app-server) | Look up how to register a tool server and which messages a Codex client can send. Follow both sides of a [direct tool call](../guides/mcp-integration/). |
| [Memory controls](https://learn.chatgpt.com/docs/customization/memories) | Check which surface and settings the documentation describes. Compare with the [pinned local memory path](../book/session-history-and-memory/) before drawing a conclusion about a new thread. |
| [Public repository](https://github.com/openai/codex) and [0.172.0 release](https://github.com/openai/codex/releases/tag/rust-v0.172.0) | Use the current project for updates. Use the [Source Map](../source-map/#check-the-source-revision) to reproduce this course’s revision. |

The manuals can change independently of the pinned source. If your CLI disagrees with an example, record the version, exact command, effective settings and smallest reproducible difference.

## Choose a resource by question

### Did the agent change the intended files?

Read [Git’s short status format](https://git-scm.com/docs/git-status#_short_format) and [the diff reference](https://git-scm.com/docs/git-diff). In [From Prompt to Patch](../guides/prompt-to-patch/#review-the-actual-change), the starter files are already staged. Predict the two status columns for the edited file. Then compare `git diff` with `git diff --cached` and look for untracked files. In [Review a Change](../guides/code-review/), the baseline is committed. Compare what the review includes in each setup.

### Why was a tool listed but never called?

Trace the stages separately. The [MCP lifecycle](https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle) covers initialization. The [stdio transport](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports#stdio) explains message framing. The [tools specification](https://modelcontextprotocol.io/specification/2025-11-25/server/tools) defines listing and calling. Try the [Python transcript](../guides/mcp-integration/#try-the-server-without-codex) and locate the reply that **actually contains the rule**. A direct call still leaves model selection untested.

### Is a skill portable?

Compare the directory and frontmatter with the [Agent Skills specification](https://agentskills.io/specification). Next check the host’s [discovery and invocation rules](https://learn.chatgpt.com/docs/build-skills). A well-formed skill can depend on a missing executable or a project-specific path. Test it in a clean directory with only the declared inputs.

### Which record would prove that a model received an observation?

Start with the [architecture diagram](../architecture/) and the [glossary](../glossary/). Inspect the next provider request for the observation under the right call ID. A terminal transcript shows what a client printed. A provider request shows what the harness sent. A claim about how that information affected the answer requires a separate comparison.

## Upstream tests

The [fixture index](../source-map/#run-the-upstream-fixtures) includes test commands for the eight chapters. Try reading three assertions in increasing order of complexity. For each, predict a plausible bug that could still pass.

1. **Match one result.** The [tool harness assertion](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/tool_harness.rs#L126-L133) checks a command transcript. Compare its [lookup helper](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/common/responses.rs#L379-L387) with the duplicate case in the [Tool Call Lab](../trace-lab/).
2. **Compare two histories.** The [resume and fork check](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/compact_resume_fork.rs#L235-L265) compares normalized prefixes. Read which fields the test normalizes. Ask whether a summary could preserve the prefix and lose a crucial fact.
3. **Follow two recipients.** The [completion event](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/subagent_notifications.rs#L3251-L3288) identifies the requesting thread. The [later result](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/subagent_notifications.rs#L3290-L3334) is checked in a root request. Explain how those observations can coexist.

Inspecting a test tells you what it checks. To report a run, record the selected test names, result and any [skip conditions](../source-map/#run-the-upstream-fixtures).

## Research reading

These papers provide concepts and study designs. Evidence about this particular Codex release comes from the linked code and reproducible checks.

- **[ReAct](https://arxiv.org/abs/2210.03629v3)**, Yao et al. Study how actions and observations alternate on interactive tasks. Annotate the [two requests](../book/one-turn-one-tool-call/) with the action and its observation. A request trace supplies no access to a model’s private reasoning.
- **[Cognitive Architectures for Language Agents](https://arxiv.org/abs/2309.02427v3)**, Sumers et al. Use the paper’s distinctions between memory, action and decision making to classify a [rollout, a compacted history and a memory summary](../book/session-history-and-memory/). Record what causes each one to be read.
- **[SWE-agent](https://arxiv.org/abs/2405.15793v3)**, Yang et al. Examine how the interface an agent uses can affect software engineering tasks. Adapt the [repair experiment](../research/#turn-a-chapter-question-into-a-pilot) by changing one piece of error feedback while keeping the task and tool fixed.
- **[Lost in the Middle](https://arxiv.org/abs/2307.03172v3)**, Liu et al. Use the position of a needed fact as an experimental variable. In the [compaction exercise](../book/context-compaction-and-resume/#research-question), first verify the fact survived. Then vary where it appears and score whether the agent uses it.
- **[τ-bench](https://arxiv.org/abs/2406.12045v1)**, Yao et al. Study tool use with user interaction and policy constraints. For a [mid-turn correction](../book/steering-an-active-turn/), score the final state and repeat the same task. Separate occasional success from success on every repetition.

Pick one comparison and write a [run record](../research/#record-a-run) before gathering results. Include the result that would make you revise your prediction.
