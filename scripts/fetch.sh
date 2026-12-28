#!/usr/bin/env bash
# Fetch the pictures of images.lock and the Mermaid bundle from public GitHub
# repositories at pinned commits into static/, so the site serves them itself.
# With "crds DIR" it instead writes the pinned CRDs into DIR, for manifests.py.
set -euo pipefail
cd "$(dirname "$0")/.."

# git over https, not raw downloads: those answer 503 when they limit a runner.
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export GIT_TERMINAL_PROMPT=0

get() { # repository, commit, path in the repository, destination
  local git=(git -C "$tmp/$1")
  [ -d "$tmp/$1" ] || git init -q --bare "$tmp/$1"
  "${git[@]}" cat-file -e "$2^{commit}" 2>/dev/null ||
    "${git[@]}" fetch -q --depth 1 "https://github.com/szymonrychu/$1.git" "$2" ||
    { echo "fetch: cannot fetch $1 $2" >&2; exit 1; }
  mkdir -p "$(dirname "$4")"
  "${git[@]}" cat-file blob "$2:$3" >"$4" || { echo "fetch: missing $1 $2 $3" >&2; exit 1; }
}

if [ "${1:-}" = crds ]; then
  # The newest releases when this was written: operator v0.20.0, connector v0.7.1.
  while read -r repo sha dir; do
    get "$repo" "$sha" LICENSE "$tmp/license" # any file: it fetches the commit
    files=$(git -C "$tmp/$repo" ls-tree --name-only "$sha" "$dir/")
    [ -n "$files" ] || { echo "fetch: no CRD in $repo $sha $dir" >&2; exit 1; }
    for file in $files; do
      get "$repo" "$sha" "$file" "$2/${file##*/}"
    done
  done <<'END'
any-agents-session-operator 09b9cb95b34b27d35cd779ba84d06aa2dfb91e74 config/crd
any-agents-matrix-connector 92263086a82c18fcbf30291de4413e5734b2716a charts/any-agents-matrix-connector-crds/templates
END
  exit
fi

# A name starts with a letter, digit or underscore: no option, no "..".
segment='[A-Za-z0-9_][A-Za-z0-9_.-]*'

rm -rf static/images static/vendor
while read -r repo sha file; do
  case $repo in '' | \#*) continue ;; esac
  [[ $repo =~ ^$segment$ && $sha =~ ^[0-9a-f]{40}$ && $file =~ ^$segment(/$segment)*$ ]] ||
    { echo "fetch: bad line in images.lock: $repo $sha $file" >&2; exit 1; }
  get "$repo" "$sha" "docs/images/$file" "static/images/$repo/$file"
done <images.lock

# Mermaid (MIT) as vendored by any-sdd.
sdd=d15ea6bc798fa26d629bf8865955c587a3fd7757
get any-sdd "$sdd" internal/web/static/mermaid.min.js static/vendor/mermaid.min.js
get any-sdd "$sdd" internal/web/static/mermaid.LICENSE static/vendor/mermaid.LICENSE
echo "bf855332d909c8a5ec994c173e012110dea009ff1fc5d562cd736a76d4971bc5  static/vendor/mermaid.min.js" | sha256sum -c --quiet
