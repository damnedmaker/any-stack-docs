# Session operator

Claude Code sessions the Kubernetes way: one session is one object and one pod.

The project is [any-agents-session-operator](https://github.com/damnedmaker/any-agents-session-operator). It is not made,
endorsed or supported by Anthropic. It is experimental: the API may change without a migration path.

## What it does

Running Claude Code for events and for other people means giving each run a place to work, a way
to reach it, and tokens it can use. You send a prompt to an HTTP API, or a webhook or a schedule
makes one. The operator starts a pod for the session, and you follow its events. By default the history is kept
for 72 hours after a run ends, also when the session is gone ([how long](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/history.md#how-long)).

The operator is generic: it needs none of the other any projects. Other systems connect to its
HTTP API, which is always on and wants a token. From version 0.26.0 a caller of that API can name a
trigger kind for a message to a pool only if the pool lists it in `spec.triggerKinds`; a pool
without the list accepts none, and the operator's own kinds are never accepted. What goes further is
off until you turn it on in the chart: `webhook.enabled`, `mcpServer.enabled` and `chat.enabled`.
Which MCP servers and hosts a session reaches is what you list.

A sidecar outside the agent holds the Claude login and the tokens of your egress rules. The agent
gets placeholders at most, and the sidecar adds the real values to the requests you allowed. A
Secret that you put into the agent container yourself is readable by the agent.

![Terminal: kubectl get lists the login, the Agent and the session pool, each accepted](https://raw.githubusercontent.com/damnedmaker/any-agents-session-operator/846efe2c0b73a9efd7e98916e79dd830c09966b3/docs/images/objects.svg)

```text
$ kubectl -n sessions get agentauths,agents,sessionpools
NAME                              ACCEPTED   AGE
agentauth.any-agents.io/example   True       15s

NAME                                ACCEPTED   AGE
agent.any-agents.io/release-notes   True       15s

NAME                                      QUEUED   RUNNING   WARM   MAX   AGE
sessionpool.any-agents.io/release-notes   0        1                2     15s
```

![Terminal: kubectl get sessions lists one running session of a pool](https://raw.githubusercontent.com/damnedmaker/any-agents-session-operator/846efe2c0b73a9efd7e98916e79dd830c09966b3/docs/images/sessions.svg)

```text
$ kubectl -n sessions get sessions
NAME                       PHASE     RUN   POOL            AGE
release-notes-3lcoouoaj7   Running   1     release-notes   12s
```

## Messages to a running session

A message sent while Claude works is typed into an interactive Claude Code. Claude reads it at the
next tool boundary, inside the running turn, or right after the turn if no tool call follows. A
running turn can also be interrupted. Messages are text only. Permission prompts are switched off,
and so are plan mode and the tool Claude uses to ask questions.

## For whom

People who run Claude Code on their own Kubernetes cluster for events, schedules or other people.

## When not to use it

- Your cluster has no Cilium.
- You need an API that will not change under you.
- An agent must not reach a listed host outside the methods and paths of its rule.
- You want other agents than Claude Code, or a web interface.

The chart's own network policies and gVisor are off by default.

## Read more

- [Documentation](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/README.md)
- [Limits](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/limits.md)
- [Agents and secrets](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/secrets.md)

On this site: [compared with kagent](../compare/kagent.md), [architecture](../architecture.md),
[security model](../security.md).
