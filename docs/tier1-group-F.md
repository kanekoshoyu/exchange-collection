# Exchange-collection Tier-1 P1 — Worker F

Date: 2026-12-23 HKT. Worker output only: files in `asset/`, no PR.
Brief: BTCTurk (`btcturk`), WhiteBIT (`whitebit`), Phemex, BitMEX
(`bitmex`), Bitnomial, Derive, Phoenix Perp (`phoenix`). Official vendor
spec where published, else authored from official docs; nothing invented;
deprecated excluded.

**Result: 6 of 7 venues collected (12 files). BitMEX excluded — dead
(see below).**

## Counts

| Venue | REST file | Paths / ops | WS file | Channels / ops | Kind |
|---|---|---|---|---|---|
| btcturk | `btcturk_rest_openapi.yaml` (3.0.3) | 18 / 19 | `btcturk_ws_asyncapi.yaml` (3.0.0) | 12 / 13 | authored |
| whitebit | `whitebit_rest_openapi.yaml` (3.0.3) | 147 / 147 | `whitebit_ws_asyncapi.yaml` (3.0.0) | 1 (`/ws`) / 158 | vendor fragments merged |
| phemex | `phemex_rest_openapi.yaml` (3.0.3) | 77 / 86 | `phemex_ws_asyncapi.yaml` (3.0.0) | 21 / 22 | authored |
| bitmex | — | — | — | — | **excluded: ceased trading 2026-09-23** |
| bitnomial | `bitnomial_rest_openapi.yaml` (3.0.3) | 16 / 17 | `bitnomial_ws_asyncapi.yaml` (3.0.0) | 5 / 6 | authored |
| derive | `derive_rest_openapi.yaml` (3.1.0) | 144 / 144 | `derive_ws_asyncapi.yaml` (3.0.0) | 19 / 38 | vendor (WS = 2 vendor files merged) |
| phoenix | `phoenix_rest_openapi.yaml` (3.1.0) | 84 / 84 | `phoenix_ws_asyncapi.yaml` (3.0.0) | 10 / 11 | vendor REST / authored WS |

Totals: 486 REST ops, 248 WS operations across 6 venues.

SHA-256 (first 16): bitnomial REST `cb0cedbbb8bdeefd`, WS
`c244630dfa9ff574`; btcturk REST `d8925e487e4e149e`, WS
`035dc57ac724856c`; derive REST `4b36e94ebe77e8de`, WS
`9338a33646180713`; phemex REST `ccc365ca985009fc`, WS
`ccd7598daa55a01b`; phoenix REST `cffee9432a192b98`, WS
`9d88207d4269c819`; whitebit REST `bb717199e51b9bed`, WS
`3d3df99c6ca5f314`.

## Per venue — source, decisions, gaps

### BitMEX — EXCLUDED (dead, not deprecated-but-live)
Trading ceased **2026-09-23 04:00 UTC**; all exchange services ended,
login/withdrawals only. Official: https://status.bitmex.com/ and
https://support.bitmex.com/hc/en-gb/articles/38998289094557-Why-has-BitMEX-closed
(docs.bitmex.com now serves the closure notice; swagger endpoint gone).
No files produced. Collector: do not count toward tier-1/100; if a
historical spec is ever wanted it is an archive task, not collection.

### Derive — LIVE, v3 only (vendor)
Verified live 2026-12-23: `POST https://api.derive.xyz/v3/public/get_time`
→ 200 with result; `public/get_all_live_instruments` returns live
instruments. v3 migration completed Oct 2026; legacy v2
(`api.lyra.finance`) deliberately NOT collected.
- REST: vendor `https://docs.derive.xyz/openapi.json` verbatim content
  (JSON→YAML + header). JSON-RPC 2.0 methods as POST paths under
  `https://api.derive.xyz/v3` (+ testnet server in-file).
- WS: vendor `subscriptions.asyncapi.json` (15 channels) +
  `websocket.asyncapi.json` (4 WS-only channels) merged; conflicting
  components namespaced `subscriptions_*`/`websocket_*`
  (subscribe/unsubscribeRequest messages differed).
- Gap: none known. Re-downloadable; hash-diff on refresh.

### Phoenix Perp — LIVE (vendor REST, authored WS)
Verified live 2026-12-23: `GET https://perp-api.phoenix.trade/v1/view/exchange/status`
→ `{"active":true,"runningState":"active",...}`. This is the current
Phoenix Eternal perps API (Rise SDK surface), not the old Phoenix spot DEX.
- REST: vendor `https://docs.phoenix.trade/openapi/phoenix-public-api.json`
  (85 ops) minus 1 deprecated op excluded:
  `POST /v1/referral/activate` (deprecated 2026-06-30) → 84 ops.
- WS: no official AsyncAPI found; authored from
  https://docs.phoenix.trade/api/websocket.md — 9 subscription channels
  (exchange, marketStatsV2, spotCollateralStats, allMids, l2Book, fills,
  candles, traderState, twap) + control. Payloads not fully typed
  (docs give message types; field-level typing is the gap).
- Note: order placement is Solana transaction building (`/v1/ix/*`
  builders + Rise SDK signing), not custodial order entry.

### WhiteBIT — vendor fragments merged
Source: `github.com/whitebit-exchange/docs` commit `a0e4bab`
(2026-12-15), the repo behind docs.whitebit.com; specs there are the
stated single source of truth.
- REST merged: public `http-v4` (14) + private `main_api_v4` (71) +
  `http-trade-v4` collateral (48) + `address-checker` (4) + `oauth2`
  (12) = 149, minus 2 deprecated ops excluded
  (`POST /api/v4/order/oco-cancel`, `POST /api/v4/order/oto-cancel`,
  deprecated 2026-03-12) = **147**. Legacy public `http-v1` (7 ops)
  excluded as superseded by v4 (docs: "v4 is primary, v1/v2 remain for
  backward compatibility") — collector can re-add if legacy is wanted.
  Conflicting components namespaced (`schemas/FeeInfo`,
  `securitySchemes/ApiKeyAuth` differed between fragments).
- WS merged: 41 vendor AsyncAPI fragments (10 public + 31 private),
  all channel `/ws`, 158 operations, 159 messages. Deprecated host
  `wss://api.whitebit.com/ws` (deprecated 2026-09-01, stops 2027-03-01)
  excluded; current `wss://wss.whitebit.com/ws`. `orderbook_l2` is
  closed-beta/colocation-only per docs (kept, flagged in info).
  Conflicting components namespaced (BorrowRecord, PositionRecord,
  SubscriptionResponse, UnsubscribeRequest).
- Gap: regional WS hosts EU/TR/GE "not published" in docs except an EU
  host inside fragments (`api.whitebit.eu`, kept as server).

### BTCTurk — authored (TR spot venue)
No official OpenAPI/AsyncAPI found. Authored from docs.btcturk.com
(all public/private/WS pages; recent-changes ends 2024-05-06, so docs
may lag the live API). Scope = BtcTurk Kripto TR (`api.btcturk.com`,
TRY spot), **not** BtcTurk Global (`api.global.btcturk.com`, separate
newer docs at global.btcturk.com/apidoc — collector decision if Global
is wanted as its own entry; it is arguably the more modern surface).
- REST 19 ops: 8 public (incl. graph-api OHLC/kline with server
  override, `/api/v1/exchanges`) + 11 private (balances, 3 transaction
  lists, open/all/single orders, submit/cancel, deposit declarations
  list+confirm). Auth X-PCK/X-Stamp/X-Signature HMAC-SHA256.
- WS 11 model channels (401/402/422/431/432/428 public;
  423/441/451/452/453 private) + control (100/101/114/151).
- Doc conflicts flagged in-file: orderbook limit default 100 vs 25;
  submit-order `price` named in text/errors but missing from parameter
  table (included); deposit-declarations GET heading vs example path
  (example used); ticker/currency `symbol` called path param but used
  as query. Response payloads not fully typed.

### Phemex — authored (contract + spot + hedged + transfer)
No official OpenAPI/AsyncAPI found. Authored from official repo
`github.com/phemex/phemex-api-docs` (4 markdown files; repo last commit
2024-06-17 — staleness risk, site phemex-docs.github.io renders same).
86 ops by tag: contract 37, spot 19, hedged 20, transfer 10.
Parameters parsed from doc URL templates + field tables; POST order
bodies filled from the PUT create variants ("fields are the same as
above" in docs). Response payloads not fully typed.
- Deprecated excluded: spot `GET /exchange/spot/order` and
  `GET /exchange/spot/order/trades` (marked deprecated in docs).
  Hedged set-risk-limit already absent (deprecated in docs); contract
  `PUT /positions/riskLimit` kept (not marked deprecated there).
- WS hosts: current index hosts used (`wss://ws.phemex.com`,
  `wss://vapi.phemex.com/ws`, `wss://testnet-api.phemex.com/ws`);
  older markdown naming `wss://phemex.com/ws` treated as superseded.
  20 subscribe channels across contract/spot/hedged + control
  (server.ping/user.auth). `aop_v1` kept (not marked deprecated).
- Gaps: `GET /orders/active` documented only in rate-limit table
  (params undocumented); `/phemex-user/users/children` method unstated
  in docs (modelled GET, flagged); newer Phemex products since 2024
  (if any) are not in the source docs and were not invented.

### Bitnomial — authored (public REST/WS only)
No official OpenAPI/AsyncAPI found. Authored from
bitnomial.com/exchange/docs. 17 REST ops: products (4), block-trades
query/submit/confirm (3, private), hashrate index (1), funding rates
+ estimated (2), draft `/web` charts (2) + market-stats (2, flagged
draft/non-stable in-file, server `https://bitnomial.com/exchange/api`),
orders + working orders (2, private), fills (1, private). Auth
BTNL-* HMAC-SHA256 headers. WS: trade/book(+level)/block/status +
control, public, no auth documented.
- **No order entry in REST/WS** — trading is BTP binary DMA or FIX 4.4
  dropcopy (out of OpenAPI/AsyncAPI scope, like CME/CDE). REST is
  read + block-trade submission only.
- Gap: docs base URL is `.../exchange/api/v1/prod/` but funding-rate
  examples omit `/prod` (`/exchange/api/v1/funding-rates/`) — modelled
  under the stated base; verify against live before codegen reliance.
  Response payloads not fully typed (TS interfaces at x-source).

## Validation (2026-12-23)
- All 12 files parse as YAML; OpenAPI 3.1.0 ×2 (derive, phoenix),
  3.0.3 ×4; AsyncAPI 3.0.0 ×6.
- Local `$ref`s: derive 764+234, phoenix 560+21, whitebit 281+689,
  authored WS 12–43 each — **0 unresolved** in every file.
- Deprecated operations remaining: **0** in every REST file.
- Duplicate operationIds: 0.
- Live checks: Derive v3 and Phoenix status endpoints (above).
  No codegen/build run (collector-side); OpenAPI 3.1 adoption may need
  codegen support check (same caveat as coinbase/krakenfutures).

## Collector actions
1. Copy `asset/*` into collection `asset/` (12 files, 6 venues).
   Do NOT add bitmex; record it as dead/excluded in the index.
2. Decide: BtcTurk Global as separate entry? WhiteBIT legacy v1?
   Phemex docs staleness (2024) acceptable or re-verify vs live?
3. Refresh cadence: derive/phoenix/whitebit are vendor specs —
   scriptable re-download + hash diff. btcturk/phemex/bitnomial are
   hand-authored — re-check against official docs on change.
