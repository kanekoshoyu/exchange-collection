# Orderly Network — API collection patch

Collected: 2026-12-23. Status: candidate, not live-trading verified. No account created.
Infrastructure/liquidity layer behind builder DEXs; account is per `broker_id`.
Deprecated/legacy excluded: NEAR API (`near.openapi.yaml`) not collected;
Orderly One dex-api not collected (separate product); deprecated ops removed: ['GET /v1/public/announcement'].

## Assets
- `asset/orderly_rest_openapi.yaml` — OFFICIAL OpenAPI 3.0.1,
  224 paths / 237 operations (official 238).
  Source: https://orderly.network/docs/orderly.openapi.yaml
  (advertised in https://orderly.network/docs/llms.txt; servers api.orderly.org /
  testnet-api.orderly.org). sha256: `f927d39ae86c6dd68d9db18e2d32fc508afb0108abf7560e540b5284fa75a5ee`
- `asset/orderly_sv_rest_openapi.yaml` — OFFICIAL Strategy Vault OpenAPI 3.0.1,
  23 paths / 23 operations.
  Source: https://orderly.network/docs/sv.openapi.yaml
  sha256: `63ff52723158379300520156c52db27753afea5b2a811137b56e14ae78c3ab8b`
- `asset/orderly_ws_asyncapi.yaml` — AUTHORED AsyncAPI 3.0.0, 35 channels
  (23 public /
  11 private / 1 broker),
  one per official topic page in docs sitemap + broker stream. No official AsyncAPI found.
  Topic strings extracted from each page's subscribe example; payload schemas generic (gap).
  Note: `algo-execution-report` and `algo-execution-report-v2` both documented and kept
  (v2 not marked deprecated in docs index; collector to confirm supersession).

- Gap: official Orderly OpenAPI files carry no `operationId`s (converter must synthesize).

## Testnet / auth
- Testnet REST `https://testnet-api.orderly.org`, WS hosts in AsyncAPI servers.
  Older `api-evm.orderly.org` generation still in some pages — spec servers
  (api.orderly.org) pinned as current; do not mix generations.
- Private REST: Ed25519 Orderly Key headers `orderly-account-id`, `orderly-key`,
  `orderly-timestamp`, `orderly-signature` over `timestamp+METHOD+path(+query)+body`.
  Account/key registration + withdrawals: EIP-712 wallet signatures.
  Symbol format `PERP_<SYM>_USDC`. Public endpoints unauthenticated;
  trading needs registered account + Orderly Key (broker-scoped).
