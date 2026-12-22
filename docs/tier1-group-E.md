# Worker E — Tier-1 P1 collect: Mercado Bitcoin, Bitso, Bitkub, Coins.ph, Bitvavo

Retrieved/authored 2026-12-23. Official vendor spec where one exists, else authored from official
docs only — nothing invented. Authored schemas: properties from vendor field tables/examples,
`additionalProperties: true`, `required` only where the vendor marks it. Every authored/merged
operation carries `x-source`.

| Venue | REST | WS | Provenance |
|---|---|---|---|
| Mercado Bitcoin (`mercadobitcoin`) | 28 paths / 32 ops | 1 channel / 9 ops | REST: official vendor Swagger 2.0 `api.mercadobitcoin.net/api/v4/docs/swagger.yaml` (v5.36.1), mechanically converted to OpenAPI 3.0.3. WS: authored from official `ws.mercadobitcoin.net/docs/v0` markdown (v0.0.4). |
| Bitso (`bitso`) | 32 paths / 40 ops | 4 channels / 8 ops | Authored from official Trading guides (`docs.bitso.com/bitso-api/docs/*.md`, llms.txt index) + 9 official vendor OpenAPI fragments for Margin Trading reference (marked `x-vendor-openapi-fragment`). WS authored from official channel guides. |
| Bitkub (`bitkub`) | 26 paths / 29 ops | 4 channels / 9 ops | Authored from official `bitkub/bitkub-official-api-docs` markdown: `rest-v3.md` (15 ops) + `rest-v4.md` (14 ops), `websocket-public.md` + `websocket-private.md`. No vendor OpenAPI/AsyncAPI found. |
| Coins.ph (`coinsph`) | 105 paths / 110 ops | 2 channels / 18 ops | REST merged from official per-endpoint OpenAPI fragments embedded in `api.docs.coins.ph/reference/*.md` (192 reference pages enumerated; only `/openapi/*` paths kept). WS authored from official stream pages. |
| Bitvavo (`bitvavo`) | 27 paths / 31 ops | 68 channels / 34 ops | Official vendor specs verbatim from `docs.bitvavo.com/api-specs/exchange-rest-api.yaml` + `exchange-websocket-api.yaml` (v2.10.0), one documented fix below. |

All five venues have a WebSocket API; no WS file is missing.

## Scope decisions

- **Bitvavo**: Exchange REST/WS only. Institutional (subaccounts), Market Data Pro WS, RFQ WS and
  FIX specs exist at the same `api-specs/` index and were not collected.
- **Bitso**: Trading only. Payouts/Pay-Ins and Juno are separate vendor projects — excluded.
  Withdrawals/fundings now live in the Payouts project per current docs, so they are absent here.
  Margin v2 and v2alpha both kept (vendor publishes both).
- **Bitkub**: REST v3+v4 (v1/v2 deprecated by vendor, excluded). `market.trade.<symbol>` WS stream
  kept but marked deprecated — vendor says permanently closed 2026-05-18.
- **Coins.ph**: everything the vendor publishes under `/openapi/*`, including convert, sub-account,
  wallet, fiat/payments, ramp and virtual-account surfaces — no cherry-picking. 4 duplicate
  operations across pages kept first occurrence (`GET /openapi/v1/account`, `GET /openapi/v1/user/ip`,
  `POST /openapi/wallet/v1/withdraw/apply`, `GET /openapi/wallet/v1/deposit/address`).
- **Mercado Bitcoin**: REST v4 as published (incl. `/oauth2/token`, which vendor notes is outside
  the `/api/v4` context). WS is public-only; vendor private-messages page is "Under construction".

## Vendor defects / discrepancies found (flagged in specs, not silently fixed)

- **Bitvavo REST**: 31 response keys `4XX` are invalid in OpenAPI 3.0.2; renamed to `default`.
  2 of them were also mis-indented at operation level (outside `responses`); moved under `responses`.
  This is the only change to the vendor file.
- **Coins.ph REST fragments**: 3.1-style `type: ["string","null"]` converted to
  `type: string` + `nullable: true`; bare `exclusiveMinimum: true` without `minimum` dropped.
  WS host discrepancy: public `wss://stream.coins.ph/ws`, user-data
  `wss://wsapi.pro.coins.ph/openapi/ws/<listenKey>` per stream pages, but the listenKey reference
  page says `wss://stream.coins.ph/openapi/ws/<listenKey>`, and the local-order-book guide uses
  `wss://wsapi.pro.coins.ph/openapi/quote/stream`. All recorded.
- **Mercado WS**: subscribe table lists name `trades`, example uses `trade`; unsubscribe table
  repeats type `subscribe` (typo); orderbook field table says `ask`/`bid` objects, example uses
  `asks`/`bids` arrays of `[price, volume]`. Both forms recorded.
- **Bitso hosts**: guides show `stage.bitso.com/api/v3|v4`; vendor testing guide says production
  removes the stage/sandbox word (example `bitso.com/api/v3/withdrawals`), while the ledger guide
  uses `api.bitso.com/v3`. RFQ/margin use `api.bitso.com`. All listed as servers.
- **Bitkub WS**: public `wss://api.bitkub.com/websocket-api/<streamName>` (connect = subscribe,
  comma-combine), private `wss://stream.bitkub.com/v3/private` (auth message, 5 conns/key, 2h max).

## Auth / rate limits (from vendor docs)

- Mercado: OAuth2 client-credentials via `/oauth2/token`, Bearer header. 500 req/min total default.
- Bitso: `Authorization: Bitso <key>:<nonce>:<HMAC-SHA256(nonce+METHOD+path+body)>`.
  Public 60/min/IP, private 300/min/account (verified). WS public, no auth documented.
- Bitkub: `X-BTK-APIKEY` / `X-BTK-TIMESTAMP` / `X-BTK-SIGN` =
  HMAC-SHA256 hex of `{timestamp}{METHOD}{path}{?query|body}`.
- Coins.ph: `X-COINS-APIKEY`; TRADE/USER_DATA also HMAC-SHA256 `signature`+`timestamp`.
  120 req/min/IP and 180 req/min/UID, weighted. Regulatory flag (tier-1 list): BSP restricted
  inbound bank transfers to the Coins e-wallet entity from 2026-09-29 — verify before relying.
- Bitvavo: HMAC-SHA256 `Bitvavo-Access-*` headers (REST) / authenticate message (WS);
  1,000 weight points/min default. No sandbox documented.

## Validation (2026-12-23)

- All 5 REST files: YAML parse + `openapi-spec-validator` **PASS** + structural checks
  (all `$ref`s resolve, no duplicate operationIds, all path params declared, responses present).
- All 5 WS files: official `@asyncapi/parser` **parsed, 0 errors, 0 warnings** + ref/action checks.
- Counts above are from the validated files.

## Files

```
asset/mercadobitcoin_rest_openapi.yaml   asset/mercadobitcoin_ws_asyncapi.yaml
asset/bitso_rest_openapi.yaml            asset/bitso_ws_asyncapi.yaml
asset/bitkub_rest_openapi.yaml           asset/bitkub_ws_asyncapi.yaml
asset/coinsph_rest_openapi.yaml          asset/coinsph_ws_asyncapi.yaml
asset/bitvavo_rest_openapi.yaml          asset/bitvavo_ws_asyncapi.yaml
```

No PR opened (collector pattern).
