# Hyperliquid — exchange-collection enrichment (W1-06)

Verified 2026-12-22 against official GitBook docs
(https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api — API,
subscriptions, info, exchange, core, signing, websocket, HyperEVM JSON-RPC
pages + llms.txt index). **No official OpenAPI/AsyncAPI exists** — both files
are hand-maintained (`info.x-source`, `info.x-audited: 2026-12-22`), based on
the existing asset files + `exchange-collection-patch-b-fix` (WS 11→24),
extended here to the now-official 27 subscription types.
Note: Guilder's HL client is hand-written (2,958 lines), not generated —
this spec quality is for the future converter, not a current codegen input.

## Four numbers (unified counting)

| Metric | Value |
|---|---|
| REST paths | **3** HTTP (`POST /info`, `POST /exchange`, `POST /core` testnet-only). Old fake HTTP `/ws` path removed; WS is in AsyncAPI. Discriminated unions inside: ~41 info `type`s registered, 8 exchange actions fully schematised |
| WS channels | **27 subscription channels** (one per type) + 3 control (`subscriptionResponse`, `post`, `ping`) = 30 channels, 59 operations |
| Schema completeness | REST **98.2%** (614 typed property fields / 614+11 free-form), WS **99.8%** (490 / 490+1). Metric: typed property fields ÷ (property fields + free-form objects), `validate.py` |
| Last verified | **2026-12-22** |

Depth: **Layer 1 (trading/market-data backbone) complete**; Layer 2 partial
(transfers/vault/staking info types registered, not all exchange actions
schematised); Layer 3 not done.

## Hosts & auth

- Mainnet `https://api.hyperliquid.xyz`, testnet
  `https://api.hyperliquid-testnet.xyz`; WS `wss://api.hyperliquid.xyz/ws`
  / `wss://api.hyperliquid-testnet.xyz/ws`; HyperEVM RPC
  `https://rpc.hyperliquid.xyz/evm` (999) / testnet (998).
- No API key / no header auth. `/info` unsigned. `/exchange` body-signed
  ECDSA: two schemes (`sign_l1_action` msgpack vs `sign_user_signed_action`
  EIP-712), nonce = ms timestamp, `signature {r,s,v}`, optional
  `vaultAddress` (subaccount/vault signed by master), `expiresAfter`.
  API (agent) wallet can trade, cannot withdraw. Lowercase addresses.
- `/core` (testnet-only): ECDSA + optional SLH-DSA post-quantum `slhAuth`.
- Limits/IP: REST weight 1200/min (exchange `1+floor(batch/40)`; info 2/20/60
  by type + per-item extras); WS 10 conn, 30 new/min, 1000 subs, 10 users,
  2000 inbound msg/min, 100 inflight post. Address L1 limit 1/USDC traded
  + 10,000 buffer.

## What was fixed / added

1. WS subscription enum 11 → **27** (official page now confirms `l2`, `pac`,
   `sac` — patch-b-fix's unverified item, now verified; `allMids` deprecated
   → `fastAssetCtxs`, `allDexsAssetCtxs` deprecated → `pac`).
   `webData2` → `webData3` everywhere. Single `subscribe` channel split into
   one channel per type with subscribe+data messages and typed payloads
   (WsBbo, WsActiveAssetCtx/Data, Twap*, ClearinghouseState, OpenOrders,
   SpotState, OutcomeMeta, WsL2 diff, compressed-payload types…).
   Quirks encoded: `userEvents` arrives on `channel:"user"`; acks on
   `subscriptionResponse`; `fastAssetCtxs`/`pac`/`sac`/`l2.c` are
   base64 + raw DEFLATE (RFC 1951), not plain JSON; optional params
   (`dex`, `nSigFigs`/`mantissa`, `s`/`m`, `aggregateByTime`,
   `isPortfolioMargin`); candle interval enum. Fixed `$reF` typo.
2. REST: rate-limit text corrected (100 WS conn → 10/IP etc., weights
   2/20/60 + per-item), wss servers removed from OpenAPI, `/ws` HTTP path
   removed, **`/core` added** (testnet-only, typed envelope + SLH-DSA auth),
   `Signature`/`InfoRequestType`/`ExchangeActionType` schemas, auth in
   `info.x-auth`, provenance labels, version bumps (REST 1.1.0, WS 2.1.0).
3. `protocols.yaml`: FIX = no evidence (no FIX page/dictionary in official
   index — do not claim), Protobuf/gRPC = no evidence, HyperEVM JSON-RPC
   registered (28 methods), `/core`, explorer (unverified), on-chain boundary.

## Validation

`python3 validate.py` → `validation.json`: YAML parse OK, all `$ref`s resolve
(REST 105, WS 267), counts + schema% above. OpenAPI validator result in
`validation.json`. No live API calls, no credentials, no codegen compile
(collector gate). `enrich.py` reproduces the enrichment from the copied base.

## Gaps / 未確認 (explicit)

- Exchange actions beyond the 8 schematised (transfers, staking, vault,
  approveAgent/BuilderFee, HIP-3/4 deployer, TWAP order, etc.): registered
  as gap, not schematised — Layer 2.
- Info response schemas for the ~25 newly registered info types: type enum
  only, responses not expanded.
- `WsUserNonFundingLedgerUpdates` delta union: variant names listed, per-
  variant fields not expanded (official page has them).
- Explorer endpoint shape unverified (only weight 40 known); WS heartbeat
  exact interval not re-verified this pass (rate-limit/timeout pages hit
  fetch limit; limits cross-checked via search index of official page).
- `Position` fields beyond coin/szi/leverage follow info response, flagged
  in-schema. Private/signed flows not live-tested (no account, by design).
- Clone blocker known: deliverable is local patch/commit only, collector
  merges into kanekoshoyu/exchange-collection.
