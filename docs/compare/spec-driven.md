# GitHub Spec Kit and any-sdd

Checked on 2026-12-27, against version 1.5.1 of GitHub Spec Kit. Ours is [any-sdd](../projects/any-sdd.md), version 0.33.0.

Both make an agent write down what to build before it builds it. [Spec Kit](https://github.com/github/spec-kit/blob/v1.5.1/README.md) gives your coding agent commands that write files into your project. any-sdd is a service with a database that agents and people share.

## Who should pick which

**Pick Spec Kit** when:

- specs should be files next to the code, with the same branches and reviews
- one person with a coding agent in one repository is your usual setup
- you want ready-made commands that lead the agent from the idea to the code
- you want presets, extensions and a community around them
- you do not want to run a service

**Pick any-sdd** when:

- several agents and people work on the same plans, also across repositories
- open questions should block the start of the work, not just be marked in a text
- you want to know who approved which version, and when
- you want to answer questions and approve in a browser

## Side by side

| Point | Spec Kit 1.5.1 | any-sdd |
|---|---|---|
| Where a spec lives | [Files in the project: `spec.md`, `plan.md`, `tasks.md`](https://github.com/github/spec-kit/blob/v1.5.1/docs/reference/agentic-sdd.md) | [A database, SQLite or Postgres; not in your repository](https://github.com/szymonrychu/any-sdd/blob/main/docs/limits.md) |
| How you use it | [Commands in the chat of your coding agent, set up by a command line tool](https://github.com/github/spec-kit/blob/v1.5.1/README.md) | [MCP tools, command line, HTTP API and web page](https://github.com/szymonrychu/any-sdd/blob/main/README.md) |
| Who asks the questions | [The clarify command: up to five per run, one at a time](https://github.com/github/spec-kit/blob/v1.5.1/templates/commands/clarify.md) | [Your agent or you; any-sdd only stores them](https://github.com/szymonrychu/any-sdd/blob/main/docs/limits.md) |
| Open questions | [Marked `NEEDS CLARIFICATION` in the text](https://github.com/github/spec-kit/blob/v1.5.1/templates/spec-template.md); [answers are written into the spec](https://github.com/github/spec-kit/blob/v1.5.1/templates/commands/clarify.md) | [Decisions with options; an answer can open follow-up questions](https://github.com/szymonrychu/any-sdd/blob/main/docs/learn/decision-trees.md) |
| Before the work starts | [Optional checks: clarify, checklist, analyze](https://github.com/github/spec-kit/blob/v1.5.1/docs/reference/agentic-sdd.md) | [A recorded approval, refused while a decision is open](https://github.com/szymonrychu/any-sdd/blob/main/docs/learn/way-of-working.md#review-and-approval) |
| Writing the code | [Commands to implement, and to compare the result with the spec](https://github.com/github/spec-kit/blob/v1.5.1/docs/reference/agentic-sdd.md) | [Not part of it: your agent does the work and reports on tasks](https://github.com/szymonrychu/any-sdd/blob/main/docs/learn/way-of-working.md) |
| Fitting it to your team | [Extensions, presets, workflows and catalogs](https://github.com/github/spec-kit/blob/v1.5.1/README.md#capabilities) | [Settings, and your own document kinds](https://github.com/szymonrychu/any-sdd/blob/main/docs/learn/way-of-working.md) |
| License | [MIT](https://github.com/github/spec-kit/blob/v1.5.1/LICENSE) | [Apache-2.0](https://github.com/szymonrychu/any-sdd/blob/main/LICENSE) |

## What any-sdd does not do

- It does not come up with questions, and ships no skill that does.
- It has no text search of its own; that needs [any-rag](../projects/any-rag.md).
- Your specs are not reviewed in the same pull request as the code.
- Without an OIDC provider it has no access control.
- It is at version 0.x: upgrades may change commands and tools.

## Corrections

We did not run the two side by side. If something is wrong or out of date, [open an issue](https://github.com/damnedmaker/any-stack-docs/issues).
