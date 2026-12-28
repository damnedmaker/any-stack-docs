# Security model

What stands between a person, an agent and your credentials, border by border: what is stopped, what is not, and which setting changes it. The session operator is **alpha**, and the other projects are young. A linked setting is described in the project's own reference.

The main idea: the agent holds a placeholder, a sidecar puts the real token into the requests you allowed, and the logins of MCP servers stay in the MCP gateway. MCP (Model Context Protocol) is how an agent calls tools. The operator explains it in [agents and secrets](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/secrets.md).

The borders, from the outside in:

```mermaid
flowchart LR
  P[Person] --> A
  subgraph Cluster
    subgraph Pod[Session pod]
      A[Agent container] --> S[Proxy sidecar]
    end
    S --> G[MCP gateway] --> V[Services]
  end
  S --> H[Listed hosts]
```

## Person to agent

A person reaches an agent through a chat room, the operator API, a webhook or a schedule.

**Stopped**

- The API asks for the token of a pool or an admin token, except for reading history ([API](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/api.md)).
- A room can name who is heard with [`allowedSenders`](https://github.com/szymonrychu/any-agents-matrix-connector/blob/main/docs/guides/2-who-may-talk.md) ([code](https://github.com/szymonrychu/any-agents-matrix-connector/blob/main/internal/contract/contract.go)). Slash, `@` and `!` commands from a room are [off by default](https://github.com/szymonrychu/any-agents-matrix-connector/blob/main/docs/guides/3-what-a-message-may-trigger.md).
- any-sdd refuses to approve a spec while a question is open, and only the approvers and admins groups may approve ([way of working](https://github.com/szymonrychu/any-sdd/blob/main/docs/learn/way-of-working.md#review-and-approval)).

**Not stopped**

- Without `allowedSenders`, everyone in the room talks to the agent ([limits](https://github.com/szymonrychu/any-agents-matrix-connector/blob/main/docs/limits.md#rooms-and-senders)). Encrypted rooms are not supported.
- Whoever can give an agent orders can use everything that agent reaches ([who can give orders](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/secrets.md#who-can-give-an-agent-orders)).
- A webhook without `auth` starts sessions for anyone who knows its address ([limits](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/limits.md#sessions-tokens-and-the-mcp-gateway)).
- **Reading the history needs no login** ([code](https://github.com/szymonrychu/any-agents-session-operator/blob/main/internal/api/api.go)). Whoever reaches the API port reads the prompts, answers and tool outputs of the finished runs of all pools ([limits](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/limits.md#who-reaches-what)).
- An agent whose token has the approvers or admins group can approve. If its token client is listed in `auth.agent_clients`, any-sdd limits it to specs it started a task of; any other token is treated like a person's ([agents with an identity](https://github.com/szymonrychu/any-sdd/blob/main/docs/guides/agents.md#agents-with-an-identity)). any-sdd cannot check that a person said yes. If approval must be a person's, give agents neither group.
- Whoever may write can also answer a question, an agent included. An agent listed in `auth.agent_clients` can do so only on a spec it started a task of, and cannot change an answer.
- Any writer, a listed agent included and without that limit, can replace or withdraw a question. Withdrawing an open one removes it from what approval waits for ([code](https://github.com/szymonrychu/any-sdd/blob/main/internal/engine/notes.go)).

## Agent container

The agent container runs Claude Code and all its commands.

**Stopped**

- The session pod gets no service account token and shares no process namespace between containers ([code](https://github.com/szymonrychu/any-agents-session-operator/blob/main/internal/render/pod.go)).
- Each run has its own `CiliumNetworkPolicy`: the pod reaches DNS for the listed names, the listed hosts, and the MCP gateway or chat where used ([code](https://github.com/szymonrychu/any-agents-session-operator/blob/main/internal/render/policy.go)).

**Not stopped**

- **Cilium is required.** Without it there is no network boundary ([requirements](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/limits.md#requirements)).
- **gVisor is off by default.** Without it the container is the only boundary around what the agent runs ([isolation](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/limits.md#isolation)). Turning it on with [`gVisor.enabled`](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/gvisor.md#what-it-needs) sets seccomp and AppArmor of that container to `Unconfined` ([code](https://github.com/szymonrychu/any-agents-session-operator/blob/main/internal/render/gvisor.go)), so whoever breaks out of gVisor finds more of the kernel open. It [needs](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/gvisor.md#what-it-needs) Kubernetes 1.35 or newer, containerd 2.1 or newer, and a namespace that does not enforce the `baseline` or `restricted` Pod Security level, among others.
- **An agent can connect to a listed host directly.** It gets no injected token there, but the `methods` and `paths` of the rule do not apply, and it can bring a credential of its own, for example to send data out ([network rules](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/limits.md#network-rules)). List a host only if that is acceptable.
- **An `Agent` can hand a Secret to the agent container**, through its environment, volumes, or your own init containers and sidecars. The operator does not compare these with the Secrets of the egress rules ([secrets you can give to the agent](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/secrets.md#secrets-you-can-give-to-the-agent)). Give write access to `Agent`, `AgentAuth`, `AgentHttpEgress` and `AgentMcpServer` only to people who may read the Secrets of that namespace.

## Proxy sidecar

The sidecar holds the tokens and sends the agent's requests on.

**Stopped**

- The agent holds a placeholder or nothing; the token files are mounted into the sidecar only ([where a credential is](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/secrets.md#where-a-credential-is)).
- A token is added only to the requests that the [egress rule](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/reference/agenthttpegress.md) allows ([code](https://github.com/szymonrychu/any-agents-session-operator/blob/main/internal/render/egress.go)).

**Not stopped**

- **The agent can still use a credential it cannot read**, through an allowed host, within what the rule and the token permit ([limits](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/secrets.md#limits)).
- A host that answers with the request headers hands the agent the token ([limits](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/secrets.md#limits)).
- **Masking of transcripts covers known secrets only** ([code](https://github.com/szymonrychu/any-agents-session-operator/blob/main/internal/redact/redact.go)). The saved transcript, the volumes and the chat messages between sessions are not masked at all ([masking](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/secrets.md#masking-covers-known-secrets-only)).

## MCP gateway

A session reaches its MCP servers through the gateway.

**Stopped**

- The address, login and extra headers of a server never reach the pod ([servers of a session](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/mcp.md#servers-of-a-session)).
- The gateway applies the tool lists of the `Agent`: [`allowedTools` and `deniedTools`](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/reference/agent.md) ([code](https://github.com/szymonrychu/any-agents-session-operator/blob/main/internal/mcpgateway/policy.go)).

**Not stopped**

- Without `allowedTools` every tool is allowed ([tool lists](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/mcp.md#servers-of-a-session)).
- An egress rule for the host of an MCP server lets the agent go around the gateway, tool lists included. This is not checked ([limits](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/limits.md#sessions-tokens-and-the-mcp-gateway)).
- Prompts and resources of MCP servers pass unfiltered, unless the Agent has argument rules for the server ([limits](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/limits.md#sessions-tokens-and-the-mcp-gateway)).
- The gateway can read every Secret of the operator's namespaces, and so can the webhook process when it is on. The controller cannot read Secrets directly, but it can delete any of them, which returns the object, and mount any of them into a Job ([who else reads Secrets](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/secrets.md#who-else-reads-secrets)).
- Unless [`mcpGateway.deniedCIDRs`](https://github.com/szymonrychu/any-agents-session-operator/blob/main/charts/any-agents-session-operator/values.yaml) holds the cluster's pod and Service ranges, a DNS name that points inside the cluster goes around the namespace limit `serviceNamespaces` ([limits](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/limits.md#sessions-tokens-and-the-mcp-gateway)).

## Services

What the tools of a session reach.

| Service | Stopped | Not stopped |
|---|---|---|
| any-rag | With OIDC, rules by collection and path decide who reads and writes ([code](https://github.com/szymonrychu/any-rag/blob/main/internal/access/access.go)) | Without an [`auth.oidc.issuer`](https://github.com/szymonrychu/any-rag/blob/main/docs/reference/config.md) every caller is one local user; stored content is not encrypted ([not protected](https://github.com/szymonrychu/any-rag/blob/main/docs/access.md#what-is-not-protected)) |
| any-sdd | With OIDC, groups decide who may do what ([OIDC and tenants](https://github.com/szymonrychu/any-sdd/blob/main/docs/guides/oidc-and-tenants.md)) | Without an issuer there is no access control ([limits](https://github.com/szymonrychu/any-sdd/blob/main/docs/limits.md)) |
| any-secrets | No tool returns a value or takes one ([code](https://github.com/szymonrychu/any-secrets/blob/main/internal/mcpserver/tools.go)); every tool call writes an [audit line](https://github.com/szymonrychu/any-secrets/blob/main/docs/how-it-works.md#audit) | See below |
| Matrix connector | Tools act only on the room of the calling session ([tools](https://github.com/szymonrychu/any-agents-matrix-connector/blob/main/docs/reference/tools.md)) | An upload address needs no login ([what protects you](https://github.com/szymonrychu/any-agents-matrix-connector/blob/main/docs/limits.md#what-protects-you-and-what-does-not)) |

any-rag and any-sdd refuse to listen beyond loopback without an issuer unless `--insecure` is passed ([any-sdd code](https://github.com/szymonrychu/any-sdd/blob/main/internal/api/bind.go), [any-rag code](https://github.com/szymonrychu/any-rag/blob/main/internal/api/bind.go)).

any-secrets protects against accidents and leaks into transcripts, **not against a hostile agent that decides where a value goes**: one that puts a value into a ConfigMap or a pod it controls can read it after the deploy ([what it does not protect against](https://github.com/szymonrychu/any-secrets/blob/main/docs/how-it-works.md#what-it-does-not-protect-against)). It edits SOPS YAML files with one document only ([code](https://github.com/szymonrychu/any-secrets/blob/main/internal/sopsfile/rules.go)).

## Cluster

**Stopped**

- With [`networkPolicy.enabled`](https://github.com/szymonrychu/any-agents-session-operator/blob/main/charts/any-agents-session-operator/values.yaml), the API, webhook and metrics ports admit only the callers you list; the MCP gateway and chat ports admit the session pods; the admission port (9443) stays open ([chat](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/chat.md#turn-it-on)).

**Not stopped**

- **The network policies of the operator chart are off by default.** Then every pod of the cluster reaches the API, the history included, and the ports of the MCP gateway; a call to the gateway still needs a session's key ([who reaches what](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/limits.md#who-reaches-what)).
- Whoever has rights to read Secrets, exec into pods or create pods in a session namespace reaches the tokens or their use ([rights in the checklist](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/hardening.md#rights)).

## Before others use it

Go through the [hardening checklist](https://github.com/szymonrychu/any-agents-session-operator/blob/main/docs/hardening.md), which the operator repository owns. It does not remove the limits above and does not make the project more than alpha.

Next: [start small, go big](adoption.md).
