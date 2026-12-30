# any-rag

Your coding agents search the notes, specs and decisions you wrote in Markdown, and cite the lines
they used.

## Start here

- Quick start: [one folder on a laptop](https://github.com/damnedmaker/any-rag/blob/main/docs/quickstart/local-cli.md)
- Deploy: [one container](https://github.com/damnedmaker/any-rag/blob/main/docs/quickstart/service.md), [Kubernetes](https://github.com/damnedmaker/any-rag/blob/main/docs/running/kubernetes.md)
- Upgrade and move data: [migration](https://github.com/damnedmaker/any-rag/blob/main/docs/guides/migration.md)
- Tenants: [multitenancy](https://github.com/damnedmaker/any-rag/blob/main/docs/guides/multitenancy.md)

## What it does

What was decided often sits in files that an agent does not read, or reads whole. any-rag splits
Markdown into paragraphs, indexes them by meaning, keyword and the links between documents, and
returns the matching passages with path and line range.

It is one binary with a command line, an MCP (Model Context Protocol) server, an HTTP API and a
web UI. It starts as one SQLite file on a laptop and can grow into a shared service on Postgres,
with OIDC logins, read and write groups per path, and tenants.

![Web search for a refund question: the Refunds section of returns.md is the first hit, with the matching words highlighted](https://raw.githubusercontent.com/damnedmaker/any-rag/4e5ff12d2474044f2227ed07d1036701fccf7755/docs/images/search.png)

![Web UI: the graph of linked documents](https://raw.githubusercontent.com/damnedmaker/any-rag/4e5ff12d2474044f2227ed07d1036701fccf7755/docs/images/graph.png)

![Web UI: the graph of more than a hundred linked documents of any-rag itself](https://raw.githubusercontent.com/damnedmaker/any-rag/40802415c99d927cbfc9fe1d9f591f3953382866/docs/images/graph-large.png)

## For whom

People who keep what their team knows in Markdown and want agents to look it up, alone on a
laptop or together on a server.

## When not to use it

- Your documents are PDFs, scans or office files: any-rag reads Markdown only.
- You want connectors that pull from other services, or an interface that writes answers.
- You need to embed a large corpus and have no embedding API: the built-in model suits small ones.
- You need access control and have no OIDC provider.

It is at version 0.x: upgrades may change commands, tools and storage.

## Read more

- [any-rag on GitHub](https://github.com/damnedmaker/any-rag)
- [Documentation](https://github.com/damnedmaker/any-rag/blob/main/docs/README.md)
- [Limits](https://github.com/damnedmaker/any-rag/blob/main/docs/limits.md)

On this site: [any-rag compared](../compare/rag.md), [architecture](../architecture.md),
[security model](../security.md). Related: [any-sdd](any-sdd.md) can push its specs here.
