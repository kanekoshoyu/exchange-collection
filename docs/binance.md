# Binance — exchange-collection worker patch

Verified **2026-12-22** against official docs. Worker patch only:
local commit in this directory, **no PR, no push**. Collector merges
into the one combined PR. Base files reused from the existing
collection asset (via patch-a/patch-a2 audit), enriched by `enrich.py`
(idempotent), checked by `validate.py`.

## Counts / depth

| Surface | Before | After | Depth |
|---|---|---|---|
| REST OpenAPI 3.0.2 | 308 paths / 332 ops | **305 paths / 323 ops** | Spot `/api/v3` 32 paths + `/sapi` 273 (v1 255, v2 15, v3 2, v4 1) |
| WS AsyncAPI 3.0.0 | 1 channel / 2 ops, 16 msgs | **18 channels / 20 ops, 21 msgs, 34 schemas** | 15 market-stream families + combined `/stream` + userData + WS-API |
| FIX | not registered | registered below (not in OpenAPI/AsyncAPI counts) | FIX 4.4 spot |
| SBE | not registered | registered below | spot SBE streams + REST/WS-API/FIX SBE responses |

Schema completeness (structural, measured by `validate.py` + count script):
- REST: 323/323 ops (100%) have response content; 322/323 (99.7%) typed
  response schema (`$ref`/properties), 1 generic; 42 component schemas;
  2,281 `$ref`s, 0 unresolved; **openapi-spec-validator PASS**.
- WS: 14/16 market-stream families have pre-existing typed payload
  schemas (87.5%); blockTrade + serverShutdown named with minimal
  schema; user-data events + WS-API methods are generic envelopes
  (field-level = gap). 128 `$ref`s, 0 unresolved. No AsyncAPI
  validator available in this environment — YAML + $ref + structure
  checked only.
- Coverage honesty: this is **spot+sapi only**. USD-M `/fapi`, COIN-M
  `/dapi`, Options `/eapi`, Portfolio Margin `/papi` = 0 paths (0%),
  separate products/specs. Freshness of the underlying snapshot is
  unknown (no date in source file); field-level diff vs current docs
  not done — re-snapshot is the collector step below.

## Fixes applied

1. Title was "Public Spot API" over 273 private sapi paths → retitled
   Spot (/api) + Wallet/SAPI (/sapi); provenance `x-source-url`,
   `x-audited: 2026-12-22`, `x-official-spec` stamped on both files.
   Official OpenAPI covers `/api/*` only (`/sapi/*` not supported
   there); `binance/binance-api-swagger` deprecated 2026-12-10 —
   re-snapshot via developers.binance.com → API Reference → product →
   Download schema, then path-diff vs 305. Legacy
   `binance-docs.github.io/apidocs/spot/en` link removed.
2. **Removed 3 retired listenKey paths** (`/api/v3/userDataStream`,
   `/sapi/v1/userDataStream`, `/sapi/v1/userDataStream/isolated`):
   retired **2026-02-20**. Replacement: WS API `session.logon` +
   `userDataStream.subscribe` (Ed25519) or
   `userDataStream.subscribe.signature` (any key type).
3. REST servers: api.binance.com, api-gcp, api1 (api1–api4 alt),
   data-api.binance.vision (market-data-only, public /api/v3 subset),
   testnet.binance.vision (**/api only, sapi NOT supported**),
   demo-api.binance.com.
4. WS split into the two real products: market streams
   (stream.binance.com:9443/:443, data-stream.binance.vision
   market-only, stream.testnet.binance.vision, demo-stream) and
   WebSocket API (ws-api.binance.com/ws-api/v3 + testnet + demo).
   Per-family channels added (aggTrade, blockTrade, trade, kline,
   miniTicker/!miniTicker@arr, ticker/!ticker@arr, rolling-window,
   bookTicker, avgPrice, partial/diff depth, serverShutdown) +
   userData + wsApi channels. Ping corrected to 20s (was 3min in
   file); 24h life, ≤1024 streams, 5 msg/s in, lowercase symbols.

## Auth / hosts

- REST/WS-API signed: header `X-MBX-APIKEY` + `signature`
  (HMAC-SHA256 / RSA / Ed25519 over query string) + `timestamp`
  (+`recvWindow`). OpenAPI `ApiKeyAuth` models the header only —
  query signing cannot be expressed as a securityScheme; documented
  in `info.description`. 313/332 original ops carried ApiKeyAuth.
- Public market data: no auth (data-api/data-stream hosts).
- FIX + SBE streams: **Ed25519 keys only**.

## Other protocols (register, do not count as OpenAPI/AsyncAPI)

- **FIX 4.4, spot only**, TCP+TLS, SNI required, QuickFIX schema in
  `binance-spot-api-docs/fix/schemas`: Order Entry
  `tcp+tls://fix-oe.binance.com:9000` (FIX_API permission), Drop Copy
  `fix-dc.binance.com:9000` (1s delayed), Market Data
  `fix-md.binance.com:9000` (FIX_API or FIX_API_READ_ONLY). Testnet
  `fix-{oe,dc,md}.testnet.binance.vision:9000`. Ports 9001/9002 =
  FIX/SBE response variants. No resend requests.
- **SBE**: market streams `wss://stream-sbe.binance.com:9443`
  (`@trade`, `@bestBidAsk`, `@depth`, `@depth20`; Ed25519 key in
  X-MBX-APIKEY, µs timestamps); REST SBE via `Accept: application/sbe`
  + `X-MBX-SBE: <id>:<version>`; WS-API SBE via `responseFormat=sbe`.
  Schemas in `binance-spot-api-docs/sbe/schemas` (pointer files
  `spot_prod_latest.xml` etc.; schema 3:5 deprecated per 2026-11
  changelog, 6-month retirement).

## Gaps (collector / next round)

1. Futures/options/portfolio-margin specs absent entirely — separate
   files per product (fapi/dapi/eapi/papi), incl. fstream WS
   (/public /market /private split, legacy decommissioned 2026-04-23).
2. Re-snapshot official spot schema (Download schema, browser flow)
   and path/field-diff vs 305; snapshot date currently unprovable.
   Candidate new endpoint seen in testnet changelog:
   `GET /api/v3/historicalBlockTrades` — verify production before adding.
3. WS field-level schemas: blockTrade, serverShutdown, user-data
   events (executionReport/outboundAccountPosition/balanceUpdate/
   listStatus), WS-API per-method params/results.
4. AsyncAPI validation with a real validator (none installed here);
   codegen compile test not run (no asset/codegen in patch dir).
5. FIX dictionary + SBE schema vendoring decision (licence: repo has
   no OSS licence, Binance product terms) — register only for now.

## Sources (official, checked 2026-12-22)

- https://github.com/binance/binance-spot-api-docs (commit 2ec5e9ca;
  rest-api.md, web-socket-streams.md, web-socket-api.md, fix-api.md,
  sbe-market-data-streams.md, user-data-stream.md, CHANGELOG.md)
- https://developers.binance.com/en/docs/products/spot/rest-api
- https://developers.binance.com/en/docs/products/spot/web-socket-streams
- https://developers.binance.com/en/docs/products/spot/web-socket-api
- https://developers.binance.com/en/docs/products/spot/faqs/market_data_only
- https://developers.binance.com/en/docs/products/spot/testnet/general-info
- https://developers.binance.com/en/docs/products/spot/CHANGELOG
  (listenKey retirement, SBE schema deprecation)
- Prior audits reused: `~/workspace/exchange-collection-patch-a/binance.md`,
  `~/workspace/exchange-collection-patch-a2/README.md`

No credentials used, no live probing, no account/spending.
