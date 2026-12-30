#!/usr/bin/env bash
# Send one message to a session of a pool and print its answer.
# Usage: ./ask.sh stand-in|own-key 'text'
set -euo pipefail

[ $# -eq 2 ] || { sed -n '2,3p' "$0" >&2; exit 2; }
pool=$1
sessions=any-trial-sessions

log=$(mktemp)
pid=
trap 'kill $pid 2>/dev/null || true; rm -f "$log"' EXIT
kubectl --context any-trial --namespace any-trial port-forward service/any-agents-session-operator-api :8080 >"$log" 2>&1 &
pid=$!
for _ in $(seq 100); do
  port=$(sed -n 's/^Forwarding from 127\.0\.0\.1:\([0-9]*\).*/\1/p' "$log")
  [ -z "$port" ] || break
  sleep 0.1
done
[ -n "$port" ] || { cat "$log" >&2; exit 1; }

# The token of the pool goes to curl on its input, not as an argument.
token=$(kubectl --context any-trial --namespace "$sessions" get secret "$pool-token" -o jsonpath='{.data.token}' | base64 --decode)
api() { printf 'Authorization: Bearer %s\n' "$token" | curl -sS --noproxy '*' --fail-with-body --max-time 30 -H @- "$@"; }
url=http://127.0.0.1:$port/v1

id=ask-$(date +%s)-$$
sent=$(api "$url/messages" -d "$(jq -cn --arg id "$id" --arg namespace "$sessions" --arg pool "$pool" --arg text "$2" \
  '{id: $id, namespace: $namespace, pool: $pool, key: "ask", text: $text}')")
session=$(jq -r '.session // empty' <<<"$sent")
item=$(jq -r '.item // empty' <<<"$sent")

# A first message starts a pod, which pulls its images: allow ten minutes.
end=$((SECONDS + 600))
while [ "$SECONDS" -lt "$end" ]; do
  if [ -z "$session" ]; then
    session=$(api "$url/queue/$item" | jq -r '.session // empty')
  else
    turn=$(api "$url/sessions/$sessions/$session/messages" |
      jq -r --arg id "$id" '.messages[] | select(.trigger.id == $id) | .turnId // empty')
    if [ -n "$turn" ]; then
      done=$(api "$url/events?namespace=$sessions&session=$session&follow=false" | sed -n 's/^data: //p' |
        jq -cs --arg turn "$turn" 'map(select(.turn_id == $turn and (.type | test("^turn.(completed|failed|interrupted)$"))))[0] // empty')
      if [ -n "$done" ]; then
        jq -er 'if .type == "turn.completed" then .text else error("\(.type): \(.reason // "")") end' <<<"$done"
        exit
      fi
    fi
  fi
  sleep 3
done
echo "ask.sh: no answer within ten minutes; look at: kubectl --context any-trial -n $sessions get sessions,pods" >&2
exit 1
