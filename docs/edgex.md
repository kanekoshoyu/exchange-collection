# edgeX — API collection patch

Collected: 2026-12-23. Status: candidate, not live-trading verified. No account created.
Deprecated/legacy excluded: V1 docs/hosts (`pro.edgex.exchange`) and legacy
`/api/v2/private/assets/...` not collected. No official OpenAPI/AsyncAPI found —
both assets AUTHORED from official GitBook source repo.

## Assets (authored)
- `asset/edgex_rest_openapi.yaml` — OpenAPI 3.1.0 authored,
  43 paths / 43 operations
  (38 V2 `/api/v2/...` + 5 unified-asset on `https://spot.edgex.exchange`),
  extracted from METHOD+path lines in `api-v2/**/*.md` of
  https://github.com/edgex-org/edgex-gitbook (main tarball at collection).
  sha256: `84cc8dadd72e827aa5dce300ea51830ff0762981bcbc4fbb3fd45d0c5096deed`
- `asset/edgex_ws_asyncapi.yaml` — AsyncAPI 3.0.0 authored, 11 channels
  (7 public channels + 4 private event families) from api-v2/websocket-api pages.
  sha256: `ee54d87a8ae4fe2fe6f5a13819ce13586105f02edee1ceb43a81a3a565f72666`
- Gaps: schemas generic (parameter tables on source pages, `x-source` per op);
  rate-limit numbers not published (429 only); no trade-only key documented.

## Testnet / auth
- NO public testnet: docs state non-production domains are not public documentation.
  Zero-balance mainnet public data only; private/trading needs funded account.
- Private REST+WS: HMAC-SHA256 `X-edgeX-Api-Key/Passphrase/Timestamp/Signature`,
  message `timestamp+METHOD+requestURI+sortedBody/query`, key base64(apiSecret).
  Orders/withdrawals/transfers additionally EIP-712 Signer Key signature.
  Credentials from API Management → Perps V2 → SDK Signer (shown once).
- SDKs: official Go + Python V2. No official TS SDK found.
