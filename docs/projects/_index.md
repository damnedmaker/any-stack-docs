# More projects

The session operator is the advanced step: it runs your agents on your own Kubernetes, so that they work without seeing your credentials, within the limits of the [security model](../security.md). any-secrets, any-skills and the Matrix connector add to it. any-secrets and any-skills work alone; the connector needs the operator.

| You want | Start with |
|---|---|
| Claude Code sessions on your cluster, started by messages, webhooks or schedules | [Session operator](session-operator.md) |
| To talk to those sessions from a chat room | [Matrix connector](matrix-connector.md), after the operator |
| Passwords in encrypted files without the agent reading them | [any-secrets](any-secrets.md) |
| Your agents to load the same skills | [any-skills](any-skills.md) |

## Session operator

Each agent run needs a place to work, a way to reach it and tokens to use. It is experimental.

| Need | Required or optional |
|---|---|
| Kubernetes with Cilium | Required |
| PostgreSQL and an S3 bucket | Required |
| A Claude login: a Claude Code token, an Anthropic API key or your own endpoint | Required |
| gVisor | Optional: off by default |

[Install and ask one question](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/install.md) lists the tools and rights the install needs.

## Matrix connector

The agent runs on a cluster, not where people talk.

| Need | Required or optional |
|---|---|
| The session operator | Required |
| A Matrix account for the bot and a room without encryption | Required |
| A Matrix bridge | Optional: only for other messengers |

## any-secrets

An agent that writes a password reads it into its transcript.

| Need | Required or optional |
|---|---|
| An OIDC issuer (a login server) | Required; the quick start runs a throwaway one |
| Secrets in SOPS YAML files | Required |
| A master key, one age key per tenant and a PGP public key | Required for a deployment |
| TLS, for an https `public_url` and `links_url` | Required for a deployment |
| A cluster | Optional: the binary and the image run without one, the chart needs it |
| PostgreSQL | Optional: instead of SQLite |

## any-skills

Each agent keeps its own copy of the instructions it works from.

| Need | Required or optional |
|---|---|
| The `any-skills` binary or its container image | Required. SQLite is built in |
| PostgreSQL | Optional: instead of SQLite |
| An OIDC provider | Optional on a laptop; needed for access control |
| A cluster | Optional |

[Start small, go big](../adoption.md) shows how to grow to the whole set.
