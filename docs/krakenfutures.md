# Kraken Futures (Derivatives) — exchange-collection enrichment

Verified **2026-12-22** against official docs.kraken.com. Worker patch only:
local commit, no PR/push. Base REST = official spec in
`~/workspace/exchange-collection-fix-c` (byte-for-byte official download);
this pass adds the Unified WS v2 AsyncAPI (replacing deprecated v1),
REST enrichment script, and FIX/other registry below.

## Four numbers

| Metric | Value |
|---|---|
| REST paths | **52 official / 62 ops** (`/derivatives/api/v3`) → **55 paths / 65 ops** after `enrich_rest.py` (+3 verified history/charts paths) |
| WS channels | **25** Unified WS v2 entries = 16 subscribe channels + 9 methods, 50 operations (was: 13 v1 feeds, deprecated) |
| Schema completeness | WS: 426/426 declared fields typed (100% of declared); field-coverage vs official pages is partial where `additionalProperties: true` (see gaps) — do not read as 100% coverage. REST: official typed schemas (137 component schemas in base file); % not recomputed this pass |
| Last verified | 2026-12-22 |

Depth: **Layer 1 complete** (candles/book/trades/ticker, order entry REST+WS,
positions/balances/margin/executions); **Layer 2 mostly** (transfers,
subaccounts, RFQ/quotes, leverage/PnL preferences, portfolio margining,
assignment program in REST; ledgers/preferences in WS); Layer 3 n/a.

## Files

- `asset/krakenfutures_ws_asyncapi.yaml` — **new**: AsyncAPI 3.0.0, Unified
  WebSocket v2, derivatives. Hand-authored from official
  `unified-websocket` + `unified-ws/<channel>` pages (no official AsyncAPI
  found 2026-12-22). Regenerate: `tools_build_ws.py`.
- `enrich_rest.py` — apply to official
  https://docs.kraken.com/openapi/futures-rest.yaml (OpenAPI 3.1.0, v3):
  `python3 enrich_rest.py futures-rest.yaml asset/krakenfutures_rest_openapi.yaml`
  Adds demo server, auth recipe, rate limits, Nonce scheme, and 3 verified
  paths outside `/derivatives/api/v3`: `GET /api/charts/v1/{tick_type}`,
  `GET /api/charts/v1/{tick_type}/{symbol}/{resolution}` (1m–1w),
  `GET /api/history/v3/market/{tradeable}/price`.
- Collector: replace collection WS file with the v2 file (keep v1 only as
  legacy until 2027-03-01 if desired); run enrich script on official REST.

## Hosts & auth

| Surface | Host | Auth |
|---|---|---|
| REST prod | `https://futures.kraken.com/derivatives/api/v3` | Derivatives key: `APIKey` + `Authent` headers, optional `Nonce`. Authent = b64(HMAC-SHA512(b64decode(secret), SHA256(postData+nonce+endpointPath))), postData url-encoded as sent, endpointPath from `/api/v3`. Spot keys don't work. ≤50 keys/account |
| REST demo | `https://demo-futures.kraken.com/derivatives/api/v3` | Separate demo keys; resets periodically |
| WS public | `wss://uws.kraken.com/v2/public` | None (level3 needs token) |
| WS private | `wss://uws.kraken.com/v2/private` | `params.token` per request, from Spot REST `GetWebSocketsToken` with Kraken API key + *Access WebSocket API* permission; fresh token per connection. Derivatives keys/signed challenge NOT accepted |
| WS v1 (deprecated) | `wss://futures.kraken.com/ws/v1` (+ demo host) | Signed challenge; **unavailable after 2027-03-01** |

`asset_class: derivatives` on market messages (Spot on UWS planned Q1 2027);
`balances`/`ledgers` reject `asset_class`, `preferences` doesn't require it.
Ping ≥ every 60 s. Book depth 10/25/100/500/1000 + CRC32 (top 10/side).
Rate limits: REST `/derivatives` cost 500/10 s (order ops cost 10, batch
9+size, withdrawal 100, public free); `/history` 100 tokens / 10 min pool.
Fee-schedule REST endpoints deprecated effective 2026-06-22 → Spot
`GetTradeVolume`.

WS catalog (25): book, level3, ticker, trade, ohlc, instrument, rfqs,
status, heartbeat, executions, balances, ledgers, margin, positions,
preferences, quotes + add_order, amend_order, cancel_order, batch_add
(2–15, one symbol), batch_cancel (2–50), cancel_all,
cancel_all_orders_after, set_preference, ping. Migration: v1
open_orders+fills→executions, open_positions→positions; ticker_lite,
account_log, notifications_auth, open_orders_verbose have no named v2
equivalent in the catalog (gap/unconfirmed).

## FIX / other protocols registry

| Item | Value |
|---|---|
| FIX offered | **Yes — institutional/HFT, application only** (Account Manager, IP whitelist, CompIDs/ports issued at onboarding; no public endpoint) |
| Version | FIX 4.4, Unified (Spot+Derivatives, single Spot FIX API key; Derivatives SenderCompID has DRV suffix) |
| Hosts/ports | Docs disagree: `colo-london.vip-fix.kraken.com` (Unified FIX ref) vs `eu-west-2-<shard>.vip-fix.kraken.com` (FIX intro) vs `colo-london.vip-ws.kraken.com` (llms.txt); UAT `*.vip-fix.uat.kraken.com`. **Use hostname issued at onboarding.** TCP+TLS 1.3. Derivatives ports: L2 MD 4002, Trading 4003, L3 MD 4004 (Spot 4000/4001/4005) |
| Messages (Derivatives) | NewOrderSingle D, OrderCancelRequest F, ExecutionReport 8, OrderStatusRequest H, MarketDataRequest/snapshot/incremental, InstrumentList, TradingSessionStatus; amend G = "coming soon" per FIX intro (other pages imply supported — unconfirmed). Cancel-on-disconnect, session rollover 22:00 UTC daily, per-session rate bucket, single-cancel only same session |
| Dictionary | No downloadable dictionary file found 2026-12-22; reference pages at docs.kraken.com/exchange/api-reference/unified-fix (+ unified-fix-v2/*). Registration only, no implementation |
| Other | Official Rust SDK (kraken-sdk 0.2.0, UWS derivatives), Go SDK (api-go, REST+WS), kraken-cli + MCP server. No gRPC/Protobuf found. Spot REST/WS is a separate collection entry (only `GetWebSocketsToken` crosses over) |

## Validation (2026-12-22)

- WS YAML parses; 287 `$ref`s, 0 unresolved; 25 channels/methods, 50 ops,
  29 component schemas. No AsyncAPI validator/codegen run (collector-side).
- `enrich_rest.py` tested on a synthetic OpenAPI 3.1 fixture (paths/servers
  added correctly); **not run on the full official file in this pass** —
  collector must run it and re-count (expect 55 paths/65 ops).
- No live probe / no account used.

## Gaps / unconfirmed

1. Field-level completeness for ledgers, margin wallet figures, positions
   (incl. with_margin/greeks), quotes/rfqs legs, instrument pairs,
   executions contingent/fees: typed core + `additionalProperties: true`.
2. `cancel_all_orders_after` timeout field name/semantics (release notes
   also call it `cancel_after`); batch_add order-object nesting.
3. Remaining `/api/history/v3/*` account-history endpoints (old file had 9
   history + 5 charts paths; only 3 re-verified and re-added here) and
   charts tick-types/resolutions list endpoints' exact paths.
4. FIX hostname conflict + Derivatives amend (35=G) status; no dictionary.
5. Demo UWS endpoint existence unconfirmed (demo documented for v1/REST).
6. REST schema-typed % not recomputed; official examples use some stale
   symbols (e.g. PF_BTCUSD vs live PF_XBTUSD) — trust `instrument` channel.
