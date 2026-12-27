# Adoption paths

Three ways in, smallest first. Each one is useful where you stop, and the links lead to the project's own steps.

## Only memory

Your agent searches the Markdown you already wrote. You need one binary and your notes; no cluster and no login.

1. [Index and search one folder](https://github.com/szymonrychu/any-rag/blob/main/docs/quickstart/local-cli.md).
2. [Let an agent use it over MCP](https://github.com/szymonrychu/any-rag/blob/main/docs/quickstart/mcp-stdio.md).

Know before you start: any-rag reads Markdown only, and without a login every caller is one local user ([limits](https://github.com/szymonrychu/any-rag/blob/main/docs/limits.md)).

Later, run it [as a service](https://github.com/szymonrychu/any-rag/blob/main/docs/quickstart/service.md) and [keep your laptop and the server in step](https://github.com/szymonrychu/any-rag/blob/main/docs/guides/sync.md).

## Memory and specs on a laptop

Your agent also plans in a place where you can answer its questions and approve.

1. Do the steps of "Only memory".
2. [Write one spec](https://github.com/szymonrychu/any-sdd/blob/main/docs/quickstart/1-first-spec.md), then follow the path up to [an agent over MCP](https://github.com/szymonrychu/any-sdd/blob/main/docs/quickstart/mcp-stdio.md).
3. To search your specs, run both services side by side and [push specs to any-rag](https://github.com/szymonrychu/any-sdd/blob/main/docs/guides/rag.md). The [example with any-rag](https://github.com/szymonrychu/any-sdd/tree/main/examples/with-any-rag) is a compose file that keeps both on loopback without logins.

Know before you start: without a login there is no access control, so any-sdd cannot tell your approval from your agent's ([any-sdd limits](https://github.com/szymonrychu/any-sdd/blob/main/docs/limits.md)).

A local database and a later server of any-sdd do not merge.

## The whole set on Kubernetes

Agents run on your cluster and you talk to them from a chat room.

You need a cluster with Cilium, PostgreSQL (with pgvector for any-rag), an S3 bucket, an OIDC provider, TLS, and a Matrix account for the bot; any-secrets also needs a master key and a PGP public key. The session operator is alpha.

Add one part at a time and check it before the next:

1. **Session operator:** [install and ask one question](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/install.md), then follow its [path](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/README.md).
2. **any-rag:** [Kubernetes](https://github.com/szymonrychu/any-rag/blob/main/docs/running/kubernetes.md), then link it to an agent as an [MCP server](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/mcp.md).
3. **any-sdd:** [Kubernetes](https://github.com/szymonrychu/any-sdd/blob/main/docs/running/kubernetes.md), [logins](https://github.com/szymonrychu/any-sdd/blob/main/docs/guides/oidc-and-tenants.md), and the [push to any-rag](https://github.com/szymonrychu/any-sdd/blob/main/docs/guides/rag.md).
4. **any-secrets:** [run it for real](https://github.com/szymonrychu/any-secrets/blob/main/docs/quickstart/4-run-for-real.md). Read first [what it does not protect against](https://github.com/szymonrychu/any-secrets/blob/main/docs/how-it-works.md#what-it-does-not-protect-against).
5. **Matrix connector:** [one room, one agent, a first answer](https://github.com/szymonrychu/any-agents-matrix-connector/blob/main/docs/guides/1-first-answer.md).
6. **any-skills**, if you want it: it serves skills to agents over MCP ([repository](https://github.com/szymonrychu/any-skills)).
7. **Before others use it:** go through the [hardening checklist](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/hardening.md) and the [security model](security.md).

To remove a part, take its MCP server out of the agents first, then uninstall its release. Read each project's notes on data before you delete a database.

[A change from idea to merge](walkthrough.md) shows the whole set at work.

Next: [comparisons](compare/_index.md).
