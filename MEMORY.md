# Memory

- 2026-12-27: Hugo with own layouts and no theme; a theme would be more code to read than the few templates.
- 2026-12-27: pictures are written in Markdown as raw GitHub addresses pinned as in images.lock, so they show on GitHub too; the build serves its own copies.
- 2026-12-27: Mermaid is fetched from the any-sdd commit that vendors it (checksum pinned): no 3 MB file here and no new download host.
- 2026-12-27: ANY_DOCS_DENYLIST is never committed, so CI skips the word search; run it locally before a merge.
- 2026-12-27: the build gets pinned files with a shallow git fetch: raw.githubusercontent.com answered 503 to CI runners, also with retries.
- 2026-12-27: the start page canvas has CSS opacity 0.25, not per-line alpha: crossing lines and points would add up and break the text contrast. Muted text (#a2adaf) would fail on it.
- 2026-12-27: the owner chose GitHub Pages at https://anystack.damnedmaker.com/ to serve the site, not a container image; no CNAME file, the custom domain is a repository setting with Actions deploys.
- 2026-12-27: hero.js sizes the bitmap from a ResizeObserver on the canvas, not on window resize only: a late style left a 344 px high bitmap stretched over the screen. It skips an unstyled canvas, whose box follows the bitmap and would grow without end at pixel ratio 2.
- 2026-12-28: manifests are checked with yq and kubeconform against CRDs fetched with git at pinned commits; kubeconform -strict closes no custom schema, so manifests.py adds additionalProperties: false itself. CEL rules are not checked.
- 2026-12-29: the review page on the homepage is any-sdd's docs/demo of a release, shown as a lazy iframe under a link: it follows light and dark and never goes stale as a screenshot would. The CSS cuts off its menu (14rem); look again when the pin moves.
- 2026-12-29: the preview frame is an exception from the start page's 100 kB budget: the check counts only demo/index.html, not the frame's stylesheet (65 kB) and font (71 kB) behind it; it is lazy and below the first screen.
- 2026-12-29: the preview frame has sandbox="": its origin is opaque, so its fonts need Access-Control-Allow-Origin, which GitHub Pages sends; a plain local server does not and shows fallback fonts.
- 2026-12-30: trial: any-secrets and Dex share a pod (own manifest, the chart takes no sidecar), Dex is a native sidecar so that it listens before any-secrets reads its discovery, and `enableServiceLinks: false` keeps Kubernetes from setting ANY_SECRETS_* variables.
- 2026-12-30: trial: age-keygen 1.4 makes post-quantum keys unless told `-pq=false`; any-secrets takes native X25519 only.
- 2026-12-30: the session wrapper image in docs/examples stays ghcr.io/szymonrychu/any-agents-session-wrapper:0.21.0 after the move to damnedmaker: that tag exists only under the old owner; change owner and tag together when the examples move to a newer release.
- 2026-12-30: GitHub disables scheduled workflows of a public repo after 60 days without activity, so the weekly trial run can stop silently.
- 2026-12-30: trial: the operator ran on minikube 1.39.0 with Cilium but without cilium-envoy (its image was not reachable where it was tried); the stand-in model is its AgentAuth endpoint, and any-rag refuses new collections without a login, so demo documents go into `docs`.
