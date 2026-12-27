#!/usr/bin/env bash
# Fetch the pictures of images.lock and the Mermaid bundle from public GitHub
# repositories at pinned commits into static/, so the site serves them itself.
set -euo pipefail
cd "$(dirname "$0")/.."

get() { # repository, commit, path in the repository, destination
  curl -sSfL --retry 5 --retry-all-errors --create-dirs -o "$4" "https://raw.githubusercontent.com/szymonrychu/$1/$2/$3" ||
    { echo "fetch: missing $1 $2 $3" >&2; exit 1; }
}

rm -rf static/images static/vendor
while read -r repo sha file; do
  case $repo in '' | \#*) continue ;; esac
  get "$repo" "$sha" "docs/images/$file" "static/images/$repo/$file"
done <images.lock

# Mermaid (MIT) as vendored by any-sdd.
sdd=d15ea6bc798fa26d629bf8865955c587a3fd7757
get any-sdd "$sdd" internal/web/static/mermaid.min.js static/vendor/mermaid.min.js
get any-sdd "$sdd" internal/web/static/mermaid.LICENSE static/vendor/mermaid.LICENSE
echo "bf855332d909c8a5ec994c173e012110dea009ff1fc5d562cd736a76d4971bc5  static/vendor/mermaid.min.js" | sha256sum -c --quiet
