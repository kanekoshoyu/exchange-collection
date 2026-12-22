# Nado — API collection patch (P1, 2026-12-23)

**Verdict: collect. No official OpenAPI/AsyncAPI spec exists — both specs here
are AUTHORED from official docs.** Spot + perps CLOB, offchain sequencer,
onchain settlement on Ink L2. Live, testnet live.

## Files
- `openapi.yaml` — authored OpenAPI 3.1, 16 paths / 16 operations carrying
  **96 discriminated operation variants** + 9 plain GETs (counted below).
- `asyncapi.yaml` — authored AsyncAPI 3.0, 12 channels (11 subscription
  streams + gateway RPC).

## Official sources (source of truth)
- Docs: https://docs.nado.xyz/developer-resources/api (GitBook; `.md` page
  versions + `llms.txt` index retrieved 2026-12-23, 122 API pages)
- Endpoints page: https://docs.nado.xyz/developer-resources/api/endpoints
- Official SDKs: github.com/nadohq/nado-typescript-sdk (cloned, checked),
  nado-python-sdk, nado-rust-sdk (`nado-sdk` crate)
- Official-spec check: `docs.nado.xyz/openapi.json` → 404; no
  openapi/asyncapi/swagger file in TS SDK repo. Hence authored.

## Coverage (authored vs docs)
| Surface | Path | Variants |
|---|---|---|
| Gateway executes (signed) | POST /gateway/v1/execute | 13 (10 pages; +burn_lp, transfer_quote_v2, withdraw_collateral_v2) |
| Gateway queries | POST /gateway/v1/query | 23 |
| Edge queries (cached) | POST /gateway/v1/edge/query | 11 (incl. ping, time) |
| Archive/indexer | POST /archive/v1 | 37 (37 pages) |
| Rewards | POST /rewards/v1 | 5 |
| Trigger executes (signed) | POST /trigger/v1/execute | 5 |
| Trigger queries (signed) | POST /trigger/v1/query | 2 |
| V2 market data + symbols | GET /gateway/v2/{assets,pairs,apr,orderbook}, /archive/v2/{tickers,contracts,symbols,trades}, /gateway/v1/symbols | 9 |

Parameter names/types/required extracted from official request-parameter
tables where present; each variant schema carries `x-source` (docs page) and
`x-signed`. Responses are permissive (`additionalProperties: true`) — docs
give examples, not machine schemas. **Do not treat response shapes as vendor
schema.** OTC/mobile/nuanze SDK packages exist in TS monorepo but are not in
public API docs — excluded, flagged as gap.

## Endpoints / testnet
- Mainnet unified: `https://api.prod.nado.xyz` (prefixes /gateway, /archive,
  /rewards, /trigger); WS `wss://api.prod.nado.xyz/gateway/v1/ws`,
  `/gateway/ws/v2`, `/gateway/v1/subscribe`.
- Testnet unified: `https://api.test.nado.xyz` (Ink Sepolia), same paths.
  Legacy per-service hosts (`gateway.prod.nado.xyz` etc.) and direct
  Tokyo hosts (`*.prod.nado-backend.xyz`) also documented, not deprecated.
- Live-probed 2026-12-23: mainnet+testnet `GET /gateway/v2/assets` 200;
  `POST /gateway/v1/query {"type":"status"}` → success/active.
  Note: gateway rejects requests without gzip/br/deflate Accept-Encoding.

## Auth
- No API keys. Queries/archive/v2/subscription market streams: public,
  unauthenticated (any subaccount readable).
- Executes + trigger queries + `order_update` stream: EIP-712 signature in
  body from wallet or linked signer / order signer (trade-only keys exist).
  Accounts are bytes32 subaccounts (address + name). Zero-balance: reads
  fully exercisable; trading needs funded Ink (mainnet) / faucet testnet
  account (faucet flow not verified in this pass).

## WebSocket
- Gateway v1 WS = same query/execute messages as REST; WS v2
  (`/gateway/ws/v2`) concurrent dispatch with client-id correlation.
- Subscriptions: trade, best_bid_offer, all_bbo, book_depth,
  latest_candlestick, funding_rate, funding_payment, liquidation, fill,
  position_change, order_update (only authenticated stream).

## Gaps
1. Response schemas permissive (examples only in docs).
2. OTC/mobile/nuanze surfaces in SDK, undocumented publicly — collector decide.
3. Rate limits documented per-operation (weight system) — not encoded in spec.
4. Testnet faucet/funding flow unverified; deposit is on-chain contract call,
   outside REST spec.
