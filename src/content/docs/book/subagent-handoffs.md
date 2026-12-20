---
title: Subagent Handoffs
description: Trace v1 parent–child handoffs and see how v2 routes completion activity and worker results across threads.
next: false
---

In [One Turn, One Tool Call](../one-turn-one-tool-call/), a shell command returns its output under the original tool call ID. A subagent has a separate thread that can finish after the parent's turn. This chapter follows how a child result reaches a later parent request.

**Evidence.** Both traces come from reading scripted integration tests in [Codex CLI 0.172.0](https://github.com/openai/codex/tree/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs). The first uses the `multi_agent_v1` tool namespace. The [v2 trace](#route-a-v2-peer-follow-up) examines a task sent between siblings. [Tool namespaces and fixture inputs](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/subagent_notifications.rs#L107-L118)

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

## Route a v2 peer follow-up

The v2 fixture creates two children of the root thread, `/root/requester` and `/root/worker`. The requester calls `collaboration.followup_task` on the worker. Both `followup_task` and `send_message` use the same dispatch path. The former selects `TriggerTurn` and supplies the caller’s turn ID as `parent_turn_id`. The latter selects `QueueOnly`. [Shared dispatch](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/tools/handlers/multi_agents_v2/message_tool.rs#L57-L82) · [Delivery modes](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/agent/control/delivery.rs#L12-L42) · [Scripted follow-up](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/subagent_notifications.rs#L3094-L3132)

| Where to look | What the fixture establishes |
|---|---|
| Worker’s provider request | The matcher checks for the follow-up text in the request and for an `agent_message` item as separate conditions. The test identifies the request by the worker thread ID and extracts the worker turn ID. [Request match](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/subagent_notifications.rs#L3118-L3132) · [Turn ID](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/subagent_notifications.rs#L3183-L3204) |
| Requester’s completion event | The harness emits a completed activity item to the initiating sibling. The test checks that the event identifies the requester’s thread and original turn, with an activity ID derived from the worker’s follow-up turn. [Event routing](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/agent/control/completion.rs#L51-L85) · [Event assertion](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/subagent_notifications.rs#L3251-L3288) |
| Root’s later provider request | The result text is sent to the worker’s parent. After the root receives a new user prompt, the test checks a later request for an `agent_message` from `/root/worker` to `/root` containing `peer follow-up finished`. The fixture allows the first request in that turn to go out before queued mail is read. [Result routing](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/agent/control/completion.rs#L93-L126) · [Request assertion](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/subagent_notifications.rs#L3290-L3334) |

This walkthrough follows the fixture’s `live` case. The test enables v2 explicitly and uses scripted model responses. In the `live` case, the worker assertion leaves the exact message payload and the worker request’s `parent_turn_id` unchecked. The `reloaded_sleep` case checks the parent turn ID on a separate wake request. [Case-specific assertions](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/subagent_notifications.rs#L3183-L3249) The [fixture index](../../source-map/#run-the-upstream-fixtures) gives the command filter. [Fixture setup](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/subagent_notifications.rs#L2978-L3008)

### Can a worker start a new task on the root?

The two v2 tools treat `/root` differently. In the `send_message` handler test, the captured communication names the child as author and the root as recipient, with `trigger_turn` set to false. In the `followup_task` test, the same target produces an error and the root receives neither communication nor an interrupt. These assertions check which operations the handler submits. To check when the root sees queued content, inspect its later provider request in the peer fixture above. [Queued message](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/tools/handlers/multi_agents_tests.rs#L1362-L1387) · [Rejected follow-up](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/tools/handlers/multi_agents_tests.rs#L1436-L1468)

## Reconstruct the route

Use three separate rows in your notes. The path below is a simplified view of the v2 peer fixture. The second and third rows describe different observations of completion.

<ol class="exchange not-content" aria-label="Route of the v2 peer follow-up">
  <li><span>Requester → Worker</span><div><strong>Task</strong>The sibling asks the worker to do follow-up work. The worker has its own turn ID.</div></li>
  <li><span>Core → Requester</span><div><strong>Activity</strong>A completion event belongs to the requester’s original turn. Its activity ID refers to the worker’s turn.</div></li>
  <li><span>Worker → Root</span><div><strong>Result</strong>A later provider request from the root includes the worker’s message and its text.</div></li>
</ol>

The requester’s immediate [tool output is an empty string](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/subagent_notifications.rs#L3171-L3181). Reading only that output would miss the subsequent result. The root matcher is stronger than a text search. It requires that **one** `agent_message` item has the worker as author, the root as recipient and the expected text. [Same-item assertion](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/tests/suite/subagent_notifications.rs#L3325-L3334)

## Write a handoff someone can verify

For the CSV task, split the work only if there is an independent question. One reviewer could check the numeric rule while another inspects the [v2 input](/awesome-codex/labs/scores/scores-v2.csv). Give each a specific dataset version and forbid overlapping edits. A teaching example of the data reviewer’s return is below.

```json
{
  "input": "scores-v2.csv",
  "rule": "0 <= score <= 1",
  "excluded_ids": ["r2"],
  "valid_count": 2,
  "valid_sum": "1.20",
  "evidence": "data rows 1 and 3 contain 0.80 and 0.40"
}
```

This is an example work product, separate from the Codex wire format. The parent can check the version, inspect the cited rows and divide the sum by the count. If a reviewer used v1, ask for a check on v2 before combining the reports. A completion notification alone has no such guarantee. Try the [final investigation](../#final-exercise) with a plausible report that cites the right filename.

## Research question

**Does a structured handoff improve the parent's use of delegated evidence?** Give a child a versioned dataset to inspect. Supply the same finding to the parent as prose or as fields for dataset version, result, and evidence location. Keep the model and task fixed, then check whether the parent's conclusion uses the correct version and cites the supporting evidence.

## Check your understanding

1. What is available as soon as the spawn call returns?
2. Why does the v1 fixture poll the rollout before it sends the second user message?
3. In the v2 peer follow-up, which thread receives the completion event, and which thread later sees the result in a model request?

<details>
<summary>Compare your answers</summary>

1. The parent receives a child thread ID and possibly a nickname. A result may arrive later.
2. Waiting for the rollout marker isolates delivery in the follow-up from a race with the child finishing.
3. The requester’s initiating turn receives the activity event. The root, as the worker’s parent, receives the worker’s message in a later request. A missing message in the first request alone would be inconclusive.

</details>

Return to the [course overview](../) or design a handoff experiment in the [Research Lab](../../research/).
