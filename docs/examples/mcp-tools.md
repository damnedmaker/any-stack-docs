# Choose what an agent may do with MCP tools

The [session operator](../projects/session-operator.md) puts a gateway between a session and its MCP (Model Context Protocol) servers. In the `Agent` you say which tools of a server exist for it, under which names, and with which arguments.

These manifests were not run end to end. CI only checks them against the CRD schemas, as said on the [examples page](_index.md). The server `tickets`, its tools and its arguments are invented.

| You want to | Set |
|---|---|
| Allow only some tools | `allowedTools` of the server in `mcpServerRefs` |
| Deny some tools | `deniedTools`; it wins over `allowedTools` |
| Rename or re-describe a tool | an `AgentMcpServerToolOverride`, listed in `mcpToolOverrideRefs` |
| Limit argument values | `argumentRules` |
| Fill in an argument for the agent | `argumentRules` with `pin: true` |

## Before you apply

- The session operator 0.21.0 is installed, with a `sessions` namespace and the Secret `claude-login` in it: its [install guide](https://github.com/szymonrychu/any-agents-session-operator/blob/v0.21.0/docs/install.md). The chart value `serviceNamespaces` lists `tools`.
- Your MCP server runs in `tools` and asks for a bearer token, which is in the Secret `tickets` (key `token`) of `sessions`.
- Its tool and argument names are in the server's documentation. The tool names it listed are in `status.tools` of the `AgentMcpServer`.

## The manifests

```yaml
apiVersion: any-agents.io/v1alpha1
kind: AgentAuth
metadata: {name: claude, namespace: sessions}
spec:
  subscription:
    secretKeyRef: {name: claude-login, key: token}
---
apiVersion: any-agents.io/v1alpha1
kind: AgentMcpServer
metadata: {name: tickets, namespace: sessions}
spec:
  url: http://tickets.tools.svc.cluster.local:8080/mcp
  auth:
    token:
      secretRef: {name: tickets, key: token}
---
apiVersion: any-agents.io/v1alpha1
kind: AgentMcpServerToolOverride
metadata: {name: careful-close, namespace: sessions}
spec:
  mcpServerRef: tickets
  tool: close_ticket
  name: close_after_review
  description: Closes a ticket. Ask the owner first.
---
apiVersion: any-agents.io/v1alpha1
kind: Agent
metadata: {name: support, namespace: sessions}
spec:
  authRef: claude
  harness:
    image: ghcr.io/szymonrychu/any-agents-session-wrapper:0.21.0
  mcpToolOverrideRefs: [careful-close]
  mcpServerRefs:
    - name: tickets
      allowedTools: [list_tickets, search_tickets, close_ticket]
      deniedTools: [delete_ticket]
      argumentRules:
        - arguments: [project]
          values: [[app], [docs]]
          optionalFor: [search_tickets]
        - arguments: [queue]
          pin: true
          values: [[support]]
          optionalFor: [search_tickets]
---
apiVersion: any-agents.io/v1alpha1
kind: SessionPool
metadata: {name: support, namespace: sessions}
spec:
  agentRef: support
  maxSessions: 1
```

## What it shows

- **Lists use the server's own names.** `allowedTools`, `deniedTools`, `optionalFor` and the override's `tool` name `close_ticket`, also though the agent sees `close_after_review`. A rename never changes what is allowed.
- Without `allowedTools` every tool is allowed, with an empty list none. `delete_ticket` is denied here and also not listed: the deny entry keeps it out if the allow list is removed or widened.
- A renamed tool no longer works under its old name. If an override cannot be applied, for example because the server does not list the tool, the tool is blocked.
- **Argument rules.** A call has to pass every rule. `list_tickets` and `close_ticket` need `project`, equal to `app` or `docs`, letter case included. The arguments of one rule are matched together.
- A tool in `optionalFor` may leave the arguments out. If it sends one, the rule holds.
- **Pinned.** The gateway fills `queue: support` into every call of a tool that is not in `optionalFor`, also a tool whose schema has no `queue`, refuses another value and removes `queue` from the listed input schema.
- An argument whose name contains that of a rule, such as `project_id` here, is refused unless it has a rule itself.
- With any argument rule, resources, prompts and completion of that server are refused.
- A changed list or rule applies at once, also to running sessions.

## What cannot be changed

- **Results.** The gateway filters tool lists, not what a tool returns.
- **Input schemas.** An override replaces a name or a description only. The one change to a schema is that pinned arguments are hidden.

## What it does not enforce

The limits of [argument rules](https://github.com/szymonrychu/any-agents-session-operator/blob/v0.21.0/docs/limits.md#argument-rules):

- A search tool in `optionalFor` returns whatever the server's login can see. Results are not filtered.
- What is public, and what another token of the agent opens, can be read in other ways.
- Text that acts elsewhere, such as a closing keyword for something in another repository, passes.
- Whatever a server or its automation does with its own credentials after a call is not checked.
- Only top-level arguments are checked. An argument with an unrelated name (`target` beside a rule for `project`) or a nested one passes, and so does what a call carries beside its arguments, such as answers to questions of the server.
- Whoever may change the `Agent`, for example by a merge to the repository it is deployed from, can change the rules.

And of the gateway itself: an egress rule for the host of the MCP server lets the agent go around it, lists and rules included, and this is not checked ([limits](https://github.com/szymonrychu/any-agents-session-operator/blob/v0.21.0/docs/limits.md#sessions-tokens-and-the-mcp-gateway)).

## Next

All fields and error cases are in the operator's [MCP page](https://github.com/szymonrychu/any-agents-session-operator/blob/v0.21.0/docs/mcp.md#servers-of-a-session). The [GitHub developer pool](github-developer-pool.md) uses these rules to hold an agent to some repositories.
