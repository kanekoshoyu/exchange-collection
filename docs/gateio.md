# Gate.io (gateio) — exchange-collection worker asset

Verified: **2026-12-22**. Worker patch only: local commit, no PR/push.
Collector merges `asset/` into the collection (`asset/gateio_*` naming
already matches repo convention).

## Four numbers

| Metric | Value |
|---|---|
| REST paths / operations | **463 paths / 537 ops** (OpenAPI 3.0.0, info `v4.106.195`, 649 component schemas) |
| WS channels | **61 channels / 122 operations** (AsyncAPI 3.0.0, authored; 8 servers) |
| Schema completeness | REST **99.89%** typed (5,267/5,273 component properties; 16 free-form objects); WS **100% typed of authored properties** (339/339) but result schemas are documented core fields only — not full field coverage |
| Last verified | 2026-12-22 (official docs + fresh upstream spec fetch + public probe) |

Depth: **Layer 1 complete** (tickers/book/trades/candles/orders/cancel/
positions/balances, spot+futures+delivery+options), **Layer 2 largely
present** in REST (margin/unified/wallet/sub-accounts/options/earn 44
paths), Layer 3 present upstream (p2p/launch/rebate/bot/otc/tradfi/
stock/crossex/alpha) because the official spec ships it all — not
separately audited.

## Files

- `asset/gateio_rest_openapi.yaml` — official spec, enriched.
  Upstream: `https://raw.githubusercontent.com/gate/gateapi-java/master/openapi.yaml`
  (official `gate` org; Gate docs state SDKs/docs are generated from
  the same OpenAPI spec). Fresh fetch 2026-12-22 is **byte-identical**
  to the wave2/patch-E local copy (sha256 `f96dbdbf9f74ae14…`).
  Enrichment only, paths/schemas untouched: (1) servers added from
  official docs — futures-alt `fx-api.gateio.ws`, testnet
  `api-testnet.gateapi.io` (upstream had only live +
  `fx-api-testnet.gateio.ws`); (2) `apiv4` security scheme now spells
  out KEY/Timestamp/SIGN HMAC-SHA512 signing (upstream named only the
  SIGN header); (3) `info.x-audited/x-source/x-enrichment`.
  Enriched file sha256 `b32e5e0a4abddf18…`.
  Top path segments: futures 65, earn 44, crossex 42, spot 28,
  options 24, unified 23, delivery 23, wallet 20, p2p 19, margin 18.
  Note: docs changelog top entry was v4.106.194 (2026-12-17,
  prediction-market endpoints) while the spec is already v4.106.195 —
  spec is ahead of the rendered changelog; re-fetch on a weekly cadence.
- `asset/gateio_ws_asyncapi.yaml` — **authored** (no official AsyncAPI
  found). Sources: official spot WS docs
  (`gate.com/docs/developers/apiv4/ws/en/`, `gate.com/docs/apiv4/ws/index.html`),
  futures WS docs (`gate.com/docs/developers/futures/ws/en/`), options
  WS docs (`gate.com/docs/developers/options/ws/en/`), checked
  2026-12-22. 61 channels: spot 23 (11 public incl. ping, 10 private,
  2 WS-API), futures 25 (12 public, 10 private, 3 WS-API; delivery
  reuses `futures.*` on delivery hosts, not double-counted),
  options 13 (7 public, 6 private).

## Auth / hosts

- REST live `https://api.gateio.ws/api/v4`; futures-only alt
  `https://fx-api.gateio.ws/api/v4`; testnet
  `https://api-testnet.gateapi.io/api/v4` (docs) /
  `https://fx-api-testnet.gateio.ws/api/v4` (upstream spec) — both
  kept, collector should confirm which testnet host is canonical.
- REST auth: headers `KEY`, `Timestamp` (Unix s, ≤60 s skew), `SIGN =
  HexEncode(HMAC_SHA512(secret, METHOD\nPATH\nQUERY\nHexEncode(SHA512(payload))\nTimestamp))`.
  No passphrase. Key permissions are per-product; IP whitelist if set.
  Public endpoints unauthenticated (upstream global `security` does
  not mark them per-operation — codegen must not force signing).
- WS hosts: spot `wss://api.gateio.ws/ws/v4/`; futures
  `wss://fx-ws.gateio.ws/v4/ws/{usdt,btc,usd1}` (+ `/usdt/sbe`);
  delivery `wss://fx-ws.gateio.ws/v4/ws/delivery/{usdt,btc}`;
  options `wss://op-ws.gateio.ws/v4/ws/usdt` (**unconfirmed form** —
  third-party SDKs use `op-ws.gateio.live/v4/ws`; verify before
  codegen); futures testnet `wss://ws-testnet.gate.com/v4/ws/futures/usdt`
  (docs) and `wss://fx-ws-testnet.gateio.ws/v4/ws/btc`.
- WS auth: per-request body `auth={method:api_key,KEY,SIGN}`,
  `SIGN=HexEncode(HMAC_SHA512(secret,"channel=<c>&event=<e>&time=<t>"))`,
  time ≤60 s skew. Envelope `{time,id?,channel,event,payload}` →
  `{time,time_ms,time_us?,channel,event,error,result}`; events
  subscribe/unsubscribe/update/all/api. Microsecond timestamps opt-in
  at handshake (`timeUnit: microsecond` header or `?timeUnit=microsecond`,
  lowercase only).

## FIX / other protocols registry

| Item | Provided? | Version | Dictionary/source | Access | Verified |
|---|---|---|---|---|---|
| FIX | **Unconfirmed — no official evidence found** | — | No official FIX doc/dictionary surfaced in Gate docs search 2026-12-22; third-party pages conflict (no public FIX vs FIX 4.2 institutional vs third-party FIX 4.4 gateway) and are not evidence | Unknown; assume application-only if it exists | 2026-12-22 |
| SBE / PB binary WS push | Yes (futures) | — | Official futures WS docs: SBE channels incl. trades/obu/book_ticker/tickers/candlesticks/order_book(_update)/usertrades/positions/orders; spot has no PB push | Same WS auth | 2026-12-22 |
| Announcements WS, CrossEx WS, Alpha/Agent surfaces | Exists per docs bundle/changelog mentions | — | Official docs mention CrossEx WS + Alpha/Agent in markdown bundle; channel lists not enumerated here | Unknown | 2026-12-22 (gap) |
| gRPC/Protobuf standalone | No evidence found | — | — | — | 2026-12-22 |

## Validation

- YAML parse + `$ref` resolution: REST 957 refs/649 unique, WS 428/199,
  **0 unresolved**; REST 537/537 ops have responses; AsyncAPI 3.0.0
  required sections present. No official validator binary available
  offline — collector CI should run OpenAPI/AsyncAPI validators +
  codegen compile (proposal GATE: that leg is **not** done here).
- Public probe 2026-12-22: `GET /spot/tickers?currency_pair=BTC_USDT`
  and `GET /futures/usdt/tickers?contract=BTC_USDT` returned live
  JSON matching spec field names (string decimals). No private/
  authenticated probe (no account/keys, by instruction).

## Gaps (explicit, not guessed)

1. WS result schemas = core documented fields; full per-channel field
   tables (incl. `*_v2`, obu/rpi variants, contract_stats,
   public_liquidates, cross_loan) need a field-by-field pass against
   the official markdown docs bundle before codegen trusts them.
2. WS-API order operations beyond login/order_place/order_batch_place
   (cancel/amend/query/batch spot) exist in docs/SDKs but were not
   enumerated from official pages here — unconfirmed list, omitted
   rather than invented.
3. Options WS host form unconfirmed (above); announcements/CrossEx WS
   channels not covered; delivery private-channel parity assumed from
   `futures.*` naming, not separately verified.
4. REST per-operation public/private marking absent upstream; testnet
   canonical host ambiguity (two hosts kept).
5. FIX unconfirmed (above). Private endpoints untested (no keys).
