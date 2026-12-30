# Security model

What stands between a person, an agent and your credentials, border by border: what is stopped, what is not, and which setting changes it. The session operator is **experimental**, and all the projects are young. A linked setting is described in the project's own reference.

The main idea: the agent holds a placeholder, a sidecar puts the real token into the requests you allowed, and the logins of MCP servers stay in the MCP gateway. MCP (Model Context Protocol) is how an agent calls tools. The operator explains it in [agents and secrets](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/secrets.md).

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

- The API asks for the token of a pool or an admin token, for reading the history too. A pool token reads the finished runs of its own pool only ([API](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/api.md), [code](https://github.com/damnedmaker/any-agents-session-operator/blob/main/internal/api/api.go)).
- A room can name who is heard with [`allowedSenders`](https://github.com/damnedmaker/any-agents-matrix-connector/blob/main/docs/guides/2-who-may-talk.md) ([code](https://github.com/damnedmaker/any-agents-matrix-connector/blob/main/internal/contract/contract.go)). Slash, `@` and `!` commands from a room are [off by default](https://github.com/damnedmaker/any-agents-matrix-connector/blob/main/docs/guides/3-what-a-message-may-trigger.md).
- any-sdd refuses to approve a spec while a question is open, and only the approvers and admins groups may approve ([way of working](https://github.com/damnedmaker/any-sdd/blob/main/docs/learn/way-of-working.md#review-and-approval)).

**Not stopped**

- Without `allowedSenders`, everyone in the room talks to the agent ([limits](https://github.com/damnedmaker/any-agents-matrix-connector/blob/main/docs/limits.md#rooms-and-senders)). Encrypted rooms are not supported.
- Whoever can give an agent orders can use everything that agent reaches ([who can give orders](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/secrets.md#who-can-give-an-agent-orders)).
- A webhook with `auth: {none: {}}` starts sessions for anyone who knows its address ([limits](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/limits.md#sessions-tokens-and-the-mcp-gateway)). One without `auth` takes no event.
- **The admin token reads the history of all pools**: the prompts, answers and tool outputs of their finished runs ([limits](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/limits.md#who-reaches-what)). So does a login of the [MCP server for data](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/mcp.md#risks), which is off by default.
- **No approval check binds a push.** any-sdd decides which tasks may start and records approvals; a git token of an agent works without either. Protect the main branch at your git host.
- Two agents that keep answering each other in a chat room between sessions never stop. There is no limit; only `maxSessions` slows them ([what you have to know](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/chat.md#what-you-have-to-know)).
- An agent can approve. One whose token client is not listed in `auth.agent_clients` is treated like a person: the approvers or admins group is enough. A listed one also needs the group named by [`auth.agent_approval_group`](https://github.com/damnedmaker/any-sdd/blob/main/docs/guides/agents.md#which-agents-may-approve), which is empty by default, so that none can. With both, it approves any spec of its tenant in review, one it built included ([code](https://github.com/damnedmaker/any-sdd/blob/main/internal/engine/specs.go)). In the tenants of [`auth.web_only_approval`](https://github.com/damnedmaker/any-sdd/blob/main/docs/guides/agents.md#approving-only-in-the-web-page) no agent, listed or not, can approve over the API, MCP or CLI. any-sdd cannot check that a person said yes. If approval must be a person's, give agents neither the approvers nor the admins group.
- Whoever may write can also answer a question, an agent included. An agent listed in `auth.agent_clients` can do so only on a spec it started a task of, unless it is in the approval group, and cannot change an answer.
- A writer that is not a listed agent can replace or withdraw a question; after the first approval, not an answered one. A listed agent can do so only to a question it may answer, with one exception: it may replace, not withdraw, an open question that more information was asked about, if that one has no follow-ups, by a new open question on the same spec or task that is not a follow-up. Withdrawing an open one removes it from what approval waits for ([code](https://github.com/damnedmaker/any-sdd/blob/main/internal/engine/notes.go)).

## Agent container

The agent container runs Claude Code and all its commands.

**Stopped**

- The session pod gets no service account token and shares no process namespace between containers ([code](https://github.com/damnedmaker/any-agents-session-operator/blob/main/internal/render/pod.go)).
- Each run has its own `CiliumNetworkPolicy`: the pod reaches DNS for the listed names, the listed hosts, and the MCP gateway or chat where used ([code](https://github.com/damnedmaker/any-agents-session-operator/blob/main/internal/render/policy.go)).

**Not stopped**

- **Runs have no time or token limit by default.** Set [`runMax` and `tokenMax`](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/agents.md#run-time-limit) on the `Agent`.
- **Cilium is required.** Without it there is no network boundary ([requirements](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/limits.md#requirements)).
- **gVisor is off by default.** Without it the container is the only boundary around what the agent runs ([isolation](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/limits.md#isolation)). Turning it on with [`gVisor.enabled`](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/gvisor.md#what-it-needs) sets seccomp and AppArmor of that container to `Unconfined` ([code](https://github.com/damnedmaker/any-agents-session-operator/blob/main/internal/render/gvisor.go)), so whoever breaks out of gVisor finds more of the kernel open. It [needs](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/gvisor.md#what-it-needs) Kubernetes 1.35 or newer, containerd 2.1 or newer, and a namespace that does not enforce the `baseline` or `restricted` Pod Security level, among others.
- **An agent can connect to a listed host directly.** It gets no injected token there, but the `methods` and `paths` of the rule do not apply, and it can bring a credential of its own, for example to send data out ([network rules](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/limits.md#network-rules)). List a host only if that is acceptable.
- **An `Agent` can hand a Secret to the agent container**, through its environment, volumes, or your own init containers and sidecars. The operator does not compare these with the Secrets of the egress rules ([secrets you can give to the agent](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/secrets.md#secrets-you-can-give-to-the-agent)). Give write access to `Agent`, `AgentAuth`, `AgentHttpEgress` and `AgentMcpServer` only to people who may read the Secrets of that namespace.

## Proxy sidecar

The sidecar holds the tokens and sends the agent's requests on.

**Stopped**

- The agent holds a placeholder or nothing; the token files are mounted into the sidecar only ([where a credential is](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/secrets.md#where-a-credential-is)).
- A token is added only to the requests that the [egress rule](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/reference/agenthttpegress.md) allows ([code](https://github.com/damnedmaker/any-agents-session-operator/blob/main/internal/render/egress.go)).

**Not stopped**

- **The agent can still use a credential it cannot read**, through an allowed host, within what the rule and the token permit ([limits](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/secrets.md#limits)).
- A host that answers with the request headers hands the agent the token ([limits](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/secrets.md#limits)).
- **Data can leave through the model API.** Any process in a session pod can `POST` to `/v1/messages` through the proxy, which adds the real login and does not check the body. It can so ask for the provider's web search, web fetch or MCP connector calls, which run at the provider, past the network policy of the pod. Denying Claude Code's `WebFetch` and `WebSearch` tools stops those tools only ([what no setting closes](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/hardening.md#what-no-setting-closes)).

## Stored data

What stays behind after and during a run.

**Stopped**

- [`historyHours: 0`](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/history.md#how-long) on a `SessionPool` keeps no history for the runs that end afterwards. Who may read history is under [person to agent](#person-to-agent).

**Not stopped**

- **History holds prompts, answers and tool outputs**, for 72 hours after a run ends by default. With the chart's network policies off, every pod of the cluster can reach the port and try tokens ([before you use it](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/history.md#before-you-use-it)).
- History is not an audit log. The session pod reports it, so an agent can falsify it, and successful reads are not logged ([what no setting closes](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/hardening.md#what-no-setting-closes)).
- **Masking covers known secrets only** ([code](https://github.com/damnedmaker/any-agents-session-operator/blob/main/internal/redact/redact.go), [masking](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/secrets.md#masking-covers-known-secrets-only)).
- **Raw transcripts are not masked at all**, neither in the S3 bucket nor through the transcript endpoint of the API. The same holds for the volumes of a session and the chat messages between sessions.
- **Webhook events are kept unmasked**: the headers, apart from the one with the login, and the body of an event stay in the [trigger log](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/triggers.md#the-trigger-log) ([not masked](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/secrets.md#masking-covers-known-secrets-only)) for the `historyHours` of the `Webhook` itself: 72 by default, and `0` keeps none.

## MCP gateway

A session reaches its MCP servers through the gateway.

**Stopped**

- The address, login and extra headers of a server never reach the pod ([servers of a session](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/mcp.md#servers-of-a-session)).
- The gateway applies the tool lists of the `Agent`: [`allowedTools` and `deniedTools`](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/reference/agent.md) ([code](https://github.com/damnedmaker/any-agents-session-operator/blob/main/internal/mcpgateway/policy.go)).

**Not stopped**

- Without `allowedTools` every tool is allowed ([tool lists](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/mcp.md#servers-of-a-session)).
- An egress rule for the host of an MCP server lets the agent go around the gateway, tool lists included. This is not checked ([limits](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/limits.md#sessions-tokens-and-the-mcp-gateway)).
- Prompts and resources of MCP servers pass unfiltered, unless the Agent has argument rules for the server ([limits](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/limits.md#sessions-tokens-and-the-mcp-gateway)).
- The gateway can read every Secret of the operator's namespaces, and so can the webhook process when it is on. The controller cannot read Secrets directly, but it can delete any of them, which returns the object, and mount any of them into a Job ([who else reads Secrets](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/secrets.md#who-else-reads-secrets)).
- Unless [`mcpGateway.deniedCIDRs`](https://github.com/damnedmaker/any-agents-session-operator/blob/main/charts/any-agents-session-operator/values.yaml) holds the cluster's pod and Service ranges, a DNS name that points inside the cluster goes around the namespace limit `serviceNamespaces` ([limits](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/limits.md#sessions-tokens-and-the-mcp-gateway)).

## Services

What the tools of a session reach.

| Service | Stopped | Not stopped |
|---|---|---|
| any-rag | With OIDC, rules by collection and path decide who reads and writes ([code](https://github.com/damnedmaker/any-rag/blob/main/internal/access/access.go)) | Without an [`auth.oidc.issuer`](https://github.com/damnedmaker/any-rag/blob/main/docs/reference/config.md) every caller is one local user; stored content is not encrypted ([not protected](https://github.com/damnedmaker/any-rag/blob/main/docs/access.md#what-is-not-protected)) |
| any-sdd | With OIDC, groups decide who may do what ([OIDC and tenants](https://github.com/damnedmaker/any-sdd/blob/main/docs/guides/oidc-and-tenants.md)) | Without an issuer there is no access control ([limits](https://github.com/damnedmaker/any-sdd/blob/main/docs/limits.md)) |
| any-secrets | No tool returns a value or takes one ([code](https://github.com/damnedmaker/any-secrets/blob/main/internal/mcpserver/tools.go)); every tool call writes an [audit line](https://github.com/damnedmaker/any-secrets/blob/main/docs/how-it-works.md#audit) | See below |
| any-skills | An agent listed in [`auth.agent_clients`](https://github.com/damnedmaker/any-skills/blob/main/docs/guides/agents.md#which-agents-may-publish) publishes only if its login is in `auth.agent_publish_group`, which is empty by default | An agent that is not listed counts as a person and may publish with the write role. A listed agent with the write role can still [rename, recategorise and delete](https://github.com/damnedmaker/any-skills/blob/main/docs/guides/agents.md#which-agents-may-publish) skills at once |
| Matrix connector | Tools act only on the room of the calling session ([tools](https://github.com/damnedmaker/any-agents-matrix-connector/blob/main/docs/reference/tools.md)) | An upload address needs no login ([what protects you](https://github.com/damnedmaker/any-agents-matrix-connector/blob/main/docs/limits.md#what-protects-you-and-what-does-not)) |

any-rag and any-sdd refuse to listen beyond loopback without an issuer unless `--insecure` is passed ([any-sdd code](https://github.com/damnedmaker/any-sdd/blob/main/internal/api/bind.go), [any-rag code](https://github.com/damnedmaker/any-rag/blob/main/internal/api/bind.go)).

To edit a file, any-secrets can hand the agent an upload link ([tools](https://github.com/damnedmaker/any-secrets/blob/main/docs/reference/tools.md)). **The link needs no login**: whoever has it can post one file. A stolen link can so be used up, and [returns only ciphertext](https://github.com/damnedmaker/any-secrets/blob/main/docs/how-it-works.md#what-it-does-not-protect-against). It works once, a failed upload included, and for 10 minutes; a restart ends all links. The links have a [listen address of their own](https://github.com/damnedmaker/any-secrets/blob/main/docs/reference/configuration.md), which serves nothing else.

any-secrets protects against accidents and leaks into transcripts, **not against a hostile agent that decides where a value goes**: one that puts a value into a ConfigMap or a pod it controls can read it after the deploy ([what it does not protect against](https://github.com/damnedmaker/any-secrets/blob/main/docs/how-it-works.md#what-it-does-not-protect-against)). It edits SOPS YAML files with one document only ([code](https://github.com/damnedmaker/any-secrets/blob/main/internal/sopsfile/rules.go)).

## Cluster

**Stopped**

- With [`networkPolicy.enabled`](https://github.com/damnedmaker/any-agents-session-operator/blob/main/charts/any-agents-session-operator/values.yaml), the API, webhook and metrics ports admit only the callers you list; the MCP gateway and chat ports admit the session pods; the admission port (9443) stays open ([chat](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/chat.md#turn-it-on)).

**Not stopped**

- **The network policies of the operator chart are off by default.** Then every pod of the cluster reaches the ports of the API and of the MCP gateway; the API still needs a token, and a call to the gateway a session's key ([who reaches what](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/limits.md#who-reaches-what)).
- Whoever has rights to read Secrets, exec into pods or create pods in a session namespace reaches the tokens or their use ([rights in the checklist](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/hardening.md#rights)).

## Before others use it

Go through the [hardening checklist](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/hardening.md), which the operator repository owns. It does not remove the limits above and does not make the project more than experimental.

Next: [start small, go big](adoption.md).
