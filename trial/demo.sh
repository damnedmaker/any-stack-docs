#!/usr/bin/env bash
# Load demo data into any-rag, any-sdd and any-skills of the trial. All of it is
# invented. Leave it out if you want empty servers. Safe to run again, but it skips
# a spec that exists: a task or decision that a stopped run left out stays out.
set -euo pipefail
cd "$(dirname "$0")"

document() { # path, text
  ./call.sh rag ingest "$(jq -cn --arg path "$1" --arg content "$2" \
    '{collection: "docs", path: $path, content: $content}')" >/dev/null
}
document demo/opening-hours.md '# Opening hours

The invented Lighthouse Bakery opens Tuesday to Sunday from 7 to 13. Monday is closed.'
document demo/orders.md '# Cake orders

A cake of the invented Lighthouse Bakery is ordered three days ahead. A deposit of 10 coins confirms it.'
document demo/oven.md '# Oven

The invented stone oven takes 45 minutes to heat. Bread goes in before cakes.'

./call.sh sdd spec_get '{"spec":"demo-order-reminder"}' >/dev/null 2>&1 || {
  ./call.sh sdd spec_create '{"name":"demo-order-reminder","title":"Demo: remind about cake orders"}' >/dev/null
  ./call.sh sdd task_create '{"spec":"demo-order-reminder","title":"List the orders that are due tomorrow"}' >/dev/null
  ./call.sh sdd decision_add '{"target":"demo-order-reminder","question":"When is the reminder sent?","options":["The evening before","The same morning"],"recommended":0}' >/dev/null
}

./call.sh skills skill_get '{"name":"demo-take-a-cake-order"}' >/dev/null 2>&1 || {
  # The category may be there from a run that stopped half way.
  ./call.sh skills category_create '{"name":"demo"}' >/dev/null 2>&1 || true
  ./call.sh skills skill_put "$(jq -cn --arg markdown '# Take a cake order

1. Ask for the day, which has to be three days ahead or more.
2. Ask for the deposit of 10 coins.
3. Write the order down.' '{name: "demo-take-a-cake-order", category: "demo", markdown: $markdown,
    description: "Demo: take a cake order for an invented bakery"}')" >/dev/null
}

echo "Demo data loaded: documents under demo/ in the collection docs, the spec demo-order-reminder, the skill demo-take-a-cake-order."
