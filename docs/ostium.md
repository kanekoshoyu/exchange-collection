# Ostium — API docs patch candidate

Checked: 2026-12-22. Status: candidate. No account created. Note: oracle/RWA perp DEX on Arbitrum — no order book; API shape differs from CLOB venues.

## Official sources
- Builder API overview: https://docs.ostium.com/api-reference/overview
- SDK overview (`@ostium/builder-sdk`, 0.11.0 per docs): https://docs.ostium.com/developer/sdk/overview
- Client configuration: https://docs.ostium.com/developer/client-modes/configuration
- Testnet: https://docs.ostium.com/developer/client-modes/testnet
- WS prices: https://docs.ostium.com/developer/builder-api/ws-prices-stream
- Submit order: https://docs.ostium.com/api-reference/orders/submit-an-order

## REST (Builder API)
- Production (Arbitrum One, chainId 42161): `https://builder.prod.bedrock.ostium.io`
- Staging/testnet (Arbitrum Sepolia, chainId 421614): `https://builder.stage.bedrock.ostium.io`
- Endpoints named in docs: `GET /v1/prices`, `GET /v1/prices/{pair}`, `POST /v1/ohlc`, `GET /v1/market-hours`, `GET /v1/depth/{pair}/quote`, `GET /v1/status`, `GET /v1/pairs`, `GET /v1/trades` (open positions), `GET /v1/orders` (history), order submission (open/close/remove-collateral, EIP-712 intent signature; 200 + status filled/reverted semantics).
- GraphQL subgraph: `https://builder.prod.bedrock.ostium.io/v1/subgraph/gn` (testnet adds `?chainId=421614`).

## WebSocket
- Price stream: `wss://builder.prod.bedrock.ostium.io/v1/prices/stream`, subscribe/unsubscribe by pair IDs, snapshot + tick messages (bid/mid/ask, market-open flags).
- Account updates stream via Arbitrum RPC log subscription in SDK (`streamAccountUpdates`, needs WS RPC URL or Alchemy key) — not a venue-hosted private WS; label as such.

## OpenAPI / AsyncAPI
- Docs say typed clients can be generated from the API document with any OpenAPI 3.1 generator. GAP: exact OpenAPI download URL not captured verbatim — collector to resolve from docs.ostium.com; no AsyncAPI found (WS documented in prose/schema snippets).

## Testnet
- Yes: `testnet: true` in SDK switches contracts/subgraph/builder API/Pimlico sponsor to Arbitrum Sepolia. GAP: faucet/test USDC funding flow not verified.

## Auth
- No API key for read endpoints named above. Writes: EIP-712 signed intent (ECDSA or ERC-1271 contract wallet), or SDK modes: private-key submit-capable vs build-only unsigned tx; delegated/gasless modes exist. Builder fee attribution `{address, feeBps 0-50}`.

## Gaps
- OpenAPI URL, rate limits, full endpoint catalogue, order types/limit-order semantics vs CLOB model, testnet funding.

## Collected 2026-12-23 (local only, no PR)
- `asset/ostium_rest_openapi.yaml` — OFFICIAL vendor: https://docs.ostium.com/api-reference/openapi.json (linked from docs llms.txt "OpenAPI Specs"). OpenAPI 3.1.0, v1.0.0, 12 paths / 13 ops (prices, depth, ohlc, pairs, market-hours, trades, orders GET+POST submit, onboard, limits, status). JSON→YAML + `x-source-*` only. Servers: prod builder.prod.bedrock.ostium.io (Arbitrum One), stage builder.stage.bedrock.ostium.io (Arbitrum Sepolia testnet).
- `asset/ostium_ws_asyncapi.yaml` — AUTHORED AsyncAPI 3.0 (no official AsyncAPI): single price-stream channel wss://…/v1/prices/stream, subscribe/unsubscribe/snapshot/tick typed from docs. Testnet WS host inferred from REST stage server — verify. Account updates = Arbitrum RPC logs in SDK, not venue WS.
- Auth: none for reads per spec; order submit EIP-712 intent. Deprecated builder.ostium.io host excluded.
- Validated: YAML parse, semver, all $refs resolve (67 refs).
