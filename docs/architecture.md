# Architecture

The session operator runs the agents. Around it are services that a session reaches over MCP (Model Context Protocol, how an agent calls tools), and a connector that brings messages in from a chat room.

```mermaid
flowchart LR
  P[Person]
  R[Matrix room]
  subgraph Cluster
    C[Matrix connector]
    O[Session operator]
    subgraph Pod[Session pod]
      A[Agent: Claude Code]
      S[Proxy sidecar]
    end
    G[MCP gateway]
    RAG[any-rag]
    SDD[any-sdd]
    SEC[any-secrets]
    SK[any-skills]
  end
  H[Listed hosts]
  P <--> R
  R <--> C
  C -->|message| O
  O -->|starts| Pod
  A --> S
  S -->|tool calls| G
  S -->|allowed requests, with tokens| H
  G --> RAG
  G --> SDD
  G --> SEC
  G --> SK
  G --> C
  SDD -->|pushes specs| RAG
  P -->|web UI| SDD
```

The MCP gateway is part of the session operator. The diagram shows the usual path; an agent can also [connect to a listed host directly](security.md#agent-container).

any-secrets `file_edit` answers with a curl command and a one-time link, as `matrix_send_file` of the connector does. The file itself travels by that link, so the agent needs an egress rule for the host of that link (any-secrets or the connector); such a rule [opens the direct path](security.md#mcp-gateway) past the gateway.

## What each part stores

| Part | Stores | Where |
|---|---|---|
| Session operator | Objects that describe agents, pools and sessions; the queue, messages and history; events and transcripts; the volumes you give a pool | Kubernetes, PostgreSQL, an S3 bucket, your volumes |
| Matrix connector | No database. Messages and its place in them are in Matrix, the queue is in the operator, its settings are custom resources | Homeserver, Kubernetes |
| any-rag | Markdown documents, their index, links and labels | SQLite, or Postgres with pgvector |
| any-sdd | Specs, documents, questions, approvals, tasks and history | SQLite or Postgres |
| any-secrets | Secret values, sealed; the encrypted files stay in your git | SQLite or PostgreSQL; the keys in files you provide |
| any-skills | Skills, their files, categories and published versions | SQLite or Postgres |

## What each part needs

| Part | Needs | Reference |
|---|---|---|
| Session operator | Kubernetes with Cilium, PostgreSQL, an S3 bucket, a Claude login or your own endpoint | [install](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/install.md) |
| Matrix connector | The session operator, a Matrix account for the bot, a room without encryption | [first answer](https://github.com/szymonrychu/any-agents-matrix-connector/blob/main/docs/guides/1-first-answer.md) |
| any-rag | Nothing more on a laptop (the built-in model is downloaded once); for a shared service an OIDC provider and Postgres with pgvector | [ways to run it](https://github.com/szymonrychu/any-rag/blob/main/docs/running/README.md) |
| any-sdd | Nothing more on a laptop; for a team an OIDC provider and Postgres | [ways to run it](https://github.com/szymonrychu/any-sdd/blob/main/docs/running/README.md) |
| any-secrets | An OIDC issuer, TLS, a master key, age keys, a PGP public key, SOPS YAML files | [running it for real](https://github.com/szymonrychu/any-secrets/blob/main/docs/quickstart/4-run-for-real.md) |
| any-skills | Nothing more on a laptop; for a team an OIDC provider and Postgres | [ways to run it](https://github.com/szymonrychu/any-skills/blob/main/docs/running/README.md) |

OIDC is the login standard of most identity providers. [SOPS](https://github.com/getsops/sops) encrypts the values of a YAML file, and age is the kind of key it uses here.

## Which parts work alone

| Part | Alone | What another part adds |
|---|---|---|
| any-rag | Yes | any-sdd pushes its specs into it |
| any-sdd | Yes | Text search over specs needs any-rag |
| any-secrets | Yes | |
| any-skills | Yes | |
| Session operator | Yes | Sessions get tools from any MCP server, these or others |
| Matrix connector | No: it needs the session operator | |

How they are connected:

- A session reaches an MCP server through the gateway, which adds the server's login. The objects for that are in the operator's [MCP guide](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/mcp.md).
- any-sdd and any-rag meet only over the HTTP API of any-rag: [pushing to any-rag](https://github.com/szymonrychu/any-sdd/blob/main/docs/guides/rag.md).
- The connector hands a room's messages to a pool of the operator and serves the tools the agent answers with: [tools](https://github.com/szymonrychu/any-agents-matrix-connector/blob/main/docs/reference/tools.md).

Next: [a change from idea to merge](walkthrough.md).
