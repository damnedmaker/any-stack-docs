# The any projects

Agents that plan, ask and remember.

Your coding agent writes its plan down, asks you the open questions and finds what was decided before. Both first steps below run on a laptop, with no cluster and no login.

This is not for you yet if you need an API that will not change: all of this is young, and the session operator is experimental.

## First step: let your agent find what you wrote

[any-rag](projects/any-rag.md) searches your Markdown notes, specs and decisions, and cites the lines it used.

[Index and search one folder](https://github.com/damnedmaker/any-rag/blob/main/docs/quickstart/local-cli.md), then [give it to your agent](https://github.com/damnedmaker/any-rag/blob/main/docs/quickstart/mcp-stdio.md).

| Need | Required or optional |
|---|---|
| The `any-rag` binary or its container image | Required |
| The built-in embedding model, about 90 MB, downloaded once (the image has it) | Required for the quick start |
| A checkout of the repository, for its example notes and config | Required for the quick start |
| PostgreSQL with pgvector | Optional: instead of SQLite, for several replicas |
| An OIDC provider (a login server) | Optional on a laptop; needed for access control |
| An agent that speaks MCP | Optional: the command line works without one |

## Step two: plans, questions and approval

With [any-sdd](projects/any-sdd.md) each piece of work is a spec: a plan written as cards, questions with options, an approval, tasks and a retro. A spec cannot be approved while a question is open.

[Write one spec](https://github.com/damnedmaker/any-sdd/blob/main/docs/quickstart/1-first-spec.md). Without a login there is no access control, so any-sdd cannot tell your approval from your agent's.

| Need | Required or optional |
|---|---|
| The `any-sdd` binary or its container image | Required. SQLite is built in |
| PostgreSQL | Optional: instead of SQLite, for several replicas |
| An OIDC provider | Optional for local use; needed to serve beyond loopback |
| any-rag | Optional: any-sdd pushes specs to it, so agents can search them |
| An agent that speaks MCP | Optional: the command line and web UI work without one |

[Open a read-only copy of the review page](https://anystack.damnedmaker.com/demo/index.html)

## More: agents on your cluster, secrets and skills

[Four more projects](projects/_index.md): the session operator runs agents on your own Kubernetes and is the advanced step. The other three are installed separately: the Matrix connector needs the operator, any-secrets and any-skills also work alone.

Keeping credentials away from an agent has limits: read the [security model](security.md) before you rely on it.

## Topics

- [Decision trees](https://github.com/damnedmaker/any-sdd/blob/main/docs/learn/decision-trees.md): how an agent asks its questions
- [The way of working](https://github.com/damnedmaker/any-sdd/blob/main/docs/learn/way-of-working.md): from spec to retro
- [Agents and secrets](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/secrets.md): where a credential is, and where that ends
- [How any-secrets works](https://github.com/damnedmaker/any-secrets/blob/main/docs/how-it-works.md)
- [A bridged messenger](https://github.com/damnedmaker/any-agents-matrix-connector/blob/main/docs/guides/5-bridged-messenger.md): other messengers through Matrix

## Read on

- [Architecture](architecture.md): how the parts fit, what each stores and needs
- [A change from idea to merge](walkthrough.md): one walk through all parts
- [Security model](security.md): what is stopped and what is not
- [Multitenancy](multitenancy.md): several teams on one install, and where that ends
- [Start small, go big](adoption.md)
- [Versions tested together](versions.md)
- [Try it on minikube](trial.md): one machine, no access control
- [Examples](examples/_index.md): manifests to start from
- [Comparisons](compare/_index.md): [kagent](compare/kagent.md), [other RAG tools](compare/rag.md), [spec-driven development](compare/spec-driven.md)
