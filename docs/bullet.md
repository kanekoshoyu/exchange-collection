# Bullet — API collection patch

Collected: 2026-12-23. Status: candidate, not live-trading verified. No account created.
Deprecated/not-live excluded: coming-soon WS topics (`{symbol}@ticker`,
`{symbol}@kline_INTERVAL`, `tickers`) not added; staging server not pinned.

## Assets
- `asset/bullet_rest_openapi.yaml` — OFFICIAL OpenAPI 3.1.0,
  66 paths / 66 operations (official 66; deprecated removed: []).
  Source: https://tradingapi.bullet.xyz/docs/rest/openapi.json (JSON converted to YAML
  losslessly; content identical). Servers in spec: tradingapi.bullet.xyz (mainnet),
  tradingapi.mainnet.bullet.xyz (alias), tradingapi.testnet.bullet.xyz (testnet).
  sha256: `98bfc27ca69ef3219226c9e236508bc4f9462fae9a0654e89d7f4a823680e8dd`
- `asset/bullet_ws_asyncapi.yaml` — AUTHORED AsyncAPI 3.0.0, 17 channels
  (13 subscription topics + 4 WS order request-response), from official WS spec
  https://tradingapi.bullet.xyz/docs/ws/index.md (topics tables + request-response
  headings). No official AsyncAPI found. Payload field tables exist in source md;
  not fully typed here (gap). Index: https://tradingapi.bullet.xyz/llms.txt

## Testnet / auth
- Testnet REST+WS above (mock-asset testnet per prior candidate notes; faucet/
  zero-balance exercise not verified). Mainnet invite/private-beta status reported
  late 2026 — verify access gating before relying on mainnet trading.
- Binance FAPI-compatible REST/WS; Ed25519 transaction signing; delegate accounts
  for API trading without exposing main wallet. User-data topics are
  address-prefixed (no listenKey); use main account address.
- SDKs: official Rust + TS/WASM `bulletxyz/bullet-rust-sdk` (REST client generated
  from committed openapi.json — same spec family as vendored here).
