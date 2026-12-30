#!/usr/bin/env bash
# Install the memory servers into the minikube profile any-trial: PostgreSQL,
# any-rag, any-sdd, any-skills, and any-secrets with Dex. Safe to run again: it
# keeps the keys in keys/ and installs the newest releases.
set -euo pipefail
cd "$(dirname "$0")"
umask 077

profile=any-trial
ns=any-trial
charts=oci://ghcr.io/damnedmaker/charts

for tool in kubectl helm openssl age-keygen gpg htpasswd curl jq; do
  command -v "$tool" >/dev/null || { echo "up.sh: $tool is not installed" >&2; exit 1; }
done

k() { kubectl --context "$profile" --namespace "$ns" "$@"; }
# Create or update an object that kubectl can generate.
put() { k create "$@" --dry-run=client -o yaml | k apply -f -; }

k get daemonset cilium --namespace kube-system >/dev/null || {
  echo "up.sh: no Cilium in the cluster: start minikube with --cni=cilium" >&2
  exit 1
}

mkdir -p keys
[ -s keys/postgres.password ] || openssl rand -hex 24 | tr -d '\n' >keys/postgres.password
[ -s keys/dex.password ] || openssl rand -hex 24 | tr -d '\n' >keys/dex.password
[ -s keys/master.key ] || openssl rand -base64 32 >keys/master.key
[ -s keys/age-trial.key ] || age-keygen -pq=false | grep AGE-SECRET-KEY >keys/age-trial.key
# The PGP key opens every file that any-secrets writes, without any-secrets.
# A missing export is written again from the key in keys/gnupg, if it is there.
if [ ! -s keys/pgp-private.asc ] || [ ! -s keys/pgp-public.asc ]; then
  export GNUPGHOME="$PWD/keys/gnupg"
  mkdir -p "$GNUPGHOME"
  gpg --batch --list-secret-keys trial@example.com >/dev/null 2>&1 ||
    gpg --batch --quiet --passphrase '' --quick-generate-key 'any trial <trial@example.com>' rsa3072 encr never
  gpg --batch --armor --export-secret-keys trial@example.com >keys/pgp-private.asc
  gpg --batch --armor --export trial@example.com >keys/pgp-public.asc
fi

put namespace "$ns"
put secret generic postgres --from-file=password=keys/postgres.password
for db in rag sdd skills secrets; do
  printf 'postgres://postgres:%s@postgres:5432/any_%s?sslmode=disable' "$(cat keys/postgres.password)" "$db" >"keys/db-$db.url"
  put secret generic "any-$db-db" --from-file=url="keys/db-$db.url"
done
k apply -f postgres.yaml
k rollout status deployment/postgres --timeout=10m

for server in any-rag any-sdd any-skills; do
  helm upgrade --install "$server" "$charts/$server" --kube-context "$profile" --namespace "$ns" \
    --values "$server.yaml" --wait --timeout 10m
done

version=$(helm show chart "$charts/any-secrets" | sed -n 's/^appVersion: *"\{0,1\}\([0-9.]*\)"\{0,1\}$/\1/p')
[ -n "$version" ] || { echo "up.sh: no any-secrets release found" >&2; exit 1; }
cat >keys/any-secrets.yaml <<CONFIG
database:
  driver: postgres
server:
  listen: 0.0.0.0:8080
  # any-secrets wants https addresses. Nothing answers these: upload links do not
  # work in the trial.
  public_url: https://any-secrets.example.test
  links_url: https://links.example.test
auth:
  oidc:
    issuer: http://127.0.0.1:5556/dex
    audience: any-secrets
    # Dex tokens carry no typ claim.
    token_type_check: none
tenancy:
  tenants:
    - name: trial
      groups: [trial]
      age_recipient: $(age-keygen -y keys/age-trial.key)
sops:
  pgp_public_keys:
    - |
$(sed 's/^/      /' keys/pgp-public.asc)
CONFIG
# Hashed once: a new hash of the same password would restart the pod at every run.
[ -s keys/dex.hash ] || htpasswd -niBC 10 trial <keys/dex.password | cut -d: -f2 | tr -d '\n' >keys/dex.hash
sed "s|HASH|$(cat keys/dex.hash)|" dex.yaml >keys/dex.yaml

put configmap any-secrets-config --from-file=config.yaml=keys/any-secrets.yaml
put secret generic any-secrets-keys --from-file=keys/master.key --from-file=keys/age-trial.key
put secret generic dex-config --from-file=config.yaml=keys/dex.yaml
# The checksum restarts the pod when the config or the Dex password hash changed.
checksum=$(cat keys/any-secrets.yaml keys/dex.yaml | openssl sha256 | awk '{print $NF}')
sed "s/VERSION/$version/; s/CHECKSUM/$checksum/" any-secrets.yaml | k apply -f -
k rollout status deployment/any-secrets --timeout=10m

echo
helm list --kube-context "$profile" --namespace "$ns"
echo "any-secrets $version"
echo "Installed. None of this has access control: keep it on your own machine."
