# any-secrets

Let an agent put a password into an encrypted file in git without seeing it.

## Start here

- Quick start: [a test key in a local file](https://github.com/damnedmaker/any-secrets/blob/main/docs/quickstart/1-local-file.md)
- Deploy: [run it for real](https://github.com/damnedmaker/any-secrets/blob/main/docs/quickstart/4-run-for-real.md)
- Upgrade and move data: [migration](https://github.com/damnedmaker/any-secrets/blob/main/docs/guides/migration.md)
- Tenants: [secrets and tenants](https://github.com/damnedmaker/any-secrets/blob/main/docs/how-it-works.md#secrets-and-tenants)

## What it does

An agent that edits your deployment repository needs to put passwords into it, and whatever it
reads lands in its transcript. [any-secrets](https://github.com/damnedmaker/any-secrets) is an MCP server that keeps the
values. The agent names a secret and a YAML path, hands over a
[SOPS](https://github.com/getsops/sops) file and gets it back with the value inside, still
encrypted. No tool returns a value or takes one.

The server can make random values itself, and a person can declare known ones in a file of the
deployment. Each tool call writes one audit log line.

![Terminal: the answer to a file edit is a curl command with a one-time link](https://raw.githubusercontent.com/damnedmaker/any-secrets/e5b822b5f7d5a6c395106457253a3cfeb017ea15/docs/images/agent.svg)

```text
$ any-secrets-demo call try file_edit '{"edits":[{"op":"set","path":["app","secondPassword"],"secret":"demo-database","key":"password"}]}' |
  sed 's#/files/[^ ]*#/files/...#'
{
  "command": "curl -sS --fail-with-body --data-binary @FILE https://secrets.example.test/files/... -o FILE.new && mv FILE.new FILE",
  "expires_at": "2026-12-27T08:39:36Z"
}
```

![Terminal: two audit lines, with caller, tenant, secret, path and result](https://raw.githubusercontent.com/damnedmaker/any-secrets/e5b822b5f7d5a6c395106457253a3cfeb017ea15/docs/images/audit.svg)

```text
$ grep 'msg=audit' try/server.log | head -2 |
  sed -e 's/.*msg=audit //' -e 's/ link=/\n  link=/'
tool=secret_generate by=demo sub=demo tenant=team-a secrets=[demo-database@1] paths=[]
  link=false result=ok
tool=file_edit by=demo sub=demo tenant=team-a secrets=[demo-database@1] paths="[[\"app\",\"password\"]]"
  link=false result=ok
```

## For whom

People whose agents change deployments that keep secrets in SOPS YAML files.

## What it does not protect against

It protects against accidents and leaks into transcripts, not against a hostile agent that
decides where a value goes. An agent that puts a value into a place it controls can read it after
the deploy. Review does not stop this if a pipeline runs branch code beside the decryption keys.

## When not to use it

- Your agents are hostile, or run code beside the decryption keys.
- Your secrets are not in SOPS YAML files with one document.
- You have no OIDC issuer.
- A person should type a value into a tool: there is no such tool.
- You want a general secret manager that applications read from at run time.

## Read more

- [any-secrets on GitHub](https://github.com/damnedmaker/any-secrets)
- [Documentation](https://github.com/damnedmaker/any-secrets/blob/main/docs/README.md)
- [How it works](https://github.com/damnedmaker/any-secrets/blob/main/docs/how-it-works.md)
- [Limits](https://github.com/damnedmaker/any-secrets/blob/main/docs/reference/limits.md)

On this site: [architecture](../architecture.md), [security model](../security.md).
