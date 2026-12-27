#!/usr/bin/env bash
# Lint and render the chart. Needs helm only (no cluster).
set -euo pipefail
cd "$(dirname "$0")/.."
chart=charts/any-stack-docs

helm lint --strict "$chart"
out=$(helm template rel "$chart")
grep -q 'ingress: \[\]' <<<"$out" || { echo "default values must allow no ingress" >&2; exit 1; }
out=$(helm template rel "$chart" --set 'networkPolicy.ingressFrom[0].podSelector.matchLabels.app=proxy')
grep -q 'app: proxy' <<<"$out" || { echo "ingressFrom is not rendered" >&2; exit 1; }
echo "chart ok"
