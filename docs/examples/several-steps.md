# Several steps without a workflow engine

The [session operator](../projects/session-operator.md) has no pipeline object. This page shows three ways to get several steps done with what it has, and what is missing. Nothing here was run end to end for this page, and nothing on it is checked by CI.

## Approval starts the work

A person approves a spec and a session starts: [approval starts the work](approval-starts-work.md). The session reads the spec's tasks and works through them.

- The order of the steps is in the tasks and their dependencies in any-sdd, and the agent follows it.
- A person is in the loop at the approval.
- If the session ends halfway, a new one starts only when a later change of the spec wakes the agent.

## Planners and reviewers in a room

A planner session starts reviewer sessions and gets their answers as messages. The operator ships it as [examples/chat.yaml](https://github.com/damnedmaker/any-agents-session-operator/blob/v0.21.0/examples/chat.yaml): a room (`AgentsChat`), a pool of reviewers, and the operator's MCP server with `session_start`. The chart values it needs are named at its top, and its image tag is older than 0.21.0. Read [chat](https://github.com/damnedmaker/any-agents-session-operator/blob/v0.21.0/docs/chat.md) before you use it.

- The planner is the engine. It decides what runs next, from the messages it gets.
- A reviewer answers only if it sends a message. The planner gets no notice when a reviewer ends without one.
- A reply is text. Nothing checks its shape.
- A planner that is idle longer than its `idleTimeout` (1h by default) ends, and a later answer of a reviewer is refused with `not_found`.
- `session_start` lets the planner start work with the rights of any pool it can name.

## An engine of your own

Your CI job, script or workflow engine holds the order and calls the operator's API for each step: [`POST /v1/messages`](https://github.com/damnedmaker/any-agents-session-operator/blob/v0.21.0/docs/api.md#messages). Each pool has its own token, in the Secret `<pool>-token`. Here `$API` is the address of the API and `$POOL_TOKEN` that token.

```sh
curl -sS -H @<(printf 'Authorization: Bearer %s\n' "$POOL_TOKEN") "$API/v1/messages" \
  -d '{"id":"release-42-test","namespace":"sessions","pool":"tester","text":"Test the branch release-42"}'
```

- The answer is 202 and does not wait for the work. `id` is yours, and a repeat stores nothing and answers `duplicate: true`.
- The result of a turn is the text of its `turn.completed` event, from `GET /v1/events`. After the session ended, read the history with `view=full`, which has the same `turn.completed` event; the default short view leaves its text out and cuts messages at 4096 bytes.
- The engine reads the text, decides whether the step passed and sends the next message.

## What is missing

- Nothing starts the next step when a session ends. A session-ended event is an idea, not a feature.
- No fan-in: nothing waits for several sessions and then starts one. The planner or your engine counts them.
- No typed result: a step returns text, with no schema and no pass or fail.
- No retry on a bad result. The operator retries runs that fail to run, not answers that are wrong.
- No deadline over a chain of steps. Your engine has to keep time.

## What these ways do not enforce

The order of the steps is kept by an agent or by your code, not by the operator. An agent can skip a step, do it twice or end early, and nothing on the operator's side notices.
