# Aster — exchange-collection worker asset

Audited **2026-12-22**. Official source: `asterdex/api-docs` commit
`4dbab470904572d44accc9e8c5281d34ffdaa3d4` (2026-12-04), CHANGELOG latest
2026-12-03 (`POST /fapi/v3/updateChase`). **No official OpenAPI/AsyncAPI
exists** (repo root is Markdown only; grep for openapi/swagger/asyncapi/FIX/
protobuf/grpc/graphql = 0 hits) — all specs here are **authored** from the
official Markdown and labelled `x-authored: true`, `x-official-*: none found`.
No third-party spec vendored. V3 only: V1 (HMAC) new keys stopped 2026-03-25,
prediction API docs removed 2026-11-02 — both excluded, registered in
`asset/protocols.json`.

## Four numbers

| Metric | Value |
|---|---|
| REST paths / ops | **135 paths / 152 ops** (futures 80/92, spot 27/32, aster-chain 23/23, bapi 5/5) |
| WS channels | **37** (futures 22 = 20 market patterns + listenKey + combined/control; spot 15 = 13 + listenKey + combined) |
| Schema completeness | **98.2%** typed leaves (2555/2603; per file 93.9–98.4%, `validate.py`) — caveat: response schemas inferred from official examples, so optional/absent fields are not captured |
| Last verified | 2026-12-22 (docs commit 2026-12-04 + live public probe) |

Depth: **L1 complete** (klines/depth/trades/tickers, order/cancel/batch,
positions, balance, account) + **L2** (sub-accounts, builder, chase/strategy
orders, MMP, staking, transfers, withdraw) + L3 bapi (announcements/
portfolio). On-chain contract surface registered, not covered.

## Files

- `asset/aster_futures_rest_openapi.yaml` — OpenAPI 3.0.3, `/fapi/v3/*`
- `asset/aster_spot_rest_openapi.yaml` — `/api/v3/*`
- `asset/aster_chain_rest_openapi.yaml` — `/aster-chain/v3/*`
- `asset/aster_bapi_rest_openapi.yaml` — announcements/portfolio (L3)
- `asset/aster_futures_ws_asyncapi.yaml` / `asset/aster_spot_ws_asyncapi.yaml` — AsyncAPI 2.6.0
- `asset/protocols.json` — FIX/gRPC/GraphQL (unconfirmed, none found),
  JSON-RPC chain RPC (5 `aster_*` methods, `tapi.asterdex.com/info`),
  on-chain, V1, prediction registry + auth + probe log
- `generate.py` — regenerates specs from a clone of official api-docs
- `validate.py` — structure/counts/schema% gate (no network)

## Hosts

| Surface | Mainnet | Testnet |
|---|---|---|
| Futures REST / WS | `fapi.asterdex.com` / `wss://fstream.asterdex.com` | `fapi.asterdex-testnet.com` / `wss://fstream.asterdex-testnet.com` (`fstream5…` also in testnet doc — unconfirmed) |
| Spot REST / WS | `sapi.asterdex.com` / `wss://sstream.asterdex.com` | `sapi.asterdex-testnet.com` / `wss://sstream.asterdex-testnet.com` |
| Aster-chain REST | `chainapi.asterdex.com` | unconfirmed |
| Chain JSON-RPC | `tapi.asterdex.com/info` | unconfirmed |
| BAPI | `www.asterdex.com`, `asterdex.com/bapi/futures` | — |

## Auth (custom signer required — codegen alone insufficient)

EIP-712 API wallet, **not HMAC**: `user` (main wallet) + `signer` (agent) +
`nonce` (microsecond timestamp, ±60s, replay-protected per agent) +
`signature`, optional `nonceWindow` (ms 1–60000, sequencer deadline).
Typed data: domain `{AsterSignTransaction, v1, chainId 1666 mainnet /
714 testnet, verifyingContract 0x0…0}`, `Message{msg}` where msg is the
urlencoded parameter string incl. nonce+signer. **Conflict (unconfirmed):**
Overview says ASCII-sort + include `user`; official demo signs
insertion-order urlencode without `user` — verify on testnet before trading.
Older Binance-derived tables omit auth params; signed ops were enriched
(`x-auth-params-enriched: true`). Authenticated V3 requires a main-wallet
deposit since 2026-09-01 (else `-5050`); agent/builder/public exempt.
GET = query string; POST/PUT/DELETE = form-urlencoded body (spot also
allows query). WS user data via signed `listenKey` (60 min, PUT keepalive).
Limits: futures WS 24h conn, ping 5m/pong 15m, 10 inbound msg/s, 200
streams; spot WS 5 msg/s, 200 streams; symbols lowercase.

## Validation / probe

`python3 validate.py` → VALID, counts above (no openapi-spec-validator in
env; structural checks + unique operationIds + no-secret scan only — collector
should run the full CI validator + codegen compile). Live public probe
2026-12-22, all 200: futures/spot `ping`+`time`, futures
`ticker/price?symbol=BTCUSDT` (shape matches spec), chain
`staking/getLockedAster`. Private endpoints **not** tested (no account).

## Gaps / unconfirmed (explicit)

1. Signing canonicalisation conflict above — highest risk for converter.
2. Note-only endpoints, shape unconfirmed: futures `marketKlines`,
   `account`, `leverageBracket` (deprecated alias); spot
   `ticker/opt/24hr`, `batchOrders` POST/DELETE, `aster/user-solana-withdraw`.
   Official docs say live futures server exposes `marketKlines` while
   `indexPriceKlines`/`markPriceKlines` sections are unverified.
3. No parseable official response example (free-form schema): futures
   `indexPriceKlines`, `markPriceKlines`, `PUT order`, `forceOrders`,
   `mmp` POST/DELETE, `mmpReset`; WS user events `listenKeyExpired`,
   futures `ACCOUNT_UPDATE` payload.
4. Response schemas example-inferred: optional fields, enums beyond
   examples, and error-code tables (in docs, not encoded per-op) missing.
5. Testnet is a subset (futures testnet doc 66 ops vs 92 mainnet); specs
   list testnet as server without per-op availability. Chain/RPC testnet
   hosts unconfirmed. BAPI private auth shape + base-path join unconfirmed.
6. FIX/gRPC/Protobuf/GraphQL: none found in official docs — **unconfirmed**,
   not proven absent. On-chain ABIs/addresses not in api-docs.
7. Spot `noop` security tag absent in docs; marked TRADE inferred from
   futures + nonce text.
