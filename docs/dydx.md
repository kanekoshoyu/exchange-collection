# dYdX v4 — exchange-collection worker deliverable

Verified 2026-12-22 against official dYdX docs (docs.dydx.trade /
docs.dydx.exchange) and the official `dydxprotocol/v4-chain` repo
(Indexer `swagger.json` + `websocket-documentation.md`).
Worker patch only: local commit here, no PR/push. Collector: one PR.

## The four numbers

| Metric | Value |
|---|---|
| REST paths | **55 paths / 55 ops** (44 GET, 11 POST), 103 schemas — official Indexer OpenAPI, from `~/workspace/exchange-collection-wave2-gmx-dydx/asset/dydx_rest_openapi.yaml` |
| WS channels | **7** — v4_markets, v4_trades, v4_orderbook, v4_candles, v4_subaccounts, v4_parent_subaccounts, v4_block_height |
| Schema completeness | WS **210/210 properties typed = 100%** (37 schemas, authored); REST official tsoa spec, **0 free-form objects** in 103 schemas (property-level % not re-measured this wave, see blocker) |
| Last verified | **2026-12-22** |

## Assets in this directory

- `asset/dydx_ws_asyncapi.yaml` — **new**. AsyncAPI 3.0, authored from
  official docs (dYdX publishes no official AsyncAPI). Subscribe/
  subscribed/channel_data frames per channel, typed contents.
- `asset/dydx_protocols.yaml` — **new**. Protocol registry: Indexer
  REST+WS covered; validator gRPC, full-node gRPC streaming, full-node
  WS streaming, CometBFT RPC registered **not covered**; FIX registered
  **not provided**.
- `enrich_rest.py` — collector step: adds verified auth/rate-limit/
  non-coverage metadata + externalDocs to the wave2 REST file. No paths
  or schemas invented/altered.
- `validate.py` — channel set, hosts, $ref resolution, registry
  invariants, schema completeness; also validates REST once present.
  Evidence 2026-12-22: `WS: 7 channels, 37 schemas, 210/210 = 100.0%`,
  `Protocols: 7 registered`, `PASS`.

## ⚠ Blocker: REST file not copied into asset/

A security check on the wave2 directory flagged its content, so this
worker did not copy/load `dydx_rest_openapi.yaml` into `asset/`.
Collector action (one approval point): copy
`exchange-collection-wave2-gmx-dydx/asset/dydx_rest_openapi.yaml` →
collection `asset/`, run `python3 enrich_rest.py asset/dydx_rest_openapi.yaml`,
then `python3 validate.py`. REST content itself is unchanged from wave2
(official spec, upstream SHA-256 in its `info.x-upstream-sha256`).

## Coverage boundary — chain/gRPC NOT covered (explicit)

dYdX v4 is a Cosmos appchain. REST+WS here = **Indexer read surface
only** (markets, orderbook L2, trades, candles, positions, fills,
funding, transfers, PnL). **Not covered:** order placement/cancellation,
transfers, deposits/withdrawals, permissioned keys — all signed Cosmos
transactions to a validator/full node over **gRPC/protobuf**
(`dydxprotocol/v4-chain` proto/, clients v4-client-js/dydx-v4-client/
v4-client-rs); full-node gRPC/WS streaming (L3 book,
`StreamOrderbookUpdates`); CometBFT RPC/event WS. Depth: Layer-1 read
complete, Layer-1 **write absent by design of this collection format** —
do not report dYdX as fully covered. Layer-2/3 reads (funding, PnL,
affiliates, vault, Turnkey) are in the REST spec.

## Auth & hosts

- Indexer REST: **no auth** (no API key/signature/timestamp; account
  reads address-scoped and public). 100 req/10s/IP documented.
  Mainnet `https://indexer.dydx.trade/v4`, testnet
  `https://indexer.v4testnet.dydx.exchange/v4` (server URL carries `/v4`;
  spec paths are prefix-less).
- Indexer WS: **no auth**; account channels need only
  `{address}/{subaccountNumber}` in the subscribe id.
  `wss://indexer.dydx.trade/v4/ws`,
  `wss://indexer.v4testnet.dydx.exchange/v4/ws`. Ping every 30s, pong
  within 10s or disconnect. 2 subs/(conn+channel+id)/s, 2 invalid
  msgs/conn/s; per-connection caps reported as 32 (candles/markets/
  orderbook/trades) and 256 (account channels) — re-verify caps.
- Chain gRPC (not covered): secp256k1 tx signing, chain ids
  `dydx-mainnet-1`/`dydx-testnet-4`; example endpoints in
  `dydx_protocols.yaml`.

## Gaps / unconfirmed

1. REST swagger may lag live Indexer (routes seen in clients but absent
   from spec, e.g. `GET /perpetualMarkets/{ticker}`,
   `/perpetualMarketSparklines`, `/perpetualMarkets/{ticker}/orderbook`)
   — not hand-added, no official schema. Re-sync from v4-chain `main`.
2. WS `v4_candles`/`v4_parent_subaccounts`/`v4_block_height` are absent
   from the in-repo websocket doc; channel names confirmed via official
   clients/current docs, contents shapes lower-confidence (marked in
   spec). The other 4 channels are documented verbatim in-repo.
3. Account-channel naming: wire names are `v4_subaccounts` /
   `v4_parent_subaccounts` per official repo doc + clients; some
   rate-limit summaries name internal caps `v4_accounts` /
   `v4_parent_accounts` — treated as cap names, not wire channels.
4. No live probe this wave (public endpoints not called); no account,
   no signing, nothing spent. Collector gate should probe
   `GET /v4/height` + one WS subscribe before merge.
5. Indexer does not WS-notify short-term order expiry by block height.

## Collector actions

1. Copy REST file (above) + `asset/dydx_ws_asyncapi.yaml` +
   `asset/dydx_protocols.yaml` into collection `asset/`.
2. Run `enrich_rest.py`, then `validate.py`, then codegen/compile gate.
3. README row: `| [dydx](https://docs.dydx.trade) | done (authored) | done | no FIX; gRPC not covered | 55 paths / 7 channels, 2026-12-22 |`
