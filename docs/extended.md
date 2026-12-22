# Extended (x10) — API collection patch

Collected: 2026-12-23. Status: candidate, not live-trading verified. No account created.
Deprecated/legacy excluded: legacy StarkEx host `api.extended.exchange` not collected.

## Assets
- `asset/extended_rest_openapi.yaml` — OFFICIAL OpenAPI 3.0.3,
  82 paths / 90 operations (official 90; deprecated removed: []).
  Source: https://raw.githubusercontent.com/x10xchange/python_sdk/starknet/specs/rest-api.openapi.yaml
  (official SDK repo `specs/`; blob sha 1b990fff7d6af152d37d474972dd9ed8c596e55a at collection).
  sha256: `2002b289862cfbe3afb96eff01bc0c3b75b90211a285b16148d1723fedaaaa1f`
  Spec server: `https://api.starknet.extended.exchange/api/v1` only — testnet
  `https://api.starknet.sepolia.extended.exchange/api/v1` from docs prose (gap in spec).
  Naming drift: docs say mainnet now on Arc, SNIP-12 signing retained, hostnames still
  `starknet.*` — verify chain/hosts at pin time. CCXT cites 51 raw endpoints vs
  90 spec ops; spec is source of truth here, CCXT count not used.
- `asset/extended_ws_asyncapi.yaml` — AUTHORED AsyncAPI 3.0.0, 8 channels,
  extracted from stream URLs in https://api.docs.extended.exchange/ (public streams +
  account; RFQ real book kept separate from indicative book). Payloads generic (gap);
  multiplexed RPC streaming in SDK not modelled.

## Testnet / auth
- Testnet (Sepolia) REST+WS above; docs claim $1,000 test USDC/hour/wallet.
- `X-Api-Key` = read-only; writes need API key + Stark signature (SNIP-12) from private
  Stark key; per sub-account unique keys + vault number (≤10 sub-accounts/wallet).
  Account creation via UI or SDK onboarding (EIP-712 AccountCreation).
  Mandatory User-Agent on REST+WS. SDK: official Python `x10xchange/python_sdk`.
