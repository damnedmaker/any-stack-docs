# A developer pool limited to chosen repositories

Sessions that clone, push and open pull requests in the repositories you choose, here `example-org/app`. They work through git and the [GitHub MCP server](https://github.com/github/github-mcp-server/tree/v2.4.2), and never see the GitHub token.

These manifests and commands were not run end to end. CI only checks the manifests against the CRD schemas, as said on the [examples page](_index.md). The way git gets the token here is used in a real deployment for clone and push.

Three things limit the agent, and only the first is a limit of GitHub itself:

1. A fine-grained token for the chosen repositories only. This is the hard limit.
2. Egress rules that add the token only on the API and git paths of those repositories.
3. A list of allowed MCP tools, with argument rules on `owner` and `repo`.

## Before you apply

- The session operator 0.21.0 is installed, with a `sessions` namespace and the Secret `claude-login` in it: its [install guide](https://github.com/damnedmaker/any-agents-session-operator/blob/v0.21.0/docs/install.md).
- Make a [fine-grained token](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens): resource owner `example-org`, "Only select repositories", the chosen ones. Permissions: Contents, Pull requests and Issues read and write, Actions read. Leave out Administration and Workflows.
- Branch protection does not bind a token whose owner is an admin of the repository or may bypass the rules. Make the token from an account without admin or bypass rights, or turn bypassing off: "Do not allow bypassing the above settings" in a classic branch protection rule, the bypass list of a ruleset.
- Protect the default branch in GitHub. Contents write can otherwise push to it.

The token is read from the terminal and goes to `kubectl` through a pipe, never into the arguments of a process. Run it in bash, as `read -rsp` is bash only. `printf` is a shell built-in here.

```bash
read -rsp 'GitHub token: ' token; echo
printf %s "$token" | kubectl -n sessions create secret generic github-token --from-file=token=/dev/stdin
printf 'x-access-token:%s' "$token" | base64 | tr -d '\n' |
  kubectl -n sessions create secret generic github-git --from-file=basic=/dev/stdin
unset token
```

## The manifests

Replace `example-org` and `app`. For a second repository add its paths to both egress rules and a pair to `values` of both argument rules. The MCP server is the [one GitHub hosts](https://github.com/github/github-mcp-server/blob/v2.4.2/docs/remote-server.md).

```yaml
apiVersion: any-agents.io/v1alpha1
kind: AgentAuth
metadata: {name: claude, namespace: sessions}
spec:
  subscription:
    secretKeyRef: {name: claude-login, key: token}
---
apiVersion: any-agents.io/v1alpha1
kind: AgentHttpEgress
metadata: {name: github-repos, namespace: sessions}
spec:
  rules:
    - host: github.com
      methods: [GET, POST]
      paths:
        - /example-org/app.git/info/refs
        - /example-org/app.git/git-upload-pack
        - /example-org/app.git/git-receive-pack
      inject:
        name: Authorization
        prefix: "Basic "
        secretKeyRef: {name: github-git, key: basic}
    - host: api.github.com
      methods: [GET, POST, PATCH]
      paths: ["/repos/example-org/app", "/repos/example-org/app/*"]
      inject:
        name: Authorization
        prefix: "Bearer "
        secretKeyRef: {name: github-token, key: token}
---
apiVersion: any-agents.io/v1alpha1
kind: AgentMcpServer
metadata: {name: github, namespace: sessions}
spec:
  url: https://api.githubcopilot.com/mcp/
  auth:
    token:
      secretRef: {name: github-token, key: token}
  headers:
    - {name: X-MCP-Toolsets, value: "repos,issues,pull_requests,actions"}
---
apiVersion: any-agents.io/v1alpha1
kind: Agent
metadata: {name: developer, namespace: sessions}
spec:
  authRef: claude
  harness:
    image: ghcr.io/szymonrychu/any-agents-session-wrapper:0.21.0
  # The pod has no git identity of its own, and git needs one to commit.
  envs:
    - {name: GIT_AUTHOR_NAME, value: "Example Agent"}
    - {name: GIT_AUTHOR_EMAIL, value: agent@example.org}
    - {name: GIT_COMMITTER_NAME, value: "Example Agent"}
    - {name: GIT_COMMITTER_EMAIL, value: agent@example.org}
  egressRefs: [github-repos]
  mcpServerRefs:
    - name: github
      allowedTools:
        - get_file_contents
        - list_commits
        - get_commit
        - list_branches
        - list_issues
        - issue_read
        - issue_write
        - add_issue_comment
        - list_pull_requests
        - pull_request_read
        - create_pull_request
        - update_pull_request
        - actions_list
        - actions_get
        - get_job_logs
        - search_code
        - search_issues
        - search_pull_requests
      argumentRules:
        - arguments: [owner, repo]
          values:
            - [example-org, app]
          optionalFor: [search_code, search_issues, search_pull_requests]
        # issue_write can attach a new issue to a parent in another repository.
        - arguments: [parent_owner, parent_repo]
          values:
            - [example-org, app]
          optionalFor: ["*"]
---
apiVersion: any-agents.io/v1alpha1
kind: SessionPool
metadata: {name: developer, namespace: sessions}
spec:
  agentRef: developer
  maxSessions: 1
```

Send work to the pool with its token, as in [an engine of your own](several-steps.md#an-engine-of-your-own). Tell the agent to clone `https://github.com/example-org/app.git`: the paths are exact, so the URL needs the `.git`. Git LFS uses other paths and is not covered.

## What it shows

- The proxy sidecar adds the token to git and to REST calls on the listed paths. Through the proxy, other repositories, the GraphQL API (which much of `gh` uses) and `PUT`, so merging a pull request over REST, are refused.
- The MCP gateway holds its own copy of the token. A call for another repository is refused, and so are tools off the list, such as `merge_pull_request` or `create_repository`.
- The tool and argument names are those of github-mcp-server 2.4.2. The hosted server moves on by itself: after an update check `status.tools` of the `AgentMcpServer` and the arguments of the allowed tools.

## What it does not enforce

- **Public repositories stay readable**, through the MCP search tools and by a direct connection to GitHub.
- **Methods and paths bind only proxy traffic.** A direct connection gets no injected token, but no path rule applies to it either, so an agent can use any credential it finds or is given.
- **The proxy does not look into request bodies**, so the argument rules do not hold for REST calls. `POST /repos/example-org/app/issues/{number}/sub_issues`, for one, names another issue by its id.
- **Search tools see whatever the token sees.** The argument rules do not look into `query`. In 2.4.2 a `repo:` in the query of `search_issues` or `search_pull_requests` also [replaces `owner` and `repo`](https://github.com/github/github-mcp-server/blob/v2.4.2/pkg/github/search_utils.go). Remove the search tools if the token is wider than what the agent may see.
- **Results are not filtered.**
- **An egress rule for `api.githubcopilot.com`** would let the agent go around the gateway, tool list and argument rules included. Do not add one.
- **Whoever can write through the token can do all it permits** on the paths and tools left open: push to or merge into any branch that protection does not hold it back from, delete branches, close issues. A workflow that runs on a pushed branch runs with its own secrets.
- Text in a pull request can act elsewhere, such as a closing keyword for an issue of another repository.
- Whoever may change the `Agent` or the egress rule can widen all of this.
- Issues, pull requests and code that others wrote reach the agent. Treat them as untrusted input.

## Next

Read [choose what an agent may do with MCP tools](mcp-tools.md), and the operator's [agents and secrets](https://github.com/damnedmaker/any-agents-session-operator/blob/v0.21.0/docs/secrets.md) and [limits](https://github.com/damnedmaker/any-agents-session-operator/blob/v0.21.0/docs/limits.md).
