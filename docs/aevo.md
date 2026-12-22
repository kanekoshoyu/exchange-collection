# Aevo — API collection patch

Collected: 2026-12-23. Status: candidate, not live-trading verified. No account created.
Perps + options, own OP-Stack L2, off-chain matching / on-chain settlement.
Canonical API docs: https://api-docs.aevo.xyz (llms.txt index); SDK: https://github.com/aevoxyz/aevo-sdk

## Assets
- `asset/aevo_rest_openapi.yaml` — OpenAPI 3.0.0 v1.0.0, 100 paths / 117 operations,
  426 schemas. No single official downloadable OpenAPI found; reconstructed by merging
  the official per-endpoint OpenAPI fragments embedded in each
  `api-docs.aevo.xyz/reference/*.md` page (117 fragments, zero merge conflicts;
  each op carries `x-source`). No deprecated-marked ops found.
  sha256: `61567406a39f6556c11df95c67aabd870920217d3858ffea38c1384f8ab6ce3a`
- `asset/aevo_ws_asyncapi.yaml` — AsyncAPI 3.0.0 authored, 8 channels
  (orderbook/book-ticker/ticker/index/trades public; orders/fills private; control/auth)
  from official WS doc pages, `x-source` per channel. Payload `data` not fully typed.
  sha256: `89603692b84c75bd019f334dd188b8b5de9fe535c204a6f1de230261d06d9e77`
- Validation: YAML parses, all internal `$ref`s resolve, no duplicate operationIds,
  no `deprecated: true`. One pre-existing official-fragment quirk kept verbatim:
  `POST /account/update-margin` 200 schema `properties.success.required=[success]`.

## Environments / auth
- Mainnet REST `https://api.aevo.xyz`, WS `wss://ws.aevo.xyz`;
  testnet REST `https://api-testnet.aevo.xyz`, WS `wss://ws-testnet.aevo.xyz`
  (separate keys/accounts; faucet/zero-balance not verified).
- Public API unauthenticated. Private API: API key+secret headers `AEVO-KEY` /
  `AEVO-SECRET` (securitySchemes in spec). Orders/amendments additionally signed
  EIP-712 by a registered signing key (expires 1 week after generation per stub;
  infinite-expiry script in SDK — security flag).
- WS auth: per-connection `{"op":"auth","data":{key,secret}}` or per-message
  HMAC-SHA256 signature over `<key>,<timestamp_ns>,ws,<op>,<body>`.
  Subscribe: `{"op":"subscribe","data":[channel,...]}`.
  Cancel-on-disconnect is a REST account setting, not a channel.

## Gaps
- WS payload schemas generic (field tables on source pages); WS order-entry ops
  beyond auth/subscribe not documented in collected pages.
- Signing-key chain IDs (mainnet 1 / testnet 11155111, third-party) not re-verified.
