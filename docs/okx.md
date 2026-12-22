# OKX — exchange-collection enrichment (W1-02)

Verified: **2026-12-22** vs official OKX V5 docs/changelog. Worker patch only:
local commit here, **no PR/push** — collector merges ONE PR.
Base assets reused from existing collection copy (213 REST paths / 52 WS
channels); patch-a2 host/:8443 fix verified and applied, not redone blindly.

## Four numbers (proposal counting rule)

| Metric | Before | After |
|---|---|---|
| REST paths / ops | 213 / 218 | **214 / 219** (+`GET /market/books-rpi`) |
| WS channels / ops | 52 / 181 | **52 / 181** (books-rpi + bbo-rpi-tbt are arg values on existing OrderBook channel, documented there — not inflated as channels) |
| Schema completeness (typed properties / all properties) | REST 1844/1844, WS 1099/1099 | **REST 1852/1852 = 100%, WS 1101/1101 = 100%** |
| Last verified | none in file | **2026-12-22** (`info.x-audited`) |

Validation: YAML parses; $refs REST 675 / WS 729, **0 unresolved** both.
100% typed ≠ field-complete vs docs (see gaps — e.g. PlaceOrderRequest has
only 9 properties). No official OKX OpenAPI/AsyncAPI found; both files
`x-official-spec: false`, hand-maintained.

## Fixes applied

1. REST host `www.okx.com/api/v5` → `openapi.okx.com/api/v5` (paths are
   prefix-less; never `/api/v5/api/v5`). Added demo (same host +
   `x-simulated-trading: 1`), US `us.okx.com`, EEA `eea.okx.com` servers.
2. WS `:8443` removed ×3 — retired 2026-10-31 public / 2026-11-16 colo,
   wss = 443. Servers expanded 3 → 18 (prod/demo/US/US-demo/EEA/EEA-demo ×
   public/private/business).
3. Auth: REST security was 4 schemes as OR and inverted (public `/market/*`
   had auth, `/trade/*` had none; 95/218 ops). Now private prefixes
   (trade/tradingBot/copytrading/asset/fiat/users/account/subaccount/sprd)
   require all 4 headers ANDed; market/public/rubik none. Signing formula
   documented in info.description. WS Auth was wrongly `bearer JWT` → now
   login-op HMAC (`timestamp+'GET'+'/users/self/verify'`).
4. RPI (ELP retired 2026-10-31): added `GET /market/books-rpi` +
   `OrderBooksRpi` schema, `rpiTakerAccess`/`rpiPxRound` on place-order
   (REST+WS), books-rpi/bbo-rpi-tbt documented on WS OrderBook channel.
5. Provenance stamps `x-audited/x-official-spec/x-source-url` both files.
6. `protocols.yaml`: SBE + FIX registered separately (not counted).

## Auth / hosts

- REST prod `https://openapi.okx.com/api/v5`; demo same + header
  `x-simulated-trading: 1`; US `https://us.okx.com/api/v5`; EEA
  `https://eea.okx.com/api/v5`.
- Headers `OK-ACCESS-KEY/-SIGN/-TIMESTAMP/-PASSPHRASE`;
  sign = Base64(HMAC-SHA256(timestamp+method+requestPath+body, secret)),
  requestPath includes `/api/v5` + query.
- WS `wss://ws.okx.com/ws/v5/{public,private,business}` (443);
  demo `wspap.okx.com`; US `wsus/wsuspap`; EEA `wseea/wseeapap`.

## Depth level

**Layer 1 partial, Layer 2 broad, Layer 3 partial.** Market/trade/order
mainline present, but declared exclusions remain: **Trading Account**
(only 1 `/account/*` path — no balance/positions REST), Block Trading,
Financial Producer, Affiliate, Status, Announcement. So Layer 1 is NOT
complete until Trading Account is added or exclusion re-confirmed.

## Gaps (explicit, not guessed)

- Trading Account / Block / Affiliate / Status / Announcement excluded by
  design in-file; affiliate endpoints changed 2026-12-07, not added.
- Newer changelog endpoints not added (schema/path not fully verified in
  this pass): Travel Rule deposit APIs (2026-11-19), GLP v2
  `/users/glp/v2/*` (2026-09-29) + GLP performance, `POST
  /copytrade/create-sgl-link`, security-fund changes (2026-12-01;
  deprecated fields may still be in spec).
- Field-level diff vs full V5 docs not done; thin request schemas
  (PlaceOrderRequest 9 props), examples sparse, error codes not modelled.
- SBE prod go-live + private-data URL UNCONFIRMED; FIX UNCONFIRMED
  (no public official spec; secondary sources conflict) — see protocols.yaml.
- No live probe / codegen compile in this worker patch (collector gate).

## Sources (official first)

- https://app.okx.com/docs-v5/log_en/ (changelog: 8443 retirement, RPI/books-rpi 2026-07-28, bbo-rpi-tbt 2026-10-27, affiliate 2026-12-07, Travel Rule 2026-11-19)
- https://hk.okx.com/docs-v5/log_en (SBE + openapi.okx.com domain notices)
- https://tr.okx.com/docs-v5/en/ (auth headers/signing, WS hosts)
- Secondary only for FIX/SBE context; not treated as official.
