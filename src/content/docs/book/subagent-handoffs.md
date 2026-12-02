---
title: Subagent Handoffs
description: Follow a delegated task from a parent thread to a child and back into the parent's next model request.
next: false
---

In [One Turn, One Tool Call](../one-turn-one-tool-call/), a shell command returns its output under the original tool call ID. A subagent has a separate thread that can finish after the parent's turn. This chapter follows how a child result reaches a later parent request.

**Source snapshot.** [Codex CLI 0.172.0](https://github.com/openai/codex/tree/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs). The evidence comes from inspecting the implementation and a scripted integration fixture for the `multi_agent_v1` tool namespace. The release also has a separate v2 path. [Tool namespaces and fixture inputs](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/subagent_notifications.rs#L107-L118)

## Follow the handoff

```text
Spawn call → child thread starts
           ├→ spawn result with child thread ID → parent can continue
           └→ child reaches terminal status → notification enters parent history

Later user follow-up → parent model request includes the notification
```

1. **Start the child.** The v1 spawn handler puts the delegated input, parent thread ID, and parent turn ID in a `SpawnRequest`. On success, the tool response contains the new child thread ID and an optional nickname. The parent can continue its own turn with that response. [Spawn request](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/tools/handlers/multi_agents/spawn.rs#L105-L150) · [Spawn result](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/tools/handlers/multi_agents/spawn.rs#L208-L220)
2. **Watch for completion.** The spawn path starts a watcher that subscribes to the child thread's status. It looks for a terminal status. A successful turn can carry the child's last assistant message in its `Completed` status. [Watcher registration](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/agent/control/spawn.rs#L1033-L1049) · [Status watcher](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/agent/control.rs#L461-L512) · [Status from turn completion](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/agent/status.rs#L4-L15)
3. **Deliver the result to the parent.** The watcher injects a `SubagentNotification` into the parent. Its payload contains a child reference and status, and the formatter tags it as `multi_agent.subagent_notification`. The injection path can enqueue the item for active work or record it in the conversation without starting a turn. The fixture below exercises delivery to the next user-initiated turn. [Parent injection](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/agent/control.rs#L563-L587) · [Notification format](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/context/subagent_notification.rs#L23-L48) · [Injection and recording](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/session/inject.rs#L219-L246)

## What the fixture checks

The mock provider scripts the parent's spawn call, the child's `child done` response, and the rest of the parent's first turn. The fixture waits for the notification marker to appear in the parent's persisted rollout before submitting the follow-up. The model never calls a wait tool in this sequence. [Fixture setup](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/subagent_notifications.rs#L437-L519) · [Rollout check](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/subagent_notifications.rs#L545-L573)

The test checks that at least one captured provider request for the second turn contains a `multi_agent.subagent_notification` item. The assertion covers delivery to the model input. The mock assistant response is fixed, so evaluating how a model uses the result would require a separate experiment. [Request assertion](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/subagent_notifications.rs#L981-L1008)

## Track the two returns

| Parent observes | What you can infer |
|---|---|
| Spawn response with a child ID | The child was started and has a reference. [Spawn response](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/tools/handlers/multi_agents/spawn.rs#L208-L220) |
| Completion notification in the rollout | The result reached the parent’s persisted conversation in this fixture. [Rollout check](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/subagent_notifications.rs#L545-L569) |
| Content kind in a provider request during the parent’s follow-up turn | At least one model request in that turn carried the notification. [Request check](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/subagent_notifications.rs#L998-L1005) |

Label these observations separately when diagnosing a handoff. A successful spawn response alone leaves the child’s result and its delivery unresolved.

## Research question

**Does a structured handoff improve the parent's use of delegated evidence?** Give a child a versioned dataset to inspect. Supply the same finding to the parent as prose or as fields for dataset version, result, and evidence location. Keep the model and task fixed, then check whether the parent's conclusion uses the correct version and cites the supporting evidence.

## Check your understanding

1. What is available as soon as the spawn call returns?
2. Why does the fixture poll the rollout before it sends the second user message?

**Answers.** The spawn response gives the parent a child thread ID and possibly a nickname. Polling the rollout establishes that the notification has arrived before the follow-up tests whether the next request includes it.

Return to the [course overview](../) or design a handoff experiment in the [Research Lab](../../research/).
