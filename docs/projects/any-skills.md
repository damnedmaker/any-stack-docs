# any-skills

One place for the skills your agents load: instructions you write once, version and publish.

## Start here

- Quick start: [write and publish a skill on a laptop](https://github.com/szymonrychu/any-skills/blob/main/docs/quickstart/local-cli.md)
- Deploy: [one container](https://github.com/szymonrychu/any-skills/blob/main/docs/quickstart/service.md), [Kubernetes](https://github.com/szymonrychu/any-skills/blob/main/docs/running/kubernetes.md)
- Upgrade and move data: [migration](https://github.com/szymonrychu/any-skills/blob/main/docs/guides/migration.md)
- Tenants: [OIDC and tenants](https://github.com/szymonrychu/any-skills/blob/main/docs/guides/oidc-and-tenants.md)

## What it does

A skill is what Claude Code and other agents know as a `SKILL.md`: a description, instructions and
optional files. any-skills keeps them in SQLite or Postgres, versions them and serves the published
version to an agent over MCP when it asks. It is one binary with a command line, MCP, an HTTP API
and a web UI, and it can import skills from public GitHub repositories.

## For whom

People and teams whose agents should work from the same, published instructions.

## When not to use it

- Your skills are fine as files in each repository.
- You need access control and have no OIDC provider.

It is at version 0.x.

## Read more

- [any-skills on GitHub](https://github.com/szymonrychu/any-skills)
- [Documentation](https://github.com/szymonrychu/any-skills/blob/main/docs/README.md)
- [Concepts](https://github.com/szymonrychu/any-skills/blob/main/docs/concepts.md)

On this site: [multitenancy](../multitenancy.md).
