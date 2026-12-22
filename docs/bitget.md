# Bitget — exchange-collection asset (worker patch, local only)

Audited **2026-12-22** against official Bitget docs. No PR/push, no account,
no live calls. Clone blocker known: built from the existing local Classic
files (`exchange-collection-lighter/asset/bitget_*`, read as text) +
`exchange-collection-patch-b-fix` + official docs below.

## Files

| File | Paths/channels | Schema depth |
|---|---|---|
| `asset/bitget_classic_v2_rest_openapi.yaml` | 102 paths / 102 ops | 94 schemas; 36 ops requestBody, 59 ops parameters, 95/102 (93%) with request-or-params (inherited field-level, vintage pre-2025-11 + fixes below) |
| `asset/bitget_classic_v2_ws_asyncapi.yaml` | 9 channels | 24 schemas, field-level partial |
| `asset/bitget_uta_v3_rest_openapi.yaml` | 80 paths / 80 ops | **1/80 (1%) typed-core** (place-order), 79 envelope-only — honest, not field-complete |
| `asset/bitget_uta_v3_ws_asyncapi.yaml` | 25 channels (19 verified topic strings, 6 flagged) | envelope + depth-row notes |
| `registry.json` | FIX / SBE / VIP / Lo-La / CFD registration | — |
| `validate.py` | YAML parse + $ref resolution | VALID 2026-12-22, 0 bad refs |

## What was fixed / added

Classic WS: `book*`→`books/books1/books5/books15`; `trigger`→`orders-algo`;
added missing `positions` channel; candle/trade snapshot removed
(2026-11-17, update only); `checksum` removed (2026-05-19) + `pseq`;
`cashDividend` in positions (2026-07-23); books1 10ms.
Classic REST: removed `capi.bitget.com` server (not in current docs);
provenance `x-source/x-audited`; `cashDividend` (2026-07-21), `isRwa`,
`liqPrice`, `orderSource` += `off_close` noted.
UTA v3 (was entirely missing): new REST (market/account/trade/position/
convert/affiliate/CFD core) + WS (ticker/publicTrade/kline/books*/rpi-books*/
liquidation/reality-fills + account/position/order/fill/fast-fill/place-order).
Depth: books 50ms, books1 1ms, books5 10ms, books50 20ms (snapshot+incremental
from 2026-12-01, pseq); RPI 10/100ms. `SPOT+autoBorrow=yes` rejected from
2026-12-24 (use `category=MARGIN`) — recorded on place-order.

## Auth & hosts

REST+WS private: `ACCESS-KEY`, `ACCESS-SIGN` (HMAC-SHA256 base64 of
`timestamp+METHOD+requestPath[?query]+body`; RSA SHA-256 also documented),
`ACCESS-TIMESTAMP`, `ACCESS-PASSPHRASE`. Same v2/v3; existing v2 key gains
UTA. Demo: `paptrading: 1` + demo key, WS `wspap.bitget.com/v3/ws/*`.
Hosts: `api.bitget.com`, `ws.bitget.com/v2|v3/ws/{public,private}`,
SBE `ws.bitget.com/v3/ws/public/sbe`; VIP `vip-api/vip-ws.bitget.com`;
Lo-La `vip-api-uta-a/vip-api-uta`, `vip-ws-uta-pub-a/pri-a` (UTA only,
BD/RM eligibility).

## FIX / other protocols

FIX: registered in `registry.json` — official material ties FIX to the
institutional **CFD liquidity** solution (OMS/EMS, London/Tokyo), separate
from UTA; no public dictionary/version/host found, secondary "FIX 4.2"
claim unverified. SBE: FIX-SBE binary market data (books50/1001, BBO/1002,
publicTrade/1003) with official XML schema in docs — vendor XML separately,
not AsyncAPI JSON. Neither counted in spec totals.

## Gaps (collector)

1. UTA REST field-level schemas: 79/80 envelope-only — transcribe per-endpoint
   request/response fields from catalog pages (biggest gap).
2. UTA surface not included: grid trading (14 APIs, 2026-08-25), broker/
   sub-account/user management, earn/loan/ins-loan, copy trading, tax,
   reality extras, upgrade/downgrade account endpoints.
3. UTA WS: 6 topic strings flagged `x-verified-official: false`
   (modify/cancel/batch-*/strategy-order) — verify exact strings; per-topic
   push fields partial; ADL/equity Classic channels still unverified, omitted.
4. Classic REST field diff vs 2025-11→2026-12 changelogs not exhaustive.
5. SBE XML schema not vendored; FIX dictionary unavailable publicly.
6. No codegen/clippy run (no repo clone); validate.py is parse+$ref only.

## Official sources (accessed 2026-12-22)

- https://www.bitget.com/docs/classic/uta-api-upgrade-guide
- https://www.bitget.com/docs/uta/quick-start
- https://www.bitget.com/docs/uta/best-practices-guide
- https://www.bitget.com/docs/uta/changelog/2026-11
- https://www.bitget.com/docs/uta/changelog/2026-08
- https://www.bitget.com/docs/classic/changelog/2026-11
- https://www.bitget.com/docs/classic/changelog/2026-12
- https://www.bitget.com/docs/uta/websocket/public/RPI-OrderBook-Channel
- https://www.bitget.com/docs/uta/websocket/private/Place-Order-Channel
- https://www.bitget.com/docs/uta/websocket/sbe/sbe-intro
- https://www.bitget.com/docs/catalog/account/account-settings
- https://www.bitget.com/docs/catalog/account/deposit-withdrawal
- https://www.bitget.com/docs/catalog/market/derivatives
- https://www.bitget.com/docs/catalog/market/trading-risk-rules
- https://www.bitget.com/docs/catalog/trading/strategy-trading
- https://www.bitget.com/docs/catalog/cfd-trade
- https://www.bitget.com/docs/catalog/cfd-account
