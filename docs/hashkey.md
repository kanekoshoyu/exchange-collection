# HashKey — exchange-collection enrichment (W1-09)

Verified **2026-12-22** against official docs https://docs.hashkey.com/hk
(no official machine-readable OpenAPI/AsyncAPI exists; hand-maintained).
Base: `~/workspace/exchange-collection-fix-c` patch (prod server first,
`/qoute/`→`/quote/` typo fixed, WS prod public/private labels un-swapped).
This worker enriched/fixed on top. Local commit only, no PR — collector
merges into ONE PR. Clone blocker known (collector-side).

## Four numbers (proposal counting rule)

| Metric | Value |
|---|---|
| REST paths / operations | **35 paths / 40 ops** (OpenAPI 3.0.1) |
| WS channels | **1 AsyncAPI channel** (`/`) carrying **4 public topics** (kline_*, realtimes, trade, depth incl. mergedDepth/diffMergedDepth) + **3 private event types** (account, order, ticket) + ping/pong; 13 messages, 8 servers |
| Schema completeness | **100% typed properties** (REST 590/590, WS 155/155); REST ops with typed 200 body 36/40 (ping + listenKey PUT/DELETE + orderTest return bare 200 per docs) |
| Last verified | **2026-12-22** (docs + live public probe) |

Depth: **Layer 1 complete for HK spot** (klines/depth/trades/ticker,
order/cancel/batch, balance/account). Layer 2 partial (wallet, fiat,
whitelist, transfer, VIP present; sub-account query family, Earn,
MarketPlace RFQ, webhook subscriptions not yet modelled). Layer 3 not done.

## Hosts — production vs sandbox (official, get-started + websocket pages)

| Surface | Production | Sandbox |
|---|---|---|
| REST | `https://api-pro.hashkey.com` | `https://api-pro.sim.hashkeydev.com` |
| WS public V1 | `wss://stream-pro.hashkey.com/quote/ws/v1` | `wss://stream-pro.sim.hashkeydev.com/quote/ws/v1` |
| WS public V2 | `wss://stream-pro.hashkey.com/quote/ws/v2` | `wss://stream-pro.sim.hashkeydev.com/quote/ws/v2` |
| WS MarketPlace | `wss://stream-pro.hashkey.com/mp/ws/v1` | `wss://stream-pro.sim.hashkeydev.com/mp/ws/v1` |
| WS private | `wss://stream-pro.hashkey.com/api/v1/ws/{listenKey}` | `wss://stream-pro.sim.hashkeydev.com/api/v1/ws/{listenKey}` |
| FIX | `fix-gateway.hashkey.com` | `fix-gateway.sim.hashkeydev.com` |

Multi-site: market data takes optional `site` (default `HK`); enums differ
per endpoint in official docs (most quote/WS: `HK|MENA|BMA`; klines REST,
depth/merged, WS kline: `HK|MENA`) — modelled as documented, not unified.
Pushes carry lowercase `site` (`hk|mena|bma`). MENA merged into HK platform
2026-06/07 (api-glb → api-pro); legacy MENA spot paths undocumented.

## Auth

- Header `X-APIKEY` = access key (case-sensitive). Public market data: no
  signature (`security: []` on those 10 ops; global `ApiKeyAuth` otherwise).
- Signed: millisecond `timestamp` + `signature` (query or body),
  `recvWindow` default 5000 ms. Two modes by key creation:
  **HMAC-SHA256** hex over `totalParams` (query string + body) with secret
  key; **Ed25519** (self-generated, PEM public key uploaded) over UTF-8
  `totalParams`, Base64 recommended (percent-encode `+/=`) or Hex.
- Private WS: listenKey in URL path — `POST /api/v1/userDataStream`
  (60 min), `PUT` reset (every ~30 min), `DELETE` close.
- Heartbeat: public client ping ~10 s; private server ping 30 s, client
  pong same timestamp, 60 min idle closes.
- Rate limits: 5 req/s query, 20 req/s order per key (unless stated);
  429 → stop, continued abuse → 418 IP block. API key idle 90 days → off.

## What this worker changed (on top of fix-c)

REST (`asset/hashkey_rest_openapi.yaml`):
1. `components.securitySchemes.ApiKeyAuth` + global security + `security: []`
   on 10 public ops; auth/rate-limit/FIX summary in `info.description`.
2. Removed bogus REST path `POST /quote/ws/v1` (that is the WS endpoint).
3. Added `PUT`/`DELETE /api/v1/userDataStream` (listenKey reset/close);
   fixed `listenkey`→`listenKey`, timestamp type string→int64.
4. Added `POST /api/v1.1/spot/batchOrders` (unified endpoint, 2026-06-16).
5. Klines `interval` enum was only `1m` → full official set
   (1m…1M). `site=BMA` added where HK docs list it (depth, trades,
   ticker/price). depth/merged `scale` corrected (was fake 0–5).
6. Live-probe drift fixes: `exchangeInfo?symbol=` returns bare
   SingleSymbol (now `oneOf`), `serverTime` is a string live.
   `contracts[]` items typed (exchangeId/symbol/status/multiplier).

WS (`asset/hashkey_ws_asyncapi.yaml`):
7. Registered V2 public + MarketPlace servers (prod+sandbox, 8 total),
   labelled not-yet-modelled. Depth topics `mergedDepth`/
   `diffMergedDepth` + `params.dumpScale`. Kline `site` → `HK|MENA`.
   Push `site` field added to 4 public payloads. Heartbeat/auth in info.

## FIX registry row

| Field | Value |
|---|---|
| Provided | **Yes — Omnibus institutional clients only** (apply via account manager; sandbox account via api@hashkey.com per docs) |
| Version | **FIX 4.4 and 5.0 SP2** |
| Gateways | Trading (order entry/executions), Drop-Copy (read-only monitoring), Market Data (order book bid/ask) |
| Hosts | prod `fix-gateway.hashkey.com`, sandbox `fix-gateway.sim.hashkeydev.com` (ports/dictionary: **未确认** — not on public pages checked) |
| Dictionary source | https://docs.hashkey.com/hk/en/fixapi (message pages e.g. MDIncrementalRefresh exist; no downloadable dictionary found) |
| Verified | 2026-12-22 |

## Other protocols / surfaces (registered, not modelled)

- **Futures/perpetuals**: contracts listed in HK `exchangeInfo`, but futures
  trading REST (`/api/v1/futures/*` GLB, `/api/v2/futures/*` UAE: order,
  batch, leverage, margin, positions, balance, funding, risk limit) is
  documented under glb/uae sites, not hk — **未确认** whether HK-site keys
  can trade futures. WS `markPrice` topic exists (futures). Not in spec.
- **Webhooks**: `POST/DELETE /api/v1/webhook/subscriptions`
  (depositOrders/withdrawOrders/withdrawalAddressVerify; Ed25519-signed
  pushes, `X-Signature`) — documented, not modelled.
- **Earn channel** (`/api/v1/earn/*`), **MarketPlace RFQ**
  (`/api/v1/market-place/*` + `rfqs` WS topic), **sub-account** query
  family — documented, Layer 2/3, not modelled.

## Validation (2026-12-22)

- Both files parse as YAML; local `$ref`s REST 102 + WS 51, **0 unresolved**.
- Live public probe (prod, no auth): `GET /api/v1/time` 200,
  `/api/v1/ping` 200 `{}`, `/quote/v1/depth?symbol=BTCUSD&limit=2` 200
  `{t,b,a}` shape matches schema, `/api/v1/exchangeInfo` 200 (drift above
  fixed from this probe). Sandbox REST probe hit Cloudflare challenge page
  from this egress — sandbox liveness **未确认** by probe, hosts are as
  documented. Private endpoints not tested (no account/keys, by design).
- No codegen compile run (collector-side gate); OpenAPI 3.0.1 / AsyncAPI 3.0.0.

## Gaps / 未确认

1. Futures trading surface (above) — biggest gap; needs site-scope decision.
2. WS V2 subscription shape (`params.symbol`, `params.klineType`) and
   MarketPlace `rfqs` messages registered as servers only, not modelled.
3. Sub-account, Earn, MarketPlace RFQ REST, webhook subscriptions unmodelled.
4. `brokerFilters[]`/`options[]` items still free objects (docs: not in use).
5. FIX ports, dictionary file, session rules 未确认 (institutional docs).
6. Response `site` fields on REST market data not added to schemas.
7. Sandbox probe blocked by Cloudflare from agent egress; re-probe collector-side.

Collector: copy `asset/*` over collection `asset/`; README doc link →
https://docs.hashkey.com/hk (retire hashkeypro-apidoc.readme.io).
