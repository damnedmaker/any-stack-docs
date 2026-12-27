#!/usr/bin/env bash
# Run the image and fetch the health path, the start page and a picture.
# Usage: scripts/smoke-image.sh IMAGE
set -euo pipefail
cd "$(dirname "$0")/.."
image=${1:?usage: smoke-image.sh IMAGE}
id=$(docker run -d --read-only --tmpfs /tmp -p 127.0.0.1:18080:8080 "$image")
trap '[ $? = 0 ] || docker logs "$id" >&2; docker rm -f "$id" >/dev/null' EXIT
base=http://127.0.0.1:18080
curl -sSf --retry 10 --retry-delay 1 --retry-all-errors "$base/healthz" >/dev/null
curl -sSf "$base/" | grep '<h1' >/dev/null
read -r repo _ file < <(grep -v '^#' images.lock)
curl -sSf -o /dev/null "$base/images/$repo/$file"
echo "smoke ok"
