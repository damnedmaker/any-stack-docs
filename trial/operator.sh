#!/usr/bin/env bash
# Add the session operator to the trial that up.sh installed: an S3 bucket, the
# operator and its sessions with a stand-in model. Safe to run again.
set -euo pipefail
cd "$(dirname "$0")"
umask 077

profile=any-trial
ns=any-trial
sessions=any-trial-sessions
chart=oci://ghcr.io/damnedmaker/charts/any-agents-session-operator

k() { kubectl --context "$profile" --namespace "$ns" "$@"; }
# Create or update an object that kubectl can generate.
put() { k create "$@" --dry-run=client -o yaml | k apply -f -; }

[ -s keys/postgres.password ] || { echo "operator.sh: run ./up.sh first" >&2; exit 1; }
for key in s3 admin gateway; do
  [ -s "keys/operator-$key.key" ] || openssl rand -hex 32 | tr -d '\n' >"keys/operator-$key.key"
done
printf 'postgres://postgres:%s@postgres.%s.svc.cluster.local:5432/any_operator?sslmode=disable' \
  "$(cat keys/postgres.password)" "$ns" >keys/db-operator.url
printf trial >keys/operator-access.key

put secret generic operator --from-file=url=keys/db-operator.url --from-file=access=keys/operator-access.key \
  --from-file=s3=keys/operator-s3.key --from-file=admin=keys/operator-admin.key \
  --from-file=gateway=keys/operator-gateway.key
k apply -f s3.yaml
k rollout status deployment/s3 --timeout=10m

version=$(helm show chart "$chart" | sed -n 's/^appVersion: *"\{0,1\}\([0-9.]*\)"\{0,1\}$/\1/p')
[ -n "$version" ] || { echo "operator.sh: no operator release found" >&2; exit 1; }
put namespace "$sessions"
helm upgrade --install any-agents-session-operator "$chart" --version "$version" --kube-context "$profile" \
  --namespace "$ns" --values operator-values.yaml --set "image.tag=$version" --wait --timeout 10m

# From here on in the namespace of the sessions.
ns=$sessions
put configmap stand-in-model --from-file=model.py
# The checksum restarts the stand-in when model.py changed.
checksum=$(openssl sha256 <model.py | awk '{print $NF}')
sed "s/VERSION/$version/; s/CHECKSUM/$checksum/" sessions.yaml | k apply -f -
k rollout status deployment/stand-in-model --timeout=10m
# The token of the pool, which ask.sh needs.
k wait --for=create secret/stand-in-token --timeout=2m

echo
echo "any-agents-session-operator $version"
echo "Installed. Ask a session: ./ask.sh stand-in 'Hello'"
