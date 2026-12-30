# any-skills

One place for the skills your agents load: instructions you write once, version and publish.

## Start here

- Quick start: [write and publish a skill on a laptop](https://github.com/damnedmaker/any-skills/blob/main/docs/quickstart/local-cli.md)
- Deploy: [one container](https://github.com/damnedmaker/any-skills/blob/main/docs/quickstart/service.md), [Kubernetes](https://github.com/damnedmaker/any-skills/blob/main/docs/running/kubernetes.md)
- Upgrade and move data: [migration](https://github.com/damnedmaker/any-skills/blob/main/docs/guides/migration.md)
- Tenants: [OIDC and tenants](https://github.com/damnedmaker/any-skills/blob/main/docs/guides/oidc-and-tenants.md)

## What it does

A skill is what Claude Code and other agents know as a `SKILL.md`: a description, instructions and
optional files. any-skills keeps them in SQLite or Postgres, versions them and serves the published
version to an agent over MCP when it asks. It is one binary with a command line, MCP, an HTTP API
and a web UI, and it can import skills from public GitHub repositories.

## Why not just a git repository

- **Drafts stay hidden.** Readers get published versions only; writers edit a draft until they publish it ([concepts](https://github.com/damnedmaker/any-skills/blob/main/docs/concepts.md)).
- **Loaded when needed.** An agent sees skill names by category and fetches a text when it asks for it, with no checkout to keep up to date ([agents](https://github.com/damnedmaker/any-skills/blob/main/docs/guides/agents.md)).
- **Roles.** Behind OIDC, groups make a caller a reader, writer or admin of a tenant. A reader gets no editing tools, and a listed agent publishes only if its login is in the publish group ([OIDC and tenants](https://github.com/damnedmaker/any-skills/blob/main/docs/guides/oidc-and-tenants.md)).
- **Secret check.** Publishing is refused when the text holds a private key, a known kind of token or another secret-looking value; an admin can override it ([publish check](https://github.com/damnedmaker/any-skills/blob/main/docs/guides/publish-check.md)).

A shared git repository is enough when one team writes the skills, everyone who can clone it may read all of them, pull request review decides what agents see, and the agents already work from a checkout.

## For whom

People and teams whose agents should work from the same, published instructions.

## When not to use it

- Your skills are fine as files in each repository, or in one shared git repository as described above.
- You need access control and have no OIDC provider.

It is at version 0.x.

## Read more

- [any-skills on GitHub](https://github.com/damnedmaker/any-skills)
- [Documentation](https://github.com/damnedmaker/any-skills/blob/main/docs/README.md)
- [Concepts](https://github.com/damnedmaker/any-skills/blob/main/docs/concepts.md)

On this site: [multitenancy](../multitenancy.md).
