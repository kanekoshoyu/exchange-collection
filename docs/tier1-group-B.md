# Worker B — Tier1 P0 collect: Bullish, BingX, Bitfinex

Collected 2026-12-23 (HKT). Rule applied: official vendor spec if it exists, else authored
from official docs only; nothing invented, gaps marked `GAP` in-file; deprecated excluded.
All 6 YAML files parse (PyYAML) and every local `$ref` resolves. No `deprecated: true` /
`x-deprecated: true` remains in any output.

## Counts

| Exchange | File | Source type | Paths/Channels | Operations | Version |
|---|---|---|---:|---:|---|
| Bullish | `asset/bullish_rest_openapi.yaml` | **Vendor** OpenAPI, verbatim except deprecated stripped | 76 paths | 80 | OpenAPI 3.0.3 |
| Bullish | `asset/bullish_ws_asyncapi.yaml` | **Vendor** AsyncAPI ×6, merged | 6 channels | 58 | AsyncAPI 3.0.0 |
| BingX | `asset/bingx_rest_openapi.yaml` | Authored from official docs repo | 165 paths | 176 | OpenAPI 3.1.0 |
| BingX | `asset/bingx_ws_asyncapi.yaml` | Authored from official docs repo | 7 channels | 14 | AsyncAPI 3.0.0 |
| Bitfinex | `asset/bitfinex_rest_openapi.yaml` | **Vendor fragments** merged (per-endpoint OpenAPI embedded in official docs) | 81 paths | 81 | OpenAPI 3.1.0 |
| Bitfinex | `asset/bitfinex_ws_asyncapi.yaml` | Authored from official docs | 9 channels | 28 | AsyncAPI 3.0.0 |

## Bullish

- Source: https://docs.exchange.bullish.com/api-specifications/index.html — raw spec files
  page. REST file `bullish-trading-api-488a7b097459516ea90cac17c63ef08a.yml`; WS files:
  Multi-Order Book, Anonymous Trades, Anonymous Ticks, Auction, Index Data, Private Data.
  The separate "Bullish Deprecated Features & APIs" vendor file was **excluded entirely**.
- Deprecated stripped from vendor REST: 0 operations, 5 schema fields. From vendor WS:
  2 `x-deprecated` operations (`private-data-receive-spotAccounts`,
  `private-data-receive-derivativesPositions`) + their messages.
- WS merge: channel/operation names prefixed by feed (`orderbook-data`, `private-data-data`, …);
  32 component schemas, no name collisions, schemas otherwise unchanged.
- Auth: session model, not per-request API key. `POST /v2/users/login` (ECDSA-signed) or
  `GET /v1/users/hmac/login` (HMAC) → JWT; private endpoints `Authorization: Bearer <JWT>`
  (`jwtTokenAuth`). Public market/asset endpoints unauthenticated (`security: []`).
  Private WS = Private Data feed (authenticated); public feeds unauthenticated. JSON-RPC 2.0
  subscribe/keepalivePing/unsubscribe.
- Testnet/sandbox: **yes** — API Sandbox (SimNext) `https://api.simnext.bullish-test.com/trading-api`
  (+ registered/direct variants, in spec servers), plus a security/bug-bounty sandbox.
  Production: `api.exchange.bullish.com`, `registered.…`, direct-connect `prod.access.bullish.com`.
- Gaps: none known vs vendor files. FIX API and Aggregator API exist but are out of
  REST/WS scope (not collected).

## BingX

- Source: no vendor OpenAPI/AsyncAPI file found (developers.bingx.com is a docs site, no raw
  spec download found). Authored from the official **BingX-API/api-ai-skills** repo
  `skills/*/api-reference.md` + `skills/references/{base-urls,authentication,websocket}.md`,
  commit `cbf3c943fa3b9886f6ded7754db6b284ed1d7aa6` (2026-12-21). Every operation carries
  `x-source-doc`. Strategy skills (`bingx-*`) excluded as duplicate/non-API; all 176 unique
  `METHOD /openApi/…` endpoints in the remaining references are present (verified set-equal),
  incl. spot 17 trade + 10 market, USDT-M swap 42 trade + 15 market + 5 account, Coin-M
  17 trade + 6 market, fund/spot-wallet/spot-account, copy-trade, standard, sub-account,
  agent, announcement, and 3 listenKey endpoints.
- Auth: `X-BX-APIKEY` header + `timestamp` (ms) + `signature` query param =
  lowercase hex HMAC-SHA256(secret, ASCII-sorted `key=value&…` of all params excl. signature,
  values unencoded). Public: swap/spot/cswap market + announcement (a few public endpoints
  still require `timestamp` — noted in source, not uniformly modelled). WS account streams:
  `?listenKey=` from `POST/PUT/DELETE /openApi/user/auth/userDataStream` (1h, extend ~30min).
  The source repo's `X-SOURCE-KEY: BX-AI-SKILL` header is skill-specific; **not** modelled as a
  general API requirement.
- Testnet: **yes, VST demo** — REST `https://open-api-vst.bingx.com`, swap WS
  `wss://vst-open-api-ws.bingx.com/swap-market`. Same API key/permissions as live; routing is
  by base URL only. `POST /openApi/swap/v2/trade/getVst` tops up virtual USDT (VST host only);
  `POST /openApi/swap/v2/trade/order/test` validates without creating an order.
- Gaps (marked in-file): response `data` schemas not fully schematised (envelope only; field
  tables remain in source docs); parameters modelled as query params because source tables
  don't distinguish query vs body placement (canonical form is the signed parameter string);
  WS payload field schemas not fully schematised; VST WS hosts for spot/Coin-M/account not
  verified; completeness is bounded by the api-ai-skills references — endpoints documented
  only on developers.bingx.com and absent there would be missing.

## Bitfinex

- Source: no single vendor OpenAPI file, but each official reference page embeds an
  OpenAPI 3.1 definition. Merged all 81 fragments reachable from
  https://docs.bitfinex.com/llms.txt plus the rest-public/rest-auth listings (llms.txt alone
  omits e.g. platform-status, ticker(s), book, derivatives-status, calc endpoints — those
  were fetched from the listing pages). Each operation carries `x-source-doc`. 0 deprecated
  operations in fragments.
- Auth: headers `bfx-apikey`, `bfx-nonce` (ever-increasing, ms epoch recommended),
  `bfx-signature` = hex HMAC-SHA384(secret, `/api/v2`+path+nonce+JSON body) — from the
  official authenticated-request recipe; modelled as three apiKey security schemes on
  `/auth/` paths. Public host `api-pub.bitfinex.com/v2`, authenticated `api.bitfinex.com/v2`
  (fragments don't tag per-operation server; both listed, split by `/auth/` path).
  WS auth: `{event:"auth", apiKey, authPayload:"AUTH"+nonce, authSig:HMAC-SHA384 hex,
  authNonce, dms?, filter?}` on `wss://api.bitfinex.com/ws/2`; public
  `wss://api-pub.bitfinex.com/ws/2`.
- Testnet: **no dedicated testnet/sandbox host found in official docs.** Paper-trading
  accounts exist (mentioned re Increase Position eligibility) but no separate API host or
  symbol scheme is documented in the fetched pages — treat as mainnet-host-only, paper via
  account flag, **unverified for order placement**.
- WS authored from official docs: 6 public channels (ticker, trades, book, raw book,
  candles, status), authenticated account channel (chanId 0, 13 event families), 8 inputs
  (order new/update/multi-op/cancel/cancel-multi, offer new/cancel, calc), control
  (info/ping/pong/conf/unsubscribe/error, heartbeat `[chanId,"hb"]` 15s).
- Gaps (marked in-file): WS array-payload field order not fully schematised (documented per
  channel page; lengths must not be hardcoded per vendor); WS input `details` object fields
  not fully schematised; REST response schemas are exactly as vendor fragments give them
  (often array-typed without field names — field tables are in the doc pages, not the
  fragments).

## Validation

- `yaml.safe_load` on all 6 files: OK.
- Local `$ref` resolution walk on all 6 files: 0 unresolved.
- `deprecated: true` / `x-deprecated: true` occurrences in outputs: 0.
- BingX endpoint set vs source references: set-equal (176/176, strategy skills excluded).
