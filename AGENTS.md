# any-stack-docs agent instructions

Public static website about the any projects. Read `MEMORY.md` before working.
This repository is public: no secrets, internal hostnames or private names.

## Layout

- `docs/`: all site text. Plain Markdown, no front matter, first line `# Title`,
  relative `.md` links between pages. `docs/_index.md` is the start page: its
  title and first paragraph are the first screen.
- `images.lock`: the pictures, as `repository commit file`. Write one in a page as
  `![alt](https://raw.githubusercontent.com/szymonrychu/<repo>/<commit>/docs/images/<file>)`.
  Never copy a picture into this repository.
- `docs/compare/`: each page has a `Checked on YYYY-MM-DD, against version X`
  line and a link in every table row.
- `charts/any-stack-docs/`: the Helm chart. No ingress objects or host names.
- `layouts/`, `static/`, `hugo.toml`: the Hugo templates and style.
- `scripts/`: fetch, checks and their tests.

## Commands

    mise run lint         # shellcheck
    mise run check:chart  # lint and render the chart
    mise run test         # the checks fail on bad input
    mise run check        # sources; ANY_DOCS_DENYLIST names a private word list
    mise run build        # fetch pictures, build public/, check links and pictures
    mise run image        # container image any-stack-docs:ci (needs Docker)
    mise run smoke:image  # run it and fetch the start page and a picture

## Release

Rename `## Unreleased` in `CHANGELOG.md` to `## vX.Y.Z`, add a new empty
`## Unreleased` above it and merge. CI on main, then `tag.yml`, then
`release.yml` publish `ghcr.io/szymonrychu/any-stack-docs:X.Y.Z` and the chart
`oci://ghcr.io/szymonrychu/charts/any-stack-docs` of the same version.
Do not push tags by hand.
