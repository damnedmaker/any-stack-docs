# Try it on minikube

any-rag, any-sdd, any-skills and any-secrets with their database, on one machine, for one person. Then the [session operator](projects/session-operator.md), with sessions that answer. It takes the newest release of each. The Matrix connector is not part of it.

**There is no access control.** any-rag, any-sdd and any-skills run without a login: whoever reaches them may read, change and approve everything. The operator's API wants a token, which the scripts read from the cluster. any-secrets cannot run without a login, so it gets [Dex](https://dexidp.io/), a small login service, with one user whose password lies in your folder. Keep the cluster on your own machine, put no real data or secrets in it, and delete it when you are done.

## You need

- A container runtime that minikube can use, such as Docker, with 4 GB of memory and 2 CPUs to spare. The memory servers took about 1.8 GB when idle. With the operator and two sessions, and without any-secrets, the node took about 2.3 GB.
- [minikube](https://minikube.sigs.k8s.io/), `kubectl` 1.31 or newer and Helm 3.8 or newer.
- For the operator part, an x86-64 machine: the operator and session wrapper images are built for amd64 only.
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

The cluster needs the Cilium network layer from its creation on: the session operator does not run without it. [up.sh](https://github.com/damnedmaker/any-stack-docs/blob/main/trial/up.sh) makes all keys and passwords on your machine, keeps them in `keys/` (ignored by git), and installs PostgreSQL, the three charts and any-secrets with Dex. any-secrets has a [manifest of its own](https://github.com/damnedmaker/any-stack-docs/blob/main/trial/any-secrets.yaml) instead of its chart, because Dex without TLS has to share its pod. You can run `up.sh` again after a failure.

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

## A session that answers

[operator.sh](https://github.com/damnedmaker/any-stack-docs/blob/main/trial/operator.sh) installs the session operator, an S3 bucket for its history and two pools of sessions:

```sh ci
./operator.sh
```

If you installed the trial from an earlier version of this page, it has no database for the operator: [remove it](#remove-it) and install again.

Send a message to a session of the pool `stand-in`. A pod starts, Claude Code runs in it, and [ask.sh](https://github.com/damnedmaker/any-stack-docs/blob/main/trial/ask.sh) prints the answer:

```sh ci
./ask.sh stand-in 'Hello'
```

**The stand-in is not a model.** It is [a short script](https://github.com/damnedmaker/any-stack-docs/blob/main/trial/model.py) that answers every message with the same fixed text, so it needs no account and costs nothing. It shows that a message reaches a session and an answer comes back, and nothing about what an agent can do. These sessions are not connected to the memory servers.

### With your own API key

The pool `own-key` asks the Anthropic API instead, **which costs money on your account**. Run this, paste an API key, then press Ctrl-D twice, without Enter. The terminal shows what you paste.

```sh
kubectl --context any-trial -n any-trial-sessions create secret generic own-key --from-file=token=/dev/stdin
./ask.sh own-key 'Say hello'
```

This path was not tried with a real key.

The key goes into a Secret of your cluster. A proxy beside the agent adds it to its requests; the agent cannot read it, but it can spend your credential through the allowed host: sessions run with permission prompts switched off, and an idle session lives for an hour by default. Remove the key when you are done, and all sessions, the stand-in's too:

```sh
kubectl --context any-trial -n any-trial-sessions delete secret own-key
kubectl --context any-trial -n any-trial-sessions delete sessions --all
```

## Demo data

Optional: [demo.sh](https://github.com/damnedmaker/any-stack-docs/blob/main/trial/demo.sh) loads a few invented documents into any-rag, a spec with a task and an open decision into any-sdd, and a skill into any-skills. Leave it out to keep them empty.

```sh ci
./demo.sh
```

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
