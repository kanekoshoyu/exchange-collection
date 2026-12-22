# Coincheck — exchange-collection enrichment (W1-08)

Verified against official docs **2026-12-22**: https://coincheck.com/documents/exchange/api
(page crawled 2026-12-22 07:49 UTC). Local commit/patch only — collector merges in ONE PR.
Supersedes the Coincheck part of `exchange-collection-patch-f` (same fixes, now full typed specs).

## Four numbers

| Metric | Value |
|---|---|
| REST paths / operations | **20 paths / 24 operations** (6 public, 18 private) |
| WS channels | **4** (2 public templated + 2 private) / 10 operations |
| Schema completeness | REST **99.5%** (188/189 typed leaf fields), WS **100%** (57/57) |
| Last verified | **2026-12-22** |

Schema % = typed leaf property schemas / all leaf properties in `components.schemas`
(`validate.py`). The one untyped REST leaf is `PriceLevel.items` — OpenAPI 3.0 cannot
tuple-type `[rate:number, amount:string]`; documented via `x-tuple` + description.

## Files (collector: copy into repo `asset/`)

- `asset/coincheck_rest_openapi.yaml` — OpenAPI 3.0.3, replaces existing file
- `asset/coincheck_ws_asyncapi.yaml` — AsyncAPI 3.0.0, replaces existing file
- `asset/coincheck_fix_registry.yaml` — FIX/other-protocol registry row
- `validate.py` — structural validation, **ALL PASS** (refs resolve, counts, enums, auth);
  official examples (ticker, public trades, order book, balance, WS trades/orderbook/
  order-event/execution-event) validated against schemas with jsonschema.

Not done here (collector gate): repo codegen compile, live public probe, private
endpoints untested (no account/keys — by instruction).

## Hosts & auth

| Surface | Host | Auth |
|---|---|---|
| REST | `https://coincheck.com` | private: headers `ACCESS-KEY`, `ACCESS-NONCE`, `ACCESS-SIGNATURE` |
| WS public | `wss://ws-api.coincheck.com/` | none |
| WS private | `wss://stream.coincheck.com/private` | login message, same 3 credentials |
| Testnet/sandbox | **none documented** | — |

Signature: hex `HMAC-SHA256(secret, ACCESS-NONCE + full request URL + request body)`.
Nonce: strictly increasing positive integer per API key (max 9223372036854775807; unix ms
common). WS private signs `nonce + wss://stream.coincheck.com/private` (no body).
Keys carry per-function permissions + optional IP allowlist; private WS channels must be
enabled on the key. Rate limits documented only for: new order **4 req/s**, order details
**1 req/s** (429 `too_many_requests`); all other limits undocumented.

## Coverage / depth

**Layer 1 (trading trunk): complete** for the documented spot surface — ticker, public
trades, order book, calc/standard rate, exchange status, create/cancel order, order
details, open orders, cancel status, transaction history (+paginated), balance;
WS `{pair}-trades`, `{pair}-orderbook`, private `order-events`, `execution-events`.
**Layer 2: complete as documented** — send crypto, send/deposit history, account info,
bank accounts, JPY withdraw create/history/cancel.
**Layer 3: none documented.** No klines/candles, no positions/margin (spot only in docs),
no sub-accounts in the Exchange API doc.

Pairs: official **25** `*_jpy` (btc eth etc lsk xrp xem bch mona iost chz imx shib avax
fnct wbtc bril doge pepe mask mana trx grt sol fpl sui), shared `Pair` schema everywhere.

## Fixed vs stale repo spec

- Pair enum: added pepe/mask/mana/trx/grt/sol/fpl/sui `_jpy`; removed enj/plt/dai/bc `_jpy`
  (stale spec had 21). Every inline enum → shared `Pair` `$ref`.
- `/api/ticker` pair now **optional** (default `btc_jpy`); `/api/order_books` pair now
  present + required (was missing); `/api/exchange_status` pair typed.
- `/api/trades`: `starting_after`/`ending_before` → 400 note; `order_type` nullable (itayose).
- New-order rate limit corrected 5 → **4 req/s**; order-details fields fully typed
  (status/expired_type/time_in_force enums, fee rates, executed/expired amounts).
- Auth modelled as 3 header schemes (was single vague ApiKeyAuth); public ops `security: []`.
- WS private added (was missing): private server, login + login response, multi-channel
  subscribe/unsubscribe, typed `order-events` (TRIGGERED/PARTIALLY_FILL/FILL/EXPIRY/CANCEL)
  and `execution-events`, receive op per channel, typed `{pair}` parameter,
  `defaultContentType`. Public `TradeArray` = 9 typed fields, taker/maker/itayose ids nullable.

## Gaps / 未確認 (not invented)

- **FIX: 未確認** — no FIX mention in official Exchange API doc (searched 2026-12-22);
  third-party claims not accepted. See `asset/coincheck_fix_registry.yaml`.
  Other protocols (gRPC/Protobuf): none documented. On-chain: n/a (centralized spot).
- Error body shape undocumented beyond `success` flag → generic `Error` schema.
- POST Content-Type undocumented → both form + JSON modelled; sign exact body sent.
  Collector/codegen must pick after a live (own-account) check.
- Currency-code enum, `identity_status` enum undocumented → plain string.
- Balance/funds/exchange_fees are dynamic-key objects (typed via `additionalProperties`).
- Public WS unsubscribe, subscribe ack/error, ping/pong: undocumented, not modelled.
- WS order book is a **diff** with no snapshot/sequence/checksum documented → clients must
  reconcile against REST `/api/order_books`; gap recovery semantics 未確認.
- Private WS messages not re-delivered (official): recover via REST order details /
  transaction history.
