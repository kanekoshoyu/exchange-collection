# Coinbase (Advanced Trade) — exchange-collection worker asset

Verified **2026-12-22** against official Coinbase Developer docs.
Scope: **Advanced Trade** = spot + CFTC-regulated US futures. Worker patch
only: local commit, no PR/push (collector makes ONE PR; clone blocker known).
Builds on `~/workspace/exchange-collection-fix-c` (commit `a6c4ce4`), which
replaced the old v2 wallet API with the official Advanced Trade spec.

## Files

| File | What | Official source |
|---|---|---|
| `asset/coinbase_rest_openapi.yaml` | OpenAPI **3.1.0**, **45 paths / 51 operations / 385 schemas**, all 1,645 schema properties typed (**100%**; 3 empty-object response schemas are official). Enriched, see below. | https://docs.cdp.coinbase.com/api-reference/advanced-trade-api/rest-api/advanced-trade-spec.yaml — re-downloaded 2026-12-22, SHA-256 `e1edecbc…bba4b2`, 408,110 B, byte-identical to fix-c |
| `asset/coinbase_ws_asyncapi.yaml` | AsyncAPI **3.0.0**, **9 channels / 18 operations / 21 schemas / 9 messages**, 215/215 properties typed (**100%**). JSON→YAML + private-host binding (from fix-c) + notes extension. | https://docs.cdp.coinbase.com/api-reference/advanced-trade-api/advanced-trade-asyncapi.json — SHA-256 `d60f9b4c…66f`, 57,210 B |

Channels: `heartbeats, candles, status, ticker, ticker_batch, level2`
(wire `l2_data`), `market_trades, user, futures_balance_summary`
(each subscribe + stream operation).

## Enrichment this round (non-breaking; paths/schemas/channels untouched)

REST: header provenance; `info.description` (auth/hosts/sandbox/rate/depth/
out-of-scope); sandbox server added; `deprecated: true` on the 6 `/intx/*`
operations (INTX retired 2026-10-01 → Global Derivatives, below);
root `x-coinbase-interfaces` registry (FIX/other interfaces).
WS: provenance hashes; root `x-coinbase-ws-notes` (auth, rate limits,
liveness, depth, gaps, FIX).

## Hosts / auth / depth

- REST prod `https://api.coinbase.com/api/v3/brokerage`; sandbox
  `https://api-sandbox.coinbase.com` (fixed mocked responses, no auth —
  not a testnet/matching engine). Public: `/market/*` (5 ops) + `/time`,
  1s cache (`cache-control: no-cache` bypasses).
- WS public `wss://advanced-trade-ws.coinbase.com`; private
  `wss://advanced-trade-ws-user.coinbase.com` (`user`,
  `futures_balance_summary`). No sandbox WS.
- Auth: CDP API key → per-request JWT, ES256 (ECDSA P-256; Ed25519 not
  supported per auth docs), `Authorization: Bearer`, ~2 min expiry,
  claims `sub/iss=cdp/nbf/exp/uri="METHOD host path"`, header `kid`+`nonce`;
  permissions `view/trade/transfer`. OAuth2 also declared in spec.
  WS: JWT in subscribe message — required on private host, optional
  (recommended) on public channels.
- Depth: REST `product_book` `limit` param (no max documented in spec);
  WS `level2` = full-book snapshot + per-level updates
  (`new_quantity: 0` removes), no depth cap stated, no `level2_batch`.
- Limits: WS 8 connection opens/s/IP + 8 unauthenticated msgs/s/IP;
  REST per-second figure not published — honour `x-ratelimit-*` + 429.
  Co-subscribe `heartbeats`; channels close after 60–90s idle;
  `sequence_num` on every envelope for gap detection.

## FIX / other interfaces (registered, not in these files)

- **Advanced Trade: no FIX** (official FAQ: "not supported on Coinbase
  Advanced Trade").
- Coinbase **Exchange** (institutional): REST + WS + **FIX 5.0 SP2**
  order entry / market data / drop copy (FIX 4.2 order-entry gateway
  deprecated 2025-06-03). Separate collection entry if wanted.
- Coinbase **Prime**: REST + WS (`prime-websocket-asyncapi.json`) +
  **FIX 4.2**, FIX 5.0 SP2 in beta (account enablement).
- **Global Derivatives** (INTX successor, 2026-10-01): Deribit/Starbase
  **JSON-RPC 2.0**, REST `https://drb.coinbase.com/api/v2`, WS public
  `wss://streams.drb.coinbase.com/ws/api/v2`, private
  `wss://drb.coinbase.com/ws/api/v2`; official `adv-starbase-asyncapi.json`
  exists (llms.txt) — recommend separate entry, not merged here.

## Gaps / caveats

1. Official REST spec still ships retired `/intx/*` ops unflagged — flagged
   `deprecated` here; history reads may work for a limited period.
2. Official AsyncAPI lists only the public WS host — private host added
   from official docs, channels bound via `servers` refs.
3. `subscriptions` ack + `error` WS messages are prose-documented but
   absent from official AsyncAPI — not hand-authored (no fake schemas).
4. Spec `info.version` is `0.1` (REST) / `1.0.0` (WS); no tags, no
   per-status error responses (200 + `default` only, all with schemas).
5. No account used; nothing live-tested against private endpoints.

## Validation (2026-12-22)

YAML parse OK both files; all `$ref`s resolve (REST 386, WS 59, 0
unresolved); REST path/schema key sets identical to official download
(45 paths, 51 ops, 385 schemas); WS 9 channels / 18 ops / 2 servers.
`openapi-spec-validator` not installed in this environment — collector
may run it in the full gate.
