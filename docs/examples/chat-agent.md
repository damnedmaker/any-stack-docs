# A chat agent in a Matrix room

A room with you and a bot. Every message you write there goes to an agent, and it answers in the room. No name or mention is needed.

These manifests were not run end to end. CI only checks them against the CRD schemas, as said on the [examples page](_index.md).

## Before you apply

- The session operator is installed, with a `sessions` namespace and the Secret `claude-login` in it: its [install guide](https://github.com/damnedmaker/any-agents-session-operator/blob/v0.21.0/docs/install.md). Its chart value `serviceNamespaces` lists `matrix`; with `networkPolicy.enabled`, `networkPolicy.apiIngressFrom` also admits the connector's pods.
- The connector is installed in the namespace `matrix`, and the Secrets `matrix-bot` and `matrix-tools` exist: [step 1 of its guide](https://github.com/damnedmaker/any-agents-matrix-connector/blob/v0.7.1/docs/guides/1-first-answer.md) has the chart values and the commands. Take the chart version 0.7.1 to match the schemas used here. The chart value `secrets` must name `matrix-bot` and `chat-token`; the operator makes `chat-token` for the pool `chat`.
- The room has encryption off and the bot is invited.

## The manifests

Change the homeserver, the two user ids and the room id. If you already have the `AgentAuth` named `claude` from the operator's quickstart, the first object is the same one.

```yaml
apiVersion: any-agents.io/v1alpha1
kind: AgentAuth
metadata: {name: claude, namespace: sessions}
spec:
  subscription:
    secretKeyRef: {name: claude-login, key: token}
---
apiVersion: any-agents.io/v1alpha1
kind: AgentMatrixConnector
metadata: {name: chat, namespace: sessions}
spec:
  homeserverURL: https://matrix.example.com
  userID: "@bot:example.com"
  accessTokenSecretRef: {name: matrix-bot, key: token}
  owners: ["@alice:example.com"]
---
apiVersion: any-agents.io/v1alpha1
kind: AgentMatrixRoom
metadata: {name: direct, namespace: sessions}
spec:
  connectorRef: chat
  roomID: "!abc:example.com"
  poolRef: chat
  trigger: All
  allowedSenders: ["@alice:example.com"]
---
apiVersion: any-agents.io/v1alpha1
kind: AgentMcpServer
metadata: {name: matrix, namespace: sessions}
spec:
  url: http://any-agents-matrix-connector.matrix.svc.cluster.local:8080/mcp
  auth:
    token:
      secretRef: {name: matrix-tools, key: token}
  sessionHeaders: true
---
apiVersion: any-agents.io/v1alpha1
kind: Agent
metadata: {name: chat, namespace: sessions}
spec:
  authRef: claude
  harness:
    image: ghcr.io/szymonrychu/any-agents-session-wrapper:0.21.0
  mcpServerRefs: [{name: matrix}]
---
apiVersion: any-agents.io/v1alpha1
kind: SessionPool
metadata: {name: chat, namespace: sessions}
spec:
  agentRef: chat
  maxSessions: 1
```

## What it shows

- `trigger: All` passes on every message of an allowed sender. It is also the default.
- The room has one session while that session lives. A later, new session remembers only what is in the room.
- The agent answers only through the connector's tools; its normal reply reaches nobody. `sessionHeaders: true` tells the connector which session calls, and without it no tool works.
- A message of a user in `owners` is marked as from an owner in the built-in prompt.
- Slash, `@` and `!` commands are off unless the room turns them on.

## What it does not enforce

- `allowedSenders` limits whose messages reach the agent. It does not hide the room or the answers from its other members.
- The owner mark is text in a prompt, not a permission: it does not limit what the agent can do.
- The connector takes the sender's user id from the homeserver. Whoever controls that account or the homeserver is heard.
- Encrypted rooms are not supported, so the homeserver can read the messages.
- The history of a run can be read with an admin token or a token of its pool: see the [security model](../security.md#person-to-agent).
- `maxSessions: 1` is enough for one room only.
- The command filters are partial: with `@` commands off a bare name such as `@Makefile` is still attached, and with `!` commands off `!` is not checked: see the connector's [limits](https://github.com/damnedmaker/any-agents-matrix-connector/blob/v0.7.1/docs/limits.md#what-protects-you-and-what-does-not).

## Next

Sending files also needs an egress rule for the Agent. It is in the connector's [shipped example](https://github.com/damnedmaker/any-agents-matrix-connector/blob/v0.7.1/docs/examples/messenger.yaml), together with the fields for a bridged messenger. Its [guides](https://github.com/damnedmaker/any-agents-matrix-connector/blob/v0.7.1/docs/README.md) go on from one room, and its [limits](https://github.com/damnedmaker/any-agents-matrix-connector/blob/v0.7.1/docs/limits.md) are worth reading before anyone else joins.
