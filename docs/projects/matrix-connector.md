# Matrix connector

Talk to your coding agents from a chat room.

## What it does

An agent session on a cluster is reached through an HTTP API, not where people talk. The
[any-agents-matrix-connector](https://github.com/szymonrychu/any-agents-matrix-connector) turns a Matrix room into the way in:
a message in the room becomes a message for a session pool of the
[session operator](session-operator.md), and the agent answers in that room with a tool.

Each room has one session while it lives. You set who is heard, whose words are marked as an
owner's and what a message may trigger. A chat of a Matrix bridge is a room like any other.

It is one process with no database: the messages and its place in them are in Matrix, the queue is
in the operator, and the settings are Kubernetes custom resources.

![Terminal: the connector and the room, both accepted](https://raw.githubusercontent.com/szymonrychu/any-agents-matrix-connector/92263086a82c18fcbf30291de4413e5734b2716a/docs/images/step-1-objects.svg)

```text
$ kubectl -n sessions get amc,amr
NAME                                      ACCEPTED   CONNECTED   AGE
agentmatrixconnector.any-agents.io/chat   True       True        0s

NAME                                  ACCEPTED   POOL   AGE
agentmatrixroom.any-agents.io/first   True       chat   0s
```

![Terminal: the connector's counters after messages: some posted to the agent, some ignored, one reply sent](https://raw.githubusercontent.com/szymonrychu/any-agents-matrix-connector/92263086a82c18fcbf30291de4413e5734b2716a/docs/images/step-2-counters.svg)

```text
$ curl -s localhost:9090/metrics | grep -E '^amc_(inbound|sends)_total'
amc_inbound_total{connector="sessions/chat",result="ignored"} 2
amc_inbound_total{connector="sessions/chat",result="posted"} 1
amc_sends_total{result="ok",tool="matrix_send"} 1
```

## For whom

People who already run agents with the session operator and use Matrix, or a messenger that has a
Matrix bridge.

## When not to use it

- Your rooms are encrypted: encrypted rooms are not supported.
- Your messenger has no Matrix bridge: the connector speaks only Matrix.
- You need an agent to remember a conversation after its session ended: it can only read the room
  again.
- You do not run agents with the session operator.

Without a list of allowed senders, everyone in the room talks to the agent. It runs as one copy,
and it is at version 0.x: upgrades may change objects and settings.

## Read more

- [any-agents-matrix-connector on GitHub](https://github.com/szymonrychu/any-agents-matrix-connector)
- [Documentation](https://github.com/szymonrychu/any-agents-matrix-connector/blob/main/docs/README.md)
- [Limits](https://github.com/szymonrychu/any-agents-matrix-connector/blob/main/docs/limits.md)

On this site: [architecture](../architecture.md), [security model](../security.md).
