# Worker A — Tier1 P0 collect: Deribit, Upbit, Crypto.com

Collected 2026-12-23. Local files only, no PR. Vendor spec used where it exists
(source truth, provenance in each file header); otherwise authored mechanically
from official docs, gaps marked, no invented endpoints.

## Counts (validated: YAML parse OK, all internal `$ref`s resolve)

| File | Kind | Source type | Paths/Ops | Channels | Version |
|---|---|---|---|---|---|
| `asset/deribit_rest_openapi.yaml` | OpenAPI 3.0.0 | **vendor** JSON→YAML lossless | 187 paths / 187 ops | — | info 2.1.1 |
| `asset/deribit_ws_asyncapi.yaml` | AsyncAPI 3.0.0 | **vendor** JSON→YAML lossless | — | 43 | info 1.0.0 |
| `asset/upbit_rest_openapi.yaml` | OpenAPI 3.0.3 | authored merge of vendor per-endpoint fragments (40 pages) | 36 paths / 40 ops | — | docs v1.2.2 |
| `asset/upbit_ws_asyncapi.yaml` | AsyncAPI 3.0.0 | authored from official tables | — | 7 | docs v1.2.2 |
| `asset/cryptocom_rest_openapi.yaml` | OpenAPI 3.0.3 | **vendor** YAML unmodified | 96 paths / 96 ops | — | info 1.0.0 |
| `asset/cryptocom_ws_asyncapi.yaml` | AsyncAPI 3.0.0 | authored conversion of vendor per-channel fragments (12) + authored schema lists (11 private) | — | 23 | 1.0.0 |

## Deribit

- Provenance: https://docs.deribit.com/specifications/deribit_openapi.json ,
  https://docs.deribit.com/specifications/deribit_asyncapi.json
  (index: https://docs.deribit.com/llms.txt). Also vendor: starbase + upcoming
  specs exist there — not collected (out of scope, GAP if needed).
- Shape: JSON-RPC 2.0 methods modelled as OpenAPI paths (`public/*`, `private/*`);
  same methods over HTTP REST and WS. No `securitySchemes` in vendor spec.
- Auth: `public/auth` OAuth-style token (client_credentials / client_signature /
  refresh_token), scopes account/trade/wallet/block_trade/block_rfq `:read|:read_write`;
  private methods need bearer token. Source: https://docs.deribit.com/articles/json-rpc-overview
- Testnet: `https://test.deribit.com/api/v2`, `wss://test.deribit.com/ws/api/v2`
  (separate account/keys). Production `https://www.deribit.com/api/v2`,
  `wss://www.deribit.com/ws/api/v2`.
- **GAP**: vendor REST `servers[]` lists only testnet; production server not added
  (vendor purity) — collector/converter must override.
- Deprecated check: no deprecated operations; 3 deprecated fields
  (estimated liquidation price `[DEPRECATED]` always null; future-type field;
  api-key `is_default` field). Legacy Thunder/FIX retirement 2027-02-02 noted in
  docs index — FIX not collected.

## Upbit (Global: SG/ID/TH)

- Provenance: https://global-docs.upbit.com/llms.txt and per-endpoint
  `reference/*.md` pages (full list in `x-provenance.merged_from`).
  No single vendor OpenAPI file found: `global-docs.upbit.com/openapi.json` → 404
  (checked 2026-12-23); official SDKs exist (github.com/upbit-official) but no
  published spec file found. Each reference page embeds a self-contained OpenAPI
  JSON fragment — merged mechanically.
- **GAPs**: Korea (`docs.upbit.com/kr`, KRW, `api.upbit.com`) not included;
  `travelrule-guide` page had no fragment (guide only; its 3 verify/list endpoints
  are included); `Error` schema differed across 24 pages (kept first, conflicts
  listed in `x-provenance.conflicts` — check before codegen); examples SGD-based.
- Servers: SG `https://sg-api.upbit.com`, ID `https://api.upbit.co.id`,
  TH `https://th-api.upbit.com`. WS `wss://{region}-api.upbit.com/websocket/v1`
  (+`/private`); ID public `wss://api.upbit.co.id/websocket/v1`.
  **Conflict GAP**: ID private WS host is `id-api.upbit.com` per api-overview but
  `api.upbit.co.id` per announcement page.
- Auth: JWT `Authorization: Bearer`, HS512 recommended, payload
  `access_key`+`nonce` (+`query_hash` SHA-512 + `query_hash_alg` when params),
  IP allowlist (≤10 IPs/key), scoped permissions. Public quotation = no auth.
  Source: https://global-docs.upbit.com/reference/auth
- Testnet: **none found** in official global docs (no sandbox/testnet; only
  `POST /v1/orders/test` order-test endpoint). Funded regional account + KYC
  needed for private; zero-balance exercise limited to public + order-test.
- WS channels (7): ticker, trade, orderbook, candle.{unit} (public);
  announcement, myOrder, myAsset (private). Request = JSON array
  `[{ticket},{type,...},{format}]`. **GAP**: authored schemas simplify types
  (Double→number, List→array<string>), nested objects not fully modelled,
  SIMPLE-format abbreviations kept as `x-abbreviation`.
- Deprecated check: `market.order_types` deprecated (use bid_types/ask_types);
  order price unit fields deprecated; one-time withdrawal limit deprecated;
  WS trading-suspension/market-warning fields deprecated-ignore. Old auth forms
  (urlencoded body, JWT `query` field) deprecated since 2022-03.

## Crypto.com Exchange v1

- Provenance REST: https://exchange-developer.crypto.com/exchange/v1/openapi/exchange-openapi.generated.yaml
  (the file official `crypto-com/cdcx-cli` fetches at runtime; fetcher:
  github.com/crypto-com/cdcx-cli `crates/cdcx-core/src/openapi/fetcher.rs`).
  Sibling `exchange-schema.generated.yaml` exists — not needed, refs are internal.
- Provenance WS: https://exchange-developer.crypto.com/exchange/v1/llms.txt →
  `docs/api/websocket/ws-channel-*.md` (23 channels: 9 market + 14 user).
  No vendor AsyncAPI found. 12 pages embed vendor OpenAPI fragments (converted);
  11 private user pages have no fragment (authored from official schema lists,
  nesting flattened — **GAP**).
- **GAP**: WS command methods not modelled as channels: subscribe/unsubscribe/
  heartbeat/respond-heartbeat, `public/auth`, cancel-on-disconnect, and
  `private/*` trading over WS user API (33 pages listed in
  `x-provenance.ws_command_pages_not_modelled`). FIX API not collected.
  DCM / dcm-margined / institutional variants exist on same host — out of scope.
- Auth: private = `api_key` + `sig` (HMAC-SHA256 over
  `method+id+api_key+sorted-params+nonce`, hex) + `nonce` ms; WS user needs
  `public/auth` once per connection. Public market = no auth.
- Testnet/UAT: REST `https://uat-api.3ona.co/exchange/v1`,
  WS `wss://uat-stream.3ona.co/exchange/v1/{market,user}`.
  Production `https://api.crypto.com/exchange/v1`,
  `wss://stream.crypto.com/exchange/v1/{market,user}`.
- Deprecated check: no deprecated REST operations in vendor spec; info text
  notes Mass Quote deprecation (DCM institutional) and FIX legacy messages
  (35=H/35=AF deprecated, 35=UA/35=CQ scheduled) — FIX out of scope.
  Spot v2/v2.1 superseded by Exchange v1.

## Validation

YAML parse: 6/6 OK. OpenAPI paths: deribit 187, upbit 36 (40 ops), cryptocom 96.
AsyncAPI channels: deribit 43, upbit 7, cryptocom 23. Internal `$ref`
resolution: 0 missing in all 6 files. No live/private calls made; no endpoints
invented — every path/channel traces to a provenance URL above.
