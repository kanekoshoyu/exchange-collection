# Pacifica — API collection patch

Collected: 2026-12-23. Status: candidate, not live-trading verified. No account created.
Solana perp (+spot) DEX, CEX-style API. No official OpenAPI/AsyncAPI found — both
assets AUTHORED from official docs; deprecated-marked pages excluded.

## Assets (authored)
- `asset/pacifica_rest_openapi.yaml` — OpenAPI 3.1.0 authored,
  98 paths / 99 operations.
  Coverage: 111 REST doc pages in https://docs.pacifica.fi/llms.txt index;
  endpoint extracted from each leaf page's `METHOD /path` block.
  Pages with no endpoint block (section indexes / non-endpoint): 12
  ['Markets', 'Account', 'Two-Factor Authentication', 'Notifications', 'Vaults', 'Subaccounts', 'Spot', 'Orders', 'Order Strategies', 'Strategy Parameters', 'TWAP', 'Print'].
  sha256: `c970a7a700cc4c58114d68766086cae9e92824785ce83d828133545721735221`
- `asset/pacifica_ws_asyncapi.yaml` — AsyncAPI 3.0.0 authored, 23 channels
  (subscriptions + WS trading operations) from 25 WS doc pages;
  missed: ['Subscriptions', 'Trading Operations'].
  sha256: `aad7b9c38fd57646ddcd990c3cfae3301562035a0bb2593648982ada627f1df6`
- Gaps: request/response schemas generic (field tables live on source pages,
  linked per-operation via `x-source`); signing payload construction not modelled.

## Testnet / auth
- Mainnet `https://api.pacifica.fi` + `wss://ws.pacifica.fi/ws`;
  testnet `https://test-api.pacifica.fi` + `wss://test-ws.pacifica.fi/ws`.
  Faucet / zero-balance exercise not verified.
- Ed25519 (Solana keypair) signature on all POST/trading ops; agent-wallet
  delegation; API config keys for rate-limit tiers. Public reads unauthenticated.
  Credit-based rate limits (60s rolling, `ratelimit` headers).
- SDK: official Python `pacifica-fi/python-sdk`. MCP server `@pacifica-fi/mcp-server`
  is a separate surface, not collected.
