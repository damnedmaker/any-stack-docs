# any-stack-docs agent instructions

Public static website about the any projects. Read `MEMORY.md` before working.
This repository is public: no secrets, internal hostnames or private names.

## Layout

- `docs/`: all site text. Plain Markdown, no front matter, first line `# Title`,
  relative `.md` links between pages. `docs/_index.md` is the start page: its
  title and first paragraph are the first screen.
- `images.lock`: the pictures, as `repository commit file`. Write one in a page as
  `![alt](https://raw.githubusercontent.com/damnedmaker/<repo>/<commit>/docs/images/<file>)`.
  Never copy a picture into this repository.
- `images.lock` also pins any-sdd's read-only review page (`demo/`) at a release
  commit: move it to the newest any-sdd release when you move the pin. Only a link
  to exactly `https://anystack.damnedmaker.com/demo/index.html` becomes a preview
  of it: a relative one fails the build, any other form stays a plain link.
- `docs/compare/`: each page has a `Checked on YYYY-MM-DD, against version X`
  line and a link in every table row.
- `docs/examples/`: every fenced ```yaml or ```yml block in `docs/` is a
  Kubernetes manifest with a name, and `scripts/manifests.py` checks it against
  the operator and connector CRDs pinned in `scripts/fetch.sh`. Core kinds are
  not schema checked; CEL rules are not checked. Other YAML, a fragment too, goes
  in a block of another language, without an `any-agents.io` apiVersion: such a
  line outside a checked block fails.
- `layouts/`, `static/`, `hugo.toml`: the Hugo templates and style. Each page is
  also built as `index.md` next to its `index.html`, and `llms.txt` lists them all.
- `scripts/`: fetch, checks and their tests.
- `trial/`: what `docs/trial.md` installs on minikube. Its `sh ci` blocks are the
  page's own commands; keep them runnable as written, from an empty folder.
  `.github/workflows/trial.yml` runs them weekly, as one script, on what main
  holds (the first block clones it).

## Upgrade rounds

Adding a row to `docs/versions.md` is part of the maintainers' upgrade steps:
after each round of upgrades of their own cluster, add a dated row on top and
keep the last ten rows. Say under "How it was tested" only what was done.

## Commands

    mise run lint         # shellcheck
    mise run test         # the checks fail on bad input
    mise run check        # sources and manifests; ANY_DOCS_DENYLIST names a private word list
    mise run build        # fetch pictures, build public/, check links and pictures

## Deploy

A push to main that passes CI is deployed to GitHub Pages at
https://anystack.damnedmaker.com (job `deploy` in `.github/workflows/ci.yml`).
While Pages is not enabled in the repository settings the run says so and skips
the deploy. The owner enables it under Settings, Pages, Source "GitHub Actions",
then sets the custom domain `anystack.damnedmaker.com`. After that, start a new
manual run of the `ci` workflow on main (not "Re-run all jobs"). There are no
releases and no tags.
