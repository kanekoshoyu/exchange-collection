# Hibachi — API collection patch

Collected: 2026-12-23. Status: candidate, not live-trading verified. No account created.
Canonical API docs confirmed official: https://api-doc.hibachi.xyz (llms.txt index).
SDK: https://github.com/hibachi-xyz/hibachi_sdk

## Assets (official V2 specs, verbatim + provenance header)
- `asset/hibachi_rest_openapi.yaml` — OpenAPI 3.1.0, Hibachi API V2 v2.0.0,
  40 paths / 40 operations (all `POST /v2/<namespace>/<op>`, body `{"params":{...}}`).
  Source: https://api-doc.hibachi.xyz/_bundle/api/v2/openapi.yaml
  sha256: `6158712d08404599ac64b210b59687078d6ad0b1c9b4e66a36f537a7bcc697cc`
- `asset/hibachi_ws_asyncapi.yaml` — AsyncAPI 3.0.0 v2.0.0, 2 channels
  (`/v2/ws/account` authenticated, `/v2/ws/market` public) / 46 operations.
  WS method = REST path minus `/v2/`, `/`→`.`; same request/response.
  Source: https://api-doc.hibachi.xyz/_bundle/api/v2/asyncapi/ws-api.yaml
  sha256: `16375e0c7a944f3a37b0ff0125f130f0c0038fb098ae29d840ac7e0fbc42d1c4`
- V1 API excluded as superseded (official V1→V2 migration guide); no
  `deprecated: true` inside V2 specs. Validation: YAML parses, all `$ref`s resolve.

## Environments / auth — READ
- **API V2 is live on staging only; production V2 hosts are not live yet**
  (official environments page, 2026-12-23). Production still runs V1
  (`api.hibachi.xyz` + `data-api.hibachi.xyz`, WS `/ws/account|trade|market`).
- Staging (testnet): `https://api-staging.hibachi.xyz`, WS
  `wss://api-staging.hibachi.xyz/v2/ws/{account,market}`; full copy on testnets
  (Sepolia/Base Sepolia/Arc Testnet), **partners only, by invitation**;
  separate keys/accounts/balances, no real funds.
- Auth: raw API key in `Authorization` header (no Bearer), key bound to one
  account (`params.account_id`); permissions trading/withdraws/vaults gate writes,
  none = read-only. Market/exchange ops public. Signed trading ops per
  signing docs (ECDSA wallet key / HMAC web secret per SDK).

## Gaps
- Staging access needs Hibachi invitation — zero-balance exercise unverified.
- V1 (current production) intentionally not collected; collector/Kimura to
  confirm V2-only is right while V2 production is not live.
