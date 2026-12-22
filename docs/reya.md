# Reya — API collection patch

Collected: 2026-12-23. Status: candidate, not live-trading verified. No account created.
Docs: https://docs.reya.xyz ; SDK: https://github.com/Reya-Labs/reya-python-sdk

## Assets (official specs)
- `asset/reya_rest_openapi.yaml` — OpenAPI 3.0.3, Reya DEX Trading API v2 v3.7.22,
  39 paths / 39 operations. Fetched from official
  `https://api-devnet.reya-cronos.network/v2/openapi-spec.yaml` (mainnet
  `api.reya.xyz/v2/openapi-spec.yaml` returned 403 bot-wall to curl; docs Specs page
  embeds same version 3.7.22). Servers expanded from official relative `/v2`.
  Deprecated-marked schema nodes excluded (9, incl. `Depth` compatibility schema;
  no deprecated operations); `required` lists pruned accordingly.
  sha256: `cf42036e57c0082c1f3e76a168c2a84407289a0d616d3e14f7a96af2d1f6bba1`
- `asset/reya_ws_asyncapi.yaml` — AsyncAPI 3.0.0 v3.7.22, 23 channels / 37 operations.
  Merged from two official specs on same devnet host: `asyncapi-spec.yaml`
  (info: 22 channels) + `asyncapi-exec-spec.yaml` (order entry: channel
  `operations`, servers `exec-*`); colliding exec names prefixed `exec`/`Exec`.
  Deprecated-marked schema nodes excluded (53; no deprecated channels/ops).
  sha256: `9d71fdd33ad5dea0269f8cecc30bc15271b74a53ec2378824902b4840ea3eeb1`
- Validation: YAML parses, all internal `$ref`s resolve, no `deprecated: true` remains.

## Environments / auth
- Mainnet: REST `https://api.reya.xyz/v2`, WS info `wss://ws.reya.xyz/`,
  WS order-entry `wss://ws-exec.reya.xyz` (official; source-IP coordination +
  MM rate limits via Reya), chain ID 1729.
- devnet1 (testnet, supersedes old `api-test` naming): REST
  `https://api-devnet.reya-cronos.network/v2`, WS info
  `wss://websocket-devnet.reya-cronos.network/`, WS exec
  `wss://ws-exec-devnet.reya-cronos.network`, chain ID 89346162.
  Specs also list staging/test WS servers.
- Auth: no bearer API keys; EIP-712 order signatures from a signer wallet
  authorised by account owner (API Keys page). Public market/wallet reads in spec.

## Gaps
- Mainnet spec fetch blocked by 403 bot-wall — vendored copy is devnet-hosted,
  same version as docs-embedded mainnet spec; re-fetch from mainnet when possible.
- Faucet / zero-balance devnet exercise not verified; rate limits not extracted.
