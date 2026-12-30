# any-stack-docs

Run coding agents on your own Kubernetes: they plan in the open, remember what was decided, and work without seeing your credentials.

This repository holds the pages about the any projects as a family. It is for architects and DevOps engineers who want to know how the parts fit, what the trust model is and where it ends. The code and the full settings are in each project's repository; here are only the pages, example manifests and the scripts that check them. All projects are young and the session operator is experimental, so this is not for you if you need an API that will not change. Credential isolation has [limits](docs/security.md).

## Pages

- [Overview](docs/_index.md): the two first steps, any-rag and any-sdd
- [More projects](docs/projects/_index.md): the other four and what each needs
- [Architecture](docs/architecture.md): diagram, storage, needs
- [A change from idea to merge](docs/walkthrough.md)
- [Security model](docs/security.md)
- [Start small, go big](docs/adoption.md)
- [Versions tested together](docs/versions.md)
- [Try it on minikube](docs/trial.md)
- [Examples](docs/examples/_index.md): [chat agent](docs/examples/chat-agent.md), [MCP tools](docs/examples/mcp-tools.md), [GitHub developer pool](docs/examples/github-developer-pool.md), [Grafana alerts](docs/examples/grafana-alerts.md), [dreaming pool](docs/examples/dreaming-pool.md), [approval starts work](docs/examples/approval-starts-work.md), [several steps](docs/examples/several-steps.md)
- [Comparisons](docs/compare/_index.md): [kagent](docs/compare/kagent.md), [RAG](docs/compare/rag.md), [spec-driven development](docs/compare/spec-driven.md)

## The projects

- [any-rag](https://github.com/damnedmaker/any-rag): shared document search for agents ([page](docs/projects/any-rag.md))
- [any-sdd](https://github.com/damnedmaker/any-sdd): specs, questions and approvals for agent work ([page](docs/projects/any-sdd.md))
- [any-agents-session-operator](https://github.com/damnedmaker/any-agents-session-operator): Claude Code sessions as Kubernetes objects ([page](docs/projects/session-operator.md))
- [any-agents-matrix-connector](https://github.com/damnedmaker/any-agents-matrix-connector): talk to those sessions from a Matrix room ([page](docs/projects/matrix-connector.md))
- [any-secrets](https://github.com/damnedmaker/any-secrets): agents put passwords into encrypted files without seeing them ([page](docs/projects/any-secrets.md))
- [any-skills](https://github.com/damnedmaker/any-skills): serves skills to agents over MCP ([page](docs/projects/any-skills.md))

## License

Apache-2.0, see [LICENSE](LICENSE).
