# GMX — exchange-collection (W2-01, mandatory)

Verified against official docs **2026-12-22**. Worker patch only: local
commit, no PR/push. Collector copies `asset/*.yaml` into the collection
repo in the one combined PR. Builds on
`~/workspace/exchange-collection-wave2-gmx-dydx` (official REST specs,
52+14 paths); this wave adds the authored WS AsyncAPI, explicit on-chain
coverage boundary in both REST specs, and the protocol registry below.

## Four numbers (统一口径)

| File | Spec | Paths/Channels | Schema completeness* | Verified |
|---|---|---:|---:|---|
| `asset/gmx_rest_openapi.yaml` | OpenAPI 3.0.0, official GMX API v1 | **52 paths / 52 ops** (46 GET, 6 POST), 107 schemas | **100.0%** (770/770 typed props) | 2026-12-22 |
| `asset/gmxv2_rest_openapi.yaml` | OpenAPI 3.0.0, official GMX API v2 | **14 paths / 14 ops** (1 GET, 13 POST), 45 schemas | **99.6%** (260/261) | 2026-12-22 |
| `asset/gmx_ws_asyncapi.yaml` | AsyncAPI 3.0.0, **authored** from official docs (no official AsyncAPI) | **5 data channel families** (+control), 9 ops, 9 schemas | **100.0%** (71/71) | 2026-12-22 |

\* typed properties / total properties (type/$ref/allOf/oneOf/anyOf/enum),
counted by `validate.py`. REST total = **66 paths**. Depth: **Layer 1
complete** (markets/prices/book/candles/trades/positions/orders/balances;
order create/edit/cancel via v2 prepare→sign→submit relay) **+ Layer 2**
(subaccounts, GMX Account cross-chain, JIT) ; Layer 3 items present in
official spec anyway (staking/incentives/buyback/yield/notifications).

WS channels: `prices`, `trades:{market}`, `book:{market}` (price-impact
curve, GMX has no resting order book), `candles:{market}:1h|1d` (with
volume), `candles:{symbol}:1m|5m|15m|1h|4h|1d` (no volume); control
`subscribe`/`unsubscribe` → `ack`/`error`. Full snapshots (trades also
`update`); ≤16 markets/64 market channels + ≤10 prices/symbol channels
per connection; server ping 30s; connection closed 1012 after 12–18 min.

## Hosts / auth

- REST v1+v2, per chain, two independent peers (neither primary; peers do
  not share express-order/withdrawal records — keep one order on one base
  URL): `https://{arbitrum,avalanche,megaeth}.gmxapi.{io,ai}/v1` and
  `/v2` (6+6 servers in specs). Exceptions: `/relay/*` only `.io`;
  `/pairs/solana` only Arbitrum (solana pair feed also at
  `https://solana.gmxapi.io/v1/pairs`, only documented path there);
  `/markets/book` + `/markets/candles` only `arbitrum.gmxapi.io`;
  `/stats/*` protocol-wide, may redirect. v2 routes 404 under `/v1`.
- WS: `wss://arbitrum.gmxapi.io/v1/stream` **only** (no `.ai`, no
  Avalanche/MegaETH, no testnet stream documented).
- Testnet: no GMX API REST/WS testnet hosts in official spec/docs
  （未确认 — testnets exist for contracts/GraphQL: Arbitrum Sepolia
  421614, Avalanche Fuji 43113).
- Auth: **no API key, no HMAC, no timestamp header.** Public reads and WS
  unauthenticated (WS: server-side only, send no `Origin`, offer
  permessage-deflate). Writes carry wallet signatures in the body:
  EIP-712 relay intents (v2 order/subaccount/GMX Account
  prepare→sign→submit; generic `/v1/relay/submit|status`), EIP-191 /
  ERC-1271 / ERC-6492 for notification registration. Signing payloads are
  typed in the official schemas (`eip712Data`, `signature`).

## ⚠️ On-chain parts NOT covered by REST/WS (explicit boundary)

REST/WS cover only the off-chain GMX API. **Not covered** (marked
`x-onchain-not-covered: true` + `info.description` in all three specs):

- Direct contract calls via chain RPC + ABIs (gmx-synthetics
  deployments): `ExchangeRouter` create/update/cancel order, GM/GLV
  `createDeposit`/`createWithdrawal`, `sendWnt`/`sendTokens` execution-fee
  multicall, token approvals to Router, `Reader`/`GlvReader`/`DataStore`
  reads. Contract addresses rotate on upgrades (docs:
  https://docs.gmx.io/docs/api/contracts/addresses/).
- Keeper execution itself: orders/deposits are created on-chain and
  executed asynchronously by keepers at oracle prices; liquidations/ADL
  are on-chain events (visible after the fact via REST trades/WS
  `trades:`/GraphQL, not controllable via REST/WS).
- Anything requiring gas, nonce, RPC endpoint choice, or wallet custody.

So "GMX done" = off-chain API done; a trading client still needs the
contract/ABI + RPC layer (or the v2 signed-relay flow, which is in-spec).

## Other protocols registry

| Protocol | Provided | Detail | Verified |
|---|---|---|---|
| FIX | **No official evidence — 未确认/no** | No FIX in official API overview/docs index; no version/dictionary/access terms found. Do not claim. | 2026-12-22 |
| gRPC / Protobuf | No official evidence — 未确认/no | Not in official API overview. | 2026-12-22 |
| GraphQL (Envio indexer) | **Yes, not in OpenAPI/AsyncAPI** | Mainnet `https://gmx-io-628c7d7.dedicated.hyperindex.xyz/v1/graphql` (Arbitrum 42161/Avalanche 43114/MegaETH 4326, filter by `chainId`); testnet `https://gmx-io-70b6f8d.dedicated.hyperindex.xyz/v1/graphql`. Subsquid/subgraph endpoints shutting down (announced 2027-03-31). Hasura dialect. | 2026-12-22 |
| Oracle API (legacy REST) | **Yes, manual docs, no official OpenAPI** | `https://{arbitrum,avalanche,megaeth}-api.gmxinfra.io` + fallbacks; stable read-only oracle/markets/liquidity. APY/performance routes moved to GMX API `/v1`. Gap: not spec'd here. | 2026-12-22 |
| On-chain contracts / RPC | **Yes — NOT covered** (see boundary) | ExchangeRouter/Reader/GlvReader, ABIs + deployments in gmx-synthetics. | 2026-12-22 |
| TypeScript SDK | Yes | `@gmx-io/sdk` v1 `GmxSdk` (RPC-backed, sunset) + v2 `GmxApiSdk` (HTTP/relay). Client library, not a wire protocol. | 2026-12-22 |
| MCP server | 未确认 | Docs mention "coming soon"; no endpoint verified. | 2026-12-22 |

## Gaps / 未确认

1. Oracle API (gmxinfra.io) has no official OpenAPI — not authored here;
   overlaps GMX API reads. Collector decision: author or register-only.
2. GraphQL/Envio schema not vendored (introspection not run; no account
   needed but out of OpenAPI/AsyncAPI scope) — registered above only.
3. No testnet REST/WS hosts documented for GMX API — 未确认.
4. FIX/gRPC: no official evidence — registered 未确认/no, not guessed.
5. WS AsyncAPI is authored (typed from docs examples/field tables);
   live-probe not run in this worker (no browser/live socket); collector
   gate should probe `wss://arbitrum.gmxapi.io/v1/stream` + a public REST
   GET and run codegen compile. Private/write flows untested (no
   account/spending per brief).
6. REST specs are official upstream (fetched 2026-12-22, SHA-256 in
   `info.x-upstream-sha256`); re-sync by re-downloading
   `swagger.json`/`swagger-v2.json` from arbitrum.gmxapi.io.

## Sources (official)

- https://docs.gmx.io/docs/api/overview/
- https://docs.gmx.io/docs/api/websocket-stream/
- https://docs.gmx.io/docs/api/gmx-api/gmx-io-gmx-public-api/
- https://docs.gmx.io/docs/api/gmx-api-v2/gmx-io-gmx-public-api/
- https://docs.gmx.io/docs/api/graphql/ · https://docs.gmx.io/docs/api/envio-migration/
- https://docs.gmx.io/docs/api/contracts/addresses/

## Validation

```
$ python3 validate.py
gmx_rest_openapi.yaml paths=52 ops=52 schemas=107 schema%=(770, 770, 100.0) servers=6
gmxv2_rest_openapi.yaml paths=14 ops=14 schemas=45 schema%=(260, 261, 99.6) servers=6
gmx_ws_asyncapi.yaml channels=5(+control) ops=9 schemas=9 schema%=(71, 71, 100.0) server=wss://arbitrum.gmxapi.io/v1/stream
PASS: all GMX invariants hold
```
Checks: YAML parse, path counts, unique operationIds, absolute servers,
all `$ref` resolve, on-chain marker present, WS channel count.
No codegen/live-probe in this worker (collector gate).
