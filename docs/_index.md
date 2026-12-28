# The any projects

Run coding agents on your own Kubernetes: they plan in the open, remember what was decided, and work without seeing your credentials.

They are separate projects. any-rag, any-sdd, any-skills, any-secrets and the session operator work alone; the Matrix connector needs the operator. any-rag, any-sdd and any-skills also run on a laptop with no cluster.

This is not for you yet if you need an API that will not change: all of this is young, and the session operator is alpha. "Without seeing your credentials" has limits too: read the [security model](security.md) before you rely on it.

## The map

| Project | The problem it takes on | Needs a cluster |
|---|---|---|
| [any-rag](projects/any-rag.md) | What was decided sits in files an agent does not read, or reads whole | No |
| [any-sdd](projects/any-sdd.md) | Agents plan in a chat window, then the reasons are gone | No |
| [Session operator](projects/session-operator.md) | Each agent run needs a place to work, a way to reach it and tokens to use | Yes, with Cilium |
| [Matrix connector](projects/matrix-connector.md) | The agent runs on a cluster, not where people talk | Yes, with the session operator |
| [any-secrets](projects/any-secrets.md) | An agent that writes a password reads it into its transcript | No to try it; a deployment runs on a cluster |
| [any-skills](projects/any-skills.md) | Each agent keeps its own copy of the instructions it works from | No |

## Which one to start with

| You want | Start with |
|---|---|
| Your agent to find what you wrote down | any-rag |
| Your agents to load the same skills | any-skills |
| To answer an agent's questions and approve its plan before it builds | any-sdd |
| Claude Code sessions on your cluster, started by messages, webhooks or schedules | Session operator |
| To talk to those sessions from a chat room | Matrix connector, after the operator |
| Passwords in encrypted files without the agent reading them | any-secrets |

[Start small, go big](adoption.md) shows how to grow from one of these to the whole set. The pages of any-rag, any-sdd, any-secrets and any-skills lead to their quick start, deployment, migration and tenant guides.

## Topics

- [Decision trees](https://github.com/szymonrychu/any-sdd/blob/main/docs/learn/decision-trees.md): how an agent asks its questions
- [The way of working](https://github.com/szymonrychu/any-sdd/blob/main/docs/learn/way-of-working.md): from spec to retro
- [Agents and secrets](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/secrets.md): where a credential is, and where that ends
- [How any-secrets works](https://github.com/szymonrychu/any-secrets/blob/main/docs/how-it-works.md)
- [A bridged messenger](https://github.com/szymonrychu/any-agents-matrix-connector/blob/main/docs/guides/5-bridged-messenger.md): other messengers through Matrix

## Read on

- [Architecture](architecture.md): how the parts fit, what each stores and needs
- [A change from idea to merge](walkthrough.md): one walk through all parts
- [Security model](security.md): what is stopped and what is not
- [Multitenancy](multitenancy.md): several teams on one install, and where that ends
- [Start small, go big](adoption.md)
- [Examples](examples/_index.md): manifests to start from
- [Comparisons](compare/_index.md): [kagent](compare/kagent.md), [other RAG tools](compare/rag.md), [spec-driven development](compare/spec-driven.md)
