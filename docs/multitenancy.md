# Multitenancy

any-rag, any-sdd, any-skills and any-secrets can serve several teams from one install. A tenant is a set of rows inside one process and one database, not a deployment of its own. The session operator has no tenants.

## The four servers

- **Declared** in the config, under `tenancy.tenants`, each with the groups it admits. Instead of that list, any-rag can take the tenant from a token claim. any-rag, any-sdd and any-skills can also add tenants from a feed read over HTTP. Every group in `tenancy.feed.groups` may enter every feed tenant, under the top-level access rules, so a feed does not separate teams.
- **Granted** by the groups in the caller's OIDC token, when tenants are declared.
- **Selected** per request, with a header (`X-Any-Rag-Tenant`, `X-Any-Sdd-Tenant`, `X-Any-Skills-Tenant`, `X-Any-Secrets-Tenant`) or, for MCP clients that cannot send one, the path `/t/<tenant>/mcp`.

With `tenancy.tenants` set, a caller granted one tenant needs neither. Naming a tenant that the groups do not grant is refused, and so is a header that names another tenant than the path. With several grants and no choice, any-secrets refuses the request. The other three use `tenancy.default_tenant` when it is one of the grants, and refuse otherwise. With the claim instead (any-rag only), the header is ignored, and a token without the claim gets `tenancy.default_tenant` unless `tenancy.require_claim` is set.

Without OIDC there is no access control. any-rag, any-sdd and any-skills then treat every caller as one local user, who by default holds every role, and `serve` listens on loopback only unless you pass `--insecure`. any-secrets does not run without an issuer.

## Roles differ

| Server | Roles in a tenant | Each tenant has | Project guide |
|---|---|---|---|
| any-rag | admins; read and write groups per collection and path | collections, documents, links, jobs, sync feed | [multitenancy](https://github.com/damnedmaker/any-rag/blob/main/docs/guides/multitenancy.md), [access](https://github.com/damnedmaker/any-rag/blob/main/docs/access.md) |
| any-sdd | readers, writers, approvers, admins | specs, documents, tasks, decisions | [OIDC and tenants](https://github.com/damnedmaker/any-sdd/blob/main/docs/guides/oidc-and-tenants.md) |
| any-skills | readers, writers, admins | skills, categories, versions, graph | [OIDC and tenants](https://github.com/damnedmaker/any-skills/blob/main/docs/guides/oidc-and-tenants.md) |
| any-secrets | none: being in the tenant is the only gate | secrets and keys of its own | [how it works](https://github.com/damnedmaker/any-secrets/blob/main/docs/how-it-works.md) |

A tenant without an `access` block of its own uses the top-level one (any-rag, any-sdd, any-skills).

## One client per tenant for agents

In the session operator, give each tenant its own `AgentMcpServer`, with its own OIDC client and the URL of that tenant. Here the agent of team A uses the any-rag tenant `team-a`; team B gets the same objects with its own names, client and namespace. The example was not run end to end.

```yaml
apiVersion: any-agents.io/v1alpha1
kind: AgentMcpServer
metadata:
  name: rag
  namespace: team-a
spec:
  url: http://any-rag.tools.svc.cluster.local:8080/t/team-a/mcp
  auth:
    oidc:
      grant: ClientCredentials
      tokenURL: https://id.example.com/token
      clientID: team-a-agents
      clientSecretRef: {name: rag-client, key: clientSecret}
---
apiVersion: any-agents.io/v1alpha1
kind: Agent
metadata:
  name: builder
  namespace: team-a
spec:
  authRef: claude
  harness:
    image: registry.example.com/my-wrapper:1.0.0
  mcpServerRefs:
    - name: rag
```

The client's token also needs any-rag's `auth.oidc.audience` in `aud`. The client's groups decide what it reaches, not the path. A client whose groups grant two tenants can use either path, so put each client in the groups of one tenant only. The chart value `serviceNamespaces` has to list the namespace of the server. The pieces are described in the operator's [MCP servers](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/mcp.md) page.

## The operator: namespaces, not tenants

In the session operator the border between teams is the Kubernetes namespace. An `Agent` names its `AgentAuth` and MCP servers within its own namespace. Give each team a namespace and write access to that one only: who may write an `Agent` can read the Secrets of its namespace.

These cross that border:

- The admin token of the API covers all pools and chat rooms. A pool token covers its own pool.
- A login of the [MCP server for data](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/mcp.md#risks) reads and deletes the data of all pools, and can start sessions in any of them.
- The admin token reads the history of finished runs of all pools, a pool token that of its own. Turn the chart's network policies on and limit who reaches the API, or keep no history.
- Write access to `SessionPool` or `Session` in a namespace can use any free volume of the cluster ([hardening](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/hardening.md#rights)).
- The MCP gateway can read every Secret of the namespaces the operator serves.
- Egress rules and MCP servers can point at Services in any namespace the chart lists.

See the operator's [limits](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/limits.md) and [secrets](https://github.com/damnedmaker/any-agents-session-operator/blob/main/docs/secrets.md), and the [security model](security.md).

## Limits

- The tenants of a server share its process and database: a fault, an upgrade or a restore of the whole database touches all of them.
- The separation is done by the server's own queries. any-rag, any-sdd and any-skills do not encrypt stored content, so whoever reads the database or a full backup reads every tenant.
- any-secrets seals values with a key per tenant, wrapped by one master key. Whoever has the database and the master key reads every tenant. The files it encrypts, of all tenants, also open with every key in `sops.pgp_public_keys`.
- Local commands of any-rag, any-sdd and any-skills open the database themselves and are not held to the grants.
- Removing a tenant from the config keeps its rows, except that any-secrets deletes the secrets declared in its dict file once they leave that file. Only any-skills has a command that purges the rest, `admin tenant-purge`.
- any-sdd serves `/metrics`, with tenant names as labels, without a token on its views listener (`views.listen`). Keep that port away from teams.

If teams must not share any of this, run separate instances with separate databases.

Next: [start small, go big](adoption.md).
