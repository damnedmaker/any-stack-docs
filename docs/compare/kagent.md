# kagent and the session operator

Checked on 2026-12-27, against version 1.1.1 of kagent. Ours is the [any-agents-session-operator](../projects/session-operator.md).

Both run AI agents on Kubernetes. [kagent](https://github.com/kagent-dev/kagent/blob/v1.1.1/README.md) is a framework for building and running many kinds of agents. Ours does one narrow thing: it runs interactive Claude Code sessions, each in its own pod.

## Who should pick which

**Pick kagent** when you need one of these:

- agents other than Claude Code, or models from several providers
- a web interface for chat and management
- a person who approves tool calls
- gVisor isolation without extra setup, or microVMs
- checkpoints and forks of a conversation
- very many sessions that are idle most of the time
- OpenTelemetry traces, or agents that call each other over an open protocol
- a project with a community and a longer history behind it

**Pick ours** when all of these are true:

- Claude Code is the only agent you want to run
- you want to see and manage each session as a Kubernetes object with one pod
- you want to send a message to Claude while it works
- your cluster has Cilium, and you can provide PostgreSQL and S3
- you accept experimental software from one maintainer

## Where kagent is ahead

| Feature | kagent 1.1.1 | Ours |
|---|---|---|
| Agents | [its own Go and Python kits, Codex, Claude, own images](https://github.com/kagent-dev/kagent/blob/v1.1.1/README.md#core-concepts) | [Claude Code only](https://github.com/damnedmaker/any-agents-session-operator/blob/main/README.md) |
| Models | [OpenAI, Azure OpenAI, Anthropic, Vertex AI, Ollama and others, depending on the harness](https://github.com/kagent-dev/kagent/blob/v1.1.1/README.md#core-concepts) | [Claude, or an own endpoint Claude Code can use](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/login.md) |
| Web interface | [chat and management, plus a command line tool](https://github.com/kagent-dev/kagent/blob/v1.1.1/README.md#architecture) | none; [HTTP API](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/api.md), kubectl, [chat through Matrix](https://github.com/damnedmaker/any-agents-matrix-connector) |
| Isolation from the node | [gVisor by default, microVM possible](https://github.com/kagent-dev/kagent/blob/v1.1.1/helm/kagent/values.yaml) | [plain container by default, gVisor by a switch](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/gvisor.md), which also [needs Kubernetes 1.35 and containerd 2.1](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/gvisor.md#what-it-needs) |
| Approval of tool calls by a person | [yes, per binding of an MCP server; the Go and Python kits, Codex and Claude all enforce it](https://github.com/kagent-dev/kagent/blob/v1.1.1/docs/architecture/human-in-the-loop.md) | [none: permission prompts are bypassed](https://github.com/damnedmaker/any-agents-session-operator/blob/main/internal/settings/settings.go) |
| Questions the agent stops to ask | [yes, built into the Go and Python kits and on by default; Codex and Claude manage their own tools](https://github.com/kagent-dev/kagent/blob/v1.1.1/docs/architecture/human-in-the-loop.md#configuring-built-in-questions) | [none: the question tool and plan mode are denied](https://github.com/damnedmaker/any-agents-session-operator/blob/main/internal/settings/settings.go) |
| Checkpoint and fork | [yes](https://github.com/kagent-dev/kagent/blob/v1.1.1/docs/architecture/persistence-checkpoints-and-forks.md) | none ([all endpoints](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/api.md#endpoints)) |
| Idle sessions | [suspended to storage between turns, no compute needed](https://github.com/kagent-dev/kagent/blob/v1.1.1/docs/architecture/agent-send-message.md#why-it-works-this-way) | [keep their pod until the idle timeout, 1 hour by default](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/reference/agent.md) |
| Traces | [OpenTelemetry, once you configure an exporter](https://github.com/kagent-dev/kagent/blob/v1.1.1/docs/architecture/telemetry.md) | [Prometheus metrics](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/operations.md#metrics) and logs only |
| Agents calling agents | [open protocol (A2A)](https://github.com/kagent-dev/kagent/blob/v1.1.1/docs/architecture/a2a-subagents.md) | [own chat between sessions, off by default](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/chat.md) |
| Maturity | [1.0 since November 2026](https://github.com/kagent-dev/kagent/releases/tag/v1.0.0), repository since January 2025 | [experimental: the API may change without a migration path](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/limits.md), repository since December 2026 |
| Community | [thousands of stars](https://github.com/kagent-dev/kagent), [CNCF project](https://github.com/kagent-dev/kagent/blob/v1.1.1/README.md) | [one maintainer](https://github.com/damnedmaker/any-agents-session-operator) |

## Where ours differs

| Point | kagent 1.1.1 | Ours |
|---|---|---|
| Sessions and pods | [Several sessions share a worker pod, each in its own sandbox inside it](https://github.com/kagent-dev/substrate/blob/v1.1.0/docs/reference/glossary.md) (since 1.0) | [Each session has its own pod](https://github.com/damnedmaker/any-agents-session-operator/blob/main/README.md) |
| What is a Kubernetes object | [Agents are; sessions](https://github.com/kagent-dev/kagent/blob/v1.1.1/docs/architecture/README.md#resource-ownership) and [schedules](https://github.com/kagent-dev/kagent/blob/v1.1.1/proto/kagent/api/v1/scheduled_runs.proto) are rows in its database | [Sessions, schedules and webhooks are too](https://github.com/damnedmaker/any-agents-session-operator/tree/main/config/crd) |
| A pod is lost | By its docs, [a worker that is shut down lets running turns finish, within a time limit](https://github.com/kagent-dev/kagent/blob/v1.1.1/docs/architecture/runtime-and-lifecycle.md). After a crash, [automatic recovery is a setting, off by default](https://github.com/kagent-dev/kagent/blob/v1.1.1/helm/kagent/values.yaml) | Only its own session is hit, and [the operator continues it by default](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/api.md#when-a-run-is-cut). The turn is cut |
| A message to a working session | [Refused while a turn runs](https://github.com/kagent-dev/kagent/blob/v1.1.1/docs/architecture/agent-send-message.md#sessions-not-accepting-work) | [Reaches Claude at the next tool boundary, inside the running turn](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/wrapper.md#messages) |

What belongs next to these rows:

- **Sessions.** In kagent 0.x all sessions of an agent [shared one deployment](https://github.com/kagent-dev/kagent/blob/v0.10.7/docs/architecture/README.md). Since 1.0 that is no longer so.
- **Objects.** kagent is an operator too. Its runtime keeps sessions out of Kubernetes on purpose, [to hold very many of them](https://github.com/agent-substrate/substrate/blob/v1.1.0/docs/concepts/architecture.md). Ours is not built for that.
- **A lost pod.** The API, the MCP gateway and the database are shared between our sessions. When one of them fails, more than one session notices.
- **Messages, ours.** If no tool call follows, Claude reads the message right after the turn. Messages are text only.
- **Messages, kagent.** Its web chat [keeps such messages in the browser](https://github.com/kagent-dev/kagent/blob/v1.1.1/ui/src/components/conversation/queuedMessageStore.ts) and sends them later, and a running turn can be cancelled. Steering a running turn ([3870](https://github.com/kagent-dev/kagent/issues/3870)) and a queue on the server ([4113](https://github.com/kagent-dev/kagent/issues/4113)) were open requests on 2026-12-27. A contributor reported working steering in a fork on 2026-12-25, so this row may change soon.

## Is ours simpler?

In one way: one session, one object, one pod, nothing in between.

Not in others. We have more kinds of objects ([10](https://github.com/damnedmaker/any-agents-session-operator/tree/main/config/crd) against [8](https://github.com/kagent-dev/kagent/tree/v1.1.1/helm/kagent-crds/templates)), and ours [needs Cilium, PostgreSQL and S3](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/install.md).

## About even

| Topic | kagent 1.1.1 | Ours |
|---|---|---|
| Credentials | [The agent holds a placeholder, a gateway puts in the real value](https://github.com/kagent-dev/kagent/blob/v1.1.1/docs/architecture/credential-injection.md) | [The same idea, with a sidecar and a gateway](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/secrets.md) |
| Egress rules | [A kind for them](https://github.com/kagent-dev/kagent/blob/v1.1.1/docs/architecture/egress-policies.md) | [A kind for them](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/egress.md) |
| Tenants, weak until configured | [The server's login mode is `insecure` by default](https://github.com/kagent-dev/kagent/blob/v1.1.1/docs/architecture/oidc-proxy-authentication.md) | [Network policies are off by default](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/limits.md#who-reaches-what) |

More about ours: [security](../security.md) and [architecture](../architecture.md).

## Corrections

We did not run the two side by side; this page rests on the sources it links to. If something is wrong or out of date, [open an issue](https://github.com/damnedmaker/any-stack-docs/issues).
