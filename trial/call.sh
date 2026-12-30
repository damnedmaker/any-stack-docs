#!/usr/bin/env bash
# Call one MCP tool of one server, over a port-forward that lasts as long as the call.
# Usage: ./call.sh rag|sdd|skills|secrets TOOL ['JSON arguments']
set -euo pipefail
cd "$(dirname "$0")"

[ $# -ge 2 ] || { sed -n '2,3p' "$0" >&2; exit 2; }
server=any-$1
tool=$2
arguments=${3:-'{}'}

log=$(mktemp)
pids=()
trap 'kill "${pids[@]}" 2>/dev/null || true; rm -f "$log"' EXIT

# forward OBJECT PORT: print the free local port that leads to it.
forward() {
  : >"$log"
  kubectl --context any-trial --namespace any-trial port-forward "$1" ":$2" >"$log" 2>&1 &
  pids+=($!)
  for _ in $(seq 100); do
    port=$(sed -n 's/^Forwarding from 127\.0\.0\.1:\([0-9]*\).*/\1/p' "$log")
    [ -n "$port" ] && return
    sleep 0.1
  done
  cat "$log" >&2
  exit 1
}

header=()
if [ "$1" = secrets ]; then
  forward deployment/any-secrets 5556
  token=$(curl -sS --noproxy '*' --fail-with-body "http://127.0.0.1:$port/dex/token" \
    -d grant_type=password -d client_id=any-secrets -d username=trial@example.com \
    --data-urlencode password@keys/dex.password -d 'scope=openid profile groups' | jq -r .access_token)
  header=(-H @-)
fi
forward "service/$server" 8080

request=$(jq -cn --arg name "$tool" --argjson arguments "$arguments" \
  '{jsonrpc: "2.0", id: 1, method: "tools/call", params: {name: $name, arguments: $arguments}}')
# The token goes to curl on its input, not as an argument that other users can see.
answer=$(if [ "$1" = secrets ]; then printf 'Authorization: Bearer %s\n' "$token"; fi |
  curl -sS --noproxy '*' --fail-with-body ${header[@]+"${header[@]}"} -H 'Content-Type: application/json' \
    -H 'Accept: application/json, text/event-stream' -d "$request" "http://127.0.0.1:$port/mcp")
sed -n 's/^data: //p; /^{/p' <<<"$answer" | jq -e '.result | select(.isError != true) | .structuredContent // .content' ||
  { echo "$answer" >&2; exit 1; }
