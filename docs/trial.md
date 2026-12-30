# Try the memory servers on minikube

any-rag, any-sdd, any-skills and any-secrets with their database, on one machine, for one person. It takes the newest release of each. The agents themselves (the session operator and the Matrix connector) are not part of it.

**There is no access control.** any-rag, any-sdd and any-skills run without a login: whoever reaches them may read, change and approve everything. any-secrets cannot run that way, so it gets [Dex](https://dexidp.io/), a small login service, with one user whose password lies in your folder. Keep the cluster on your own machine, put no real data or secrets in it, and delete it when you are done.

## You need

- A container runtime that minikube can use, such as Docker, with 4 GB of memory and 2 CPUs to spare. The idle setup took about 1.8 GB.
- [minikube](https://minikube.sigs.k8s.io/), `kubectl` and Helm 3.8 or newer.
- `age-keygen` from [age](https://github.com/FiloSottile/age) 1.3 or newer, `gpg`, `htpasswd` (package `apache2-utils` or `httpd-tools`), `openssl`, `curl`, `jq` and `git`.

It was tried on Linux only.

## Install

Start in an empty folder:

```sh ci
git clone https://github.com/damnedmaker/any-stack-docs.git
cd any-stack-docs/trial
minikube start -p any-trial --cni=cilium --container-runtime=containerd --memory=4g --cpus=2 --keep-context
./up.sh
```

The cluster needs the Cilium network layer from its creation on: the session operator, a later step, does not run without it. [up.sh](https://github.com/damnedmaker/any-stack-docs/blob/main/trial/up.sh) makes all keys and passwords on your machine, keeps them in `keys/` (ignored by git), and installs PostgreSQL, the three charts and any-secrets with Dex. any-secrets has a [manifest of its own](https://github.com/damnedmaker/any-stack-docs/blob/main/trial/any-secrets.yaml) instead of its chart, because Dex without TLS has to share its pod. You can run `up.sh` again after a failure.

Behind a proxy, add the address that `minikube ip -p any-trial` prints to `NO_PROXY`.

## One call to each server

[call.sh](https://github.com/damnedmaker/any-stack-docs/blob/main/trial/call.sh) calls one MCP tool over a port-forward, as an agent would. Store a note in any-rag:

```sh ci
./call.sh rag ingest '{"collection":"docs","path":"hello.md","content":"# Hello\n\nThe trial works."}'
```

Create a spec in any-sdd:

```sh ci
./call.sh sdd spec_create '{"name":"first-spec","title":"First spec"}'
```

List the skills of any-skills, none so far:

```sh ci
./call.sh skills skill_list
```

Let any-secrets generate a password. No answer ever holds its value:

```sh ci
./call.sh secrets secret_generate '{"name":"demo-database","keys":{"password":{}}}'
```

Then `file_edit` can put it, encrypted, into a file:

```sh ci
./call.sh secrets file_edit '{"create":true,"content":"app: {}\n","edits":[{"op":"set","path":["app","password"],"secret":"demo-database","key":"password"}]}'
```

The call passes the file text directly. In a real installation an agent gets a one-time upload link instead; links need an https address, so **they do not work in this trial**.

## Connect your agent

Keep a port open in a terminal of its own for each server you want, for example any-sdd:

```sh
kubectl --context any-trial -n any-trial port-forward service/any-sdd 7001:8080
```

Then tell the agent, here Claude Code:

```sh
claude mcp add --scope user --transport http any-sdd-trial http://127.0.0.1:7001/mcp
```

`--scope user` registers it for every folder you work in; without it, Claude Code registers it for the current folder only.

any-rag (`service/any-rag`) and any-skills (`service/any-skills`) work the same way on other ports. any-secrets wants a token of Dex, which `call.sh` fetches by itself; connecting an agent to it is not part of this trial.

## Remove it

This deletes all data. The files any-secrets encrypted still open with `keys/pgp-private.asc`: if you want to keep them, first copy that file to a place outside `keys/`.

Then run this in `any-stack-docs/trial`, the folder that holds `keys/`. In any other folder it leaves `keys` alone and says so.

```sh
minikube delete -p any-trial
if [ -f up.sh ] && [ -f dex.yaml ]; then rm -rf keys; else echo "keys not removed: run this in any-stack-docs/trial" >&2; fi
```

If you connected Claude Code, remove that too, under each name you added:

```sh
claude mcp remove any-sdd-trial
```

For an installation that others use, see [start small, go big](adoption.md) and the [security model](security.md).
