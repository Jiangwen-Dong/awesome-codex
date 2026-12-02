---
title: Concepts Course
description: An ordered source walkthrough of the Codex harness with a path through each agent module.
prev: false
---

Start with [Architecture](../architecture/) for the main components and the places where you can observe them. Follow the sequence below with [Codex CLI 0.172.0](https://github.com/openai/codex/tree/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs) open beside the handbook.

## Inside a turn

1. [One Turn, One Tool Call](./one-turn-one-tool-call/)

   [Match a command result to its call ID](./one-turn-one-tool-call/#check-your-understanding).
2. [Prompt Construction and Tool Declarations](./prompt-construction-and-tool-declarations/)

   [Find a hosted tool declaration and compare request inputs](./prompt-construction-and-tool-declarations/#check-your-understanding).
3. [Model Requests and Streaming](./model-requests-and-streaming/)

   [Match streamed text to the completed item](./model-requests-and-streaming/#check-your-understanding).
4. [Tool Failures and Continuation](./tool-failures-and-continuation/)

   [Identify a rejected call and a successful checklist update](./tool-failures-and-continuation/#check-your-understanding).

5. [Steering an Active Turn](./steering-an-active-turn/)

   [Match accepted steering input to the active turn](./steering-an-active-turn/#check-your-understanding).

## State and delegation

6. [Context Compaction and Resume](./context-compaction-and-resume/)

   [Explain what a matching input prefix after resume establishes](./context-compaction-and-resume/#check-your-understanding).
7. [Session History and Memory](./session-history-and-memory/)

   [Choose evidence for a resumed session or a fresh session](./session-history-and-memory/#choose-the-right-check).
8. [Subagent Handoffs](./subagent-handoffs/)

   [Identify who receives the activity event and who receives the result](./subagent-handoffs/#check-your-understanding).

## Read and verify a chapter

Read the worked trace first. Open its source links in order and identify the request, state change, or emitted event at each step. Then locate the assertion and answer the chapter’s check for understanding. Use the [Research Lab](../research/#choose-a-check) to pick an offline exercise, run an upstream fixture, or turn an open question into a small experiment.
