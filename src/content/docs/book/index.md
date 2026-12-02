---
title: Concepts Course
description: An ordered source walkthrough of the Codex harness with a path through each agent module.
prev: false
---

Start with [Architecture](../architecture/) for the main components and the places where you can observe them. Follow the sequence below with [Codex CLI 0.172.0](https://github.com/openai/codex/tree/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs) open beside the handbook.

## Inside a turn

1. [One Turn, One Tool Call](./one-turn-one-tool-call/) follows a proposed command to execution and the next model request.
2. [Prompt Construction and Tool Declarations](./prompt-construction-and-tool-declarations/) shows where instructions and tool schemas enter the request and how they change.
3. [Model Requests and Streaming](./model-requests-and-streaming/) follows a provider event from partial text to the completion of a conversation item.
4. [Tool Failures and Continuation](./tool-failures-and-continuation/) follows a validation error back to the model within the same turn.

## State and delegation

5. [Context Compaction and Resume](./context-compaction-and-resume/) follows a compacted checkpoint through reopening and compares what the model sees.
6. [Session History and Memory](./session-history-and-memory/) distinguishes live context, saved rollouts, and local memories.
7. [Subagent Handoffs](./subagent-handoffs/) follows delegated work into a child thread and its result back into the parent’s next model request.

## Read and verify a chapter

Read the worked trace first. Open its source links in order and identify the request, state change, or emitted event at each step. Then locate the assertion and answer the chapter’s check for understanding. The [fixture index](../source-map/#run-the-upstream-fixtures) gives the filters for running the tests. The [Research Lab](../research/) helps you turn an open question into a small experiment.
