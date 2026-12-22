# Paradex — API collection patch

Collected: 2026-12-23. Status: candidate snapshot, not live-trading verified. No account created.
Deprecated excluded: ['GET /system/portfolio-margin-config'] removed from snapshot (see below); old WS host
`wss://ws.prod.paradex.trade/v1` not collected.

## Assets (official, source of truth)
- `asset/paradex_rest_openapi.yaml` — OpenAPI 3.1.0 prod
  (`https://api.prod.paradex.trade/v1`), 129 paths / 156 operations
  (official file had 157; deprecated removed: ['GET /system/portfolio-margin-config']).
  Source: https://docs.paradex.trade/openapi/rest-endpoints.yaml
  (index: https://docs.paradex.trade/openapi.yaml — returns HTML index of the two files;
  llms.txt advertises whole-definition openapi.json/yaml at same paths).
  sha256 (as stored, post-removal): `e4ef5351136b78ebcdb6dae85f63aa8af4208535957bd7b6639a7a4817d88038`
- `asset/paradex_testnet_rest_openapi.yaml` — OpenAPI 3.1.0 testnet
  (`https://api.testnet.paradex.trade/v1`), 77 paths / 93 operations
  (official 93; deprecated removed: []).
  Source: https://docs.paradex.trade/openapi/rest-endpoints-2.yaml
  sha256: `4bbff8a6a538a28037ddcdfb2637d0112aba33ca7bb7c98c1320c0bf576e332e`
- `asset/paradex_ws_asyncapi.yaml` — AsyncAPI 2.6.0 verbatim,
  29 channels. Source: https://docs.paradex.trade/asyncapi.yaml
  sha256: `ddefa13ffaa28dc98032d2b5b44e05771414c5f62454a3ee0489bbcf0a05108d`
- Coverage vs docs: WS channel list in docs index = 29 channel pages; AsyncAPI has
  29 channels — match. Prod REST is a superset of testnet
  (156 vs 93 ops); do not assume testnet parity.
  Note AsyncAPI `servers` lists production only; testnet WS
  `wss://ws.api.testnet.paradex.trade/v1` from docs prose (gap in spec).

## Testnet / auth
- Full Sepolia testnet REST+WS. Onboarding does not deploy account on-chain
  (deployed on first deposit/transfer); fund main account before sub-accounts.
- No API key. Onboard via Starknet typed-data signature (SNIP-12-style) or EVM SIWE;
  `POST /auth` → JWT `Authorization: Bearer`; every order additionally signed.
  Public WS channels use SBE binary encoding (since 2026-09-21), subscribe/ack JSON-RPC,
  private channels JSON; server ping 55s / pong 5s. SBE schema not in AsyncAPI (gap).
- Zero-balance: public REST/WS unauthenticated; private reads after onboarding;
  trading needs funds. SDKs: `paradex-py`, `@paradex/sdk`.
