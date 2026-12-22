# GRVT (Grvt) — API collection patch

Collected: 2026-12-23. Status: candidate snapshot, not live-trading verified. No account created.
Deprecated surfaces excluded: legacy `grvt-pysdk` naming not collected.

## Assets (official, source of truth, verbatim snapshot)
- `asset/grvt_rest_openapi.yaml` — OpenAPI 3.1.0, 66 paths / 66 operations.
  Source: https://developers.grvt.io/downloads/openapi.yaml
  sha256: `e546ed2b98ba39ba95a526cd42c5ff9c44b2e08b9b28ea0ed5aaea40b4be1c63`
- `asset/grvt_ws_asyncapi.yaml` — AsyncAPI 3.0.0, 18 channels / 18 operations.
  Source: https://developers.grvt.io/downloads/asyncapi.yaml
  sha256: `5a13bde2a8264ab0ba493699462fff162013a3c3f5c40848dafc940a09f3c7e4`
- Index proving both: https://developers.grvt.io/llms.txt (Downloads section; also
  `contract.json` ~1140 KB and `signing.json`, not vendored — contract is the generator
  source, OpenAPI/AsyncAPI are its REST/WS views).
- Docs claim checked against spec: reference index says 66 calls / 18 streams;
  spec counts match exactly (66 ops / 18 channels). No deprecated operations in spec.

## Shape
- RPC-over-HTTP: `POST /full/v1/<route>` (full names) or `/lite/v1/<route>`; few `v2`.
  Hosts: `market-data.`, `trades.`, `edge.` + `grvt.io` | `testnet.grvt.io`.
  OpenAPI snapshot carries no `servers` block — hosts from docs above (gap in spec).
- WS: JSON-RPC 2.0 `wss://{market-data|trades}.<domain>/ws/full` (or `/ws/lite`);
  every RPC also over WS; `subscribe` {stream, selectors, use_global_sequence_number}.

## Testnet / auth
- Testnet domain `testnet.grvt.io`, chain ID 326 (prod 325); free test funds via
  testnet deposit/mint page. Keys/accounts per environment.
- Login at edge host (API key or wallet signature) → `Cookie: gravity=...` +
  `X-Grvt-Account-Id`; money-moving writes carry EIP-712 signature (signing key).
  Env: `GRVT_API_KEY`, `GRVT_PRIVATE_KEY`, `GRVT_SUB_ACCOUNT_ID`.
- SDKs Python/TS/Go/Rust preview 0.x; HTTP/WS API stated unaffected.

## Gaps
- No `servers`/security scheme in official OpenAPI (auth documented in prose only).
- Rate limits / error catalogue / zero-balance exercise not extracted.
