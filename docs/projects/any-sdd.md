# any-sdd

The plan, the open questions and the progress of your coding agent's work, written down where you
can answer and approve them.

## Start here

- Quick start: [one spec with one card](https://github.com/damnedmaker/any-sdd/blob/main/docs/quickstart/1-first-spec.md)
- Deploy: [one container](https://github.com/damnedmaker/any-sdd/blob/main/docs/quickstart/service.md), [Kubernetes](https://github.com/damnedmaker/any-sdd/blob/main/docs/running/kubernetes.md)
- Upgrade and move data: [migration](https://github.com/damnedmaker/any-sdd/blob/main/docs/guides/migration.md)
- Tenants: [OIDC and tenants](https://github.com/damnedmaker/any-sdd/blob/main/docs/guides/oidc-and-tenants.md)

## What it does

Agents plan in a chat window, then the reasons are gone. In any-sdd each piece of work is a spec:
a plan, questions with options, an approval, tasks and a retro, in one database that you and your
agents reach over a command line, MCP, HTTP and a web UI. A spec is written as a tree of cards,
one thought per card.

any-sdd has no search of its own, but can
[push its specs to any-rag](https://github.com/damnedmaker/any-sdd/blob/main/docs/guides/rag.md),
where agents search them next to other documents.

A question can have follow-ups that unlock only when their option is picked. A spec cannot be
approved while a question is open.

![Web UI review page of a demo spec: one answered question, an open follow-up with its options and a recommended one, and a locked follow-up below it](https://raw.githubusercontent.com/damnedmaker/any-sdd/d15ea6bc798fa26d629bf8865955c587a3fd7757/docs/images/web-review.png)

After approval the work is cut into tasks with dependencies, so progress and blockers are visible.

![Web UI: task graph of an invented demo spec, tasks with dependencies, some of them blocked](https://raw.githubusercontent.com/damnedmaker/any-sdd/b46502646f1d3abdb82ebc4647296fac14276a87/docs/images/web-task-graph.png)

![Web UI board of a demo web shop: specs as cards in one column per status](https://raw.githubusercontent.com/damnedmaker/any-sdd/d15ea6bc798fa26d629bf8865955c587a3fd7757/docs/images/web-board.png)

## For whom

People who let agents do the work and want to decide on the design first, and to see later why it
was done that way. It runs as a SQLite file on a laptop, or on Postgres with OIDC logins for a
team.

## When not to use it

- You want specs as files in your repository, reviewed with the code.
- You want a tool that comes up with the questions itself: any-sdd stores them, an agent or a
  person asks.
- You need text search and will not run [any-rag](any-rag.md) next to it.
- You need access control and have no OIDC provider.

It is at version 0.x: upgrades may change commands, tools and layout.

## Read more

- [any-sdd on GitHub](https://github.com/damnedmaker/any-sdd)
- [Documentation](https://github.com/damnedmaker/any-sdd/blob/main/docs/README.md)
- [Limits](https://github.com/damnedmaker/any-sdd/blob/main/docs/limits.md)

On this site: [spec-driven tools compared](../compare/spec-driven.md),
[architecture](../architecture.md), [security model](../security.md).
