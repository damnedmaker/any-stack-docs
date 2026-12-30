# Start small, go big

Four steps, smallest first: a laptop with memory, then specs, then a shared service, then the whole set with agents on a cluster. Each one is useful where you stop, and the links lead to the project's own steps.

## Only memory

Your agent searches the Markdown you already wrote. You need one binary and your notes; no cluster and no login.

1. [Index and search one folder](https://github.com/damnedmaker/any-rag/blob/main/docs/quickstart/local-cli.md).
2. [Let an agent use it over MCP](https://github.com/damnedmaker/any-rag/blob/main/docs/quickstart/mcp-stdio.md).

Know before you start: any-rag reads Markdown only, and without a login every caller is one local user ([limits](https://github.com/damnedmaker/any-rag/blob/main/docs/limits.md)).

## Memory and specs on a laptop

Your agent also plans in a place where you can answer its questions and approve.

1. Do the steps of "Only memory".
2. [Write one spec](https://github.com/damnedmaker/any-sdd/blob/main/docs/quickstart/1-first-spec.md), then follow the path up to [an agent over MCP](https://github.com/damnedmaker/any-sdd/blob/main/docs/quickstart/mcp-stdio.md).
3. To search your specs, run both services side by side and [push specs to any-rag](https://github.com/damnedmaker/any-sdd/blob/main/docs/guides/rag.md). The [example with any-rag](https://github.com/damnedmaker/any-sdd/tree/main/examples/with-any-rag) is a compose file that keeps both on loopback without logins.

Know before you start: without a login there is no access control, so any-sdd cannot tell your approval from your agent's ([any-sdd limits](https://github.com/damnedmaker/any-sdd/blob/main/docs/limits.md)).

Skills can start on the laptop too: [write one and publish it](https://github.com/damnedmaker/any-skills/blob/main/docs/quickstart/local-cli.md) with any-skills.

To see the memory servers and the session operator on one machine, without a cluster of your own, [try them on minikube](trial.md).

## A shared service

Several people and their agents reach one server each of any-rag, any-sdd or any-skills, with no agents on a cluster yet. Start with the service quick start, then add what sharing needs.

| Server | One container | On Kubernetes | Logins and tenants |
|---|---|---|---|
| any-rag | [service](https://github.com/damnedmaker/any-rag/blob/main/docs/quickstart/service.md) | [chart](https://github.com/damnedmaker/any-rag/blob/main/docs/running/kubernetes.md) | [OIDC](https://github.com/damnedmaker/any-rag/blob/main/docs/guides/oidc-and-access.md), [tenants](https://github.com/damnedmaker/any-rag/blob/main/docs/guides/multitenancy.md) |
| any-sdd | [service](https://github.com/damnedmaker/any-sdd/blob/main/docs/quickstart/service.md) | [chart](https://github.com/damnedmaker/any-sdd/blob/main/docs/running/kubernetes.md) | [OIDC](https://github.com/damnedmaker/any-sdd/blob/main/docs/guides/oidc-and-tenants.md) |
| any-skills | [service](https://github.com/damnedmaker/any-skills/blob/main/docs/quickstart/service.md) | [chart](https://github.com/damnedmaker/any-skills/blob/main/docs/running/kubernetes.md) | [OIDC](https://github.com/damnedmaker/any-skills/blob/main/docs/guides/oidc-and-tenants.md) |

- **Logins:** without OIDC there is no access control. Set it up before others reach the server.
- **Database:** SQLite fits one replica. For several, use Postgres (with pgvector for any-rag).
- **More replicas:** the charts of these three take a replica count with Postgres. any-rag can also run [web and worker processes apart](https://github.com/damnedmaker/any-rag/blob/main/docs/guides/operations.md).
- **any-secrets:** it needs an OIDC issuer from the start and its chart [runs one replica](https://github.com/damnedmaker/any-secrets/blob/main/charts/any-secrets/templates/deployment.yaml), on Postgres or SQLite.
- **Several teams:** see [multitenancy](multitenancy.md), and pick tenant names before you write data.

## What moves from a laptop to a shared service

| Server | What can move | What does not | Project guide |
|---|---|---|---|
| any-rag | documents with their meta and links, merged with `push`; or the whole database, into a new instance | with `push`: jobs and history | [migration](https://github.com/damnedmaker/any-rag/blob/main/docs/guides/migration.md), [sync](https://github.com/damnedmaker/any-rag/blob/main/docs/guides/sync.md) |
| any-sdd | the whole database, by export and import | two databases do not merge | [migration](https://github.com/damnedmaker/any-sdd/blob/main/docs/guides/migration.md) |
| any-skills | the whole database, or published skills one by one | one by one: drafts, versions and history | [migration](https://github.com/damnedmaker/any-skills/blob/main/docs/guides/migration.md) |
| any-secrets | declared values, declared again; a SQLite file, with its master key and tenant names, to a SQLite deployment | SQLite to Postgres; two databases do not merge | [migration](https://github.com/damnedmaker/any-secrets/blob/main/docs/guides/migration.md) |

For any-rag, any-sdd and any-skills, import refuses a target that holds data, unless you pass `--replace`, which wipes every tenant in it. The same guides cover upgrades to a newer version. For releases that ran side by side, see [versions tested together](versions.md).

## The whole set on Kubernetes

Agents run on your cluster and you talk to them from a chat room. Servers you already share keep their data: skip their install and link them to the agents as MCP servers.

You need a cluster with Cilium, PostgreSQL (with pgvector for any-rag), an S3 bucket, an OIDC provider, TLS, and a Matrix account for the bot; any-secrets also needs a master key and a PGP public key. The session operator is experimental.

Add one part at a time and check it before the next:

1. **Session operator:** [install and ask one question](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/install.md), then follow its [path](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/README.md).
2. **any-rag:** [Kubernetes](https://github.com/damnedmaker/any-rag/blob/main/docs/running/kubernetes.md), then link it to an agent as an [MCP server](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/mcp.md).
3. **any-sdd:** [Kubernetes](https://github.com/damnedmaker/any-sdd/blob/main/docs/running/kubernetes.md), [logins](https://github.com/damnedmaker/any-sdd/blob/main/docs/guides/oidc-and-tenants.md), and the [push to any-rag](https://github.com/damnedmaker/any-sdd/blob/main/docs/guides/rag.md).
4. **any-secrets:** [run it for real](https://github.com/damnedmaker/any-secrets/blob/main/docs/quickstart/4-run-for-real.md). Read first [what it does not protect against](https://github.com/damnedmaker/any-secrets/blob/main/docs/how-it-works.md#what-it-does-not-protect-against).
5. **Matrix connector:** [one room, one agent, a first answer](https://github.com/damnedmaker/any-agents-matrix-connector/blob/main/docs/guides/1-first-answer.md).
6. **any-skills**, if you want it: [Kubernetes](https://github.com/damnedmaker/any-skills/blob/main/docs/running/kubernetes.md), then [connect the agents](https://github.com/damnedmaker/any-skills/blob/main/docs/guides/agents.md).
7. **Before others use it:** go through the [hardening checklist](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/hardening.md) and the [security model](security.md).

To remove a part, take its MCP server out of the agents first, then uninstall its release. Read each project's notes on data before you delete a database.

[A change from idea to merge](walkthrough.md) shows the whole set at work, and the [examples](examples/_index.md) are manifests to start from.

Next: [comparisons](compare/_index.md).
