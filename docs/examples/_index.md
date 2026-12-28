# Examples

One use each, simplest first. CI checks the manifests on these pages against the CRDs of the [session operator](../projects/session-operator.md) 0.21.0 and the [Matrix connector](../projects/matrix-connector.md) 0.7.1: an unknown field or kind fails. That check does not run a manifest, does not check the CEL rules of the CRDs and does not check that a named object or Secret exists.

| Example | What you get | Needs |
|---|---|---|
| [A chat agent in a Matrix room](chat-agent.md) | You write in a room and an agent answers there | Session operator, Matrix connector, a bot account |
| [Choose what an agent may do with MCP tools](mcp-tools.md) | A server's tools allowed, denied, renamed and held to some arguments | Session operator, an MCP server |
| [A developer pool limited to chosen repositories](github-developer-pool.md) | Agents that push and open pull requests in the repositories you name | Session operator, a GitHub fine-grained token |
| [Grafana alerts that an agent looks into](grafana-alerts.md) | A firing alert starts an agent that queries Grafana | Session operator with webhooks, Grafana, a Grafana MCP server |
| [A dreaming pool that writes notes](dreaming-pool.md) | A daily agent reads ended runs and keeps notes | Session operator with its data MCP server, any-rag, an identity provider |
| [Approval starts the work](approval-starts-work.md) | You approve a spec and an agent session starts or wakes | Session operator, any-sdd with OIDC logins |
| [Several steps without a workflow engine](several-steps.md) | Three ways to chain agent work, and what is missing | Depends on the way |
