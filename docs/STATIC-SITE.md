# Static site — daometric.com/exchange-collection

`index.html` at repo root is the whole viewer: it lists `asset/` via the
GitHub contents API and renders OpenAPI with RapiDoc / AsyncAPI via
AsyncAPI Studio. No build step; any static host works.

## Option A — GitHub Pages (simplest)
Repo Settings → Pages → Deploy from branch `main`, folder `/ (root)`.
Site appears at `kanekoshoyu.github.io/exchange-collection/`.
A path on daometric.com cannot be a CNAME (CNAME is per-hostname), so
front it with a reverse proxy / rewrite on the daometric.com host:
`/exchange-collection/*` → the Pages site (or serve this repo checkout
directly from that host and `git pull` on deploy).

## Option B — serve from daometric.com host
Clone/pull this repo on the web host and serve the repo root under
`/exchange-collection/`. The viewer fetches specs from
raw.githubusercontent.com, so the hosted copy only needs `index.html`
to stay current; asset files do not need syncing for the viewer itself.

## Notes
- GitHub contents API is unauthenticated here (60 req/h per visitor IP);
  fine for a docs viewer. If it ever bites, generate a static
  `asset/index.json` in CI and fetch that instead.
- After this PR merges, the dropdown auto-discovers all specs in asset/ (200+ venues).
