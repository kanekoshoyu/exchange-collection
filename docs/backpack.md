# Backpack Exchange — API docs patch candidate

Checked: 2026-12-22. Status: candidate. No account created. Note: centralized-style exchange (spot + perps), not an on-chain DEX — include only if collection scope allows.

## Official sources
- API docs: https://docs.backpack.exchange/
- Official Rust client `bpx-api-client` (docs.rs): https://docs.rs/crate/bpx-api-client/latest/source/src/lib.rs (repo backpack-exchange/bpx-api-client per docs summaries; only official client is Rust, other language SDKs community)

## REST
- Base: `https://api.backpack.exchange/`; `/api/v1/` trading/account, `/wapi/v1/` capital (deposits/withdrawals/history).
- Public: `GET /api/v1/ping|time|status|markets|market|ticker|tickers|depth|klines|trades|trades/history|markPrices|fundingRates|openInterest|assets` (per docs summary).
- Private: account, capital, collateral, positions, orders, RFQ (`POST /api/v1/rfq`, quote/accept/refresh/cancel), strategies/vaults/prediction groups named in summaries — extract exact catalogue from official docs.

## WebSocket
- `wss://ws.backpack.exchange/`; public book/trade/ticker/kline streams + private account streams (e.g. `account.rfqUpdate`); subscribe message with stream list. GAP: full channel catalogue from official docs.

## OpenAPI / AsyncAPI
- Docs are Redoc-rendered OpenAPI 3.0 (spec v1.0, ~70 paths per third-party summary). GAP: exact spec download URL not captured verbatim — collector to resolve from docs.backpack.exchange (do not guess `/openapi.json`). No AsyncAPI found; WS documented in prose.

## Testnet
- None found: no sandbox/testnet URLs (CCXT comparison Sep 2026; LumiBot guide agrees). Testing = offline fixtures + small live orders on funded account. Flag for Kimura QA.

## Auth
- Ed25519 keypair created in account settings (web only per guide): API key = base64 verifying key, secret = base64 32-byte seed.
- Signed headers: `X-API-Key`, `X-Signature`, `X-Timestamp`, `X-Window` (default 5000ms, max 60000). Signing string: `instruction=<type>` + alphabetically sorted `k=v` params + `&timestamp=<ms>&window=<window>`; each endpoint has a documented instruction name (e.g. `orderExecute`, `orderCancel`, `balanceQuery`, `withdraw`).
- Read-only key option; withdrawals need extra 2FA setup — never enable for trading keys.

## Gaps
- OpenAPI download URL + version pinning, WS catalogue, rate limits per sub-account (third-party: ~2,000/min normal, 30/min historical — verify), perp vs spot symbol conventions (`BTC_USDC`, `BTC_USDC_PERP`).

## Collected 2026-12-23 (local only, no PR)
- `asset/backpack_rest_openapi.yaml` — OFFICIAL vendor: OpenAPI 3.0 embedded as `openapi.yaml` download in https://docs.backpack.exchange/ (no standalone spec URL; llms.txt 404). 59 paths. Only edits: `info.version` 1.0→1.0.0 semver + `x-source-*` (source sha256 in file). Hybrid custodial CEX-style (spot+perp+RFQ stocks), label as such, not self-custody DEX.
- `asset/backpack_ws_asyncapi.yaml` — AUTHORED AsyncAPI 3.0 (no official AsyncAPI): 17 channels (6 private account.*, 11 public incl. kline/depth variants), SUBSCRIBE protocol + Ed25519 subscribe signature in info. Payloads envelope-typed, not field-complete.
- Auth: Ed25519 headers X-API-Key/X-Signature/X-Timestamp/X-Window (default 5000, max 600000 per current docs — stub said 60000, corrected). Testnet: none found. Deprecated: none included; old `<symbol>@<type>` stream format excluded.
- Validated: YAML parse, semver, all $refs resolve (426 refs).
