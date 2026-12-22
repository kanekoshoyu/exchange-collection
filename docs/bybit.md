# Bybit — exchange-collection asset

Verified **2026-12-22** against official docs. **No official OpenAPI or
AsyncAPI file is published by Bybit** (docs + changelog only; third-party
specs not vendored). Both specs here are hand-authored, codegen-ready
(typed schemas, enums, decimal-as-string), not skeletons.

## Files

| File | Content |
|---|---|
| `bybit_rest_openapi.yaml` | OpenAPI 3.0.3, **110 paths / 111 ops**, 86 schemas |
| `bybit_ws_asyncapi.yaml` | AsyncAPI 3.0.0, **22 channels / 22 ops**, 20 servers, 25 schemas |
| `protocols.yaml` | Registry: REST, WS public/private, WS order-entry, **FIX 4.4**, **SBE**, Bybit Pay |

Supersedes patch-a2 draft WS file (8 channels, TODO payloads) and the
old 82-path testnet-only REST asset.

## Hosts / auth

- REST: `api.bybit.com` (alt `api.bytick.com`, regional per registration
  site), `api-testnet.bybit.com`, `api-demo.bybit.com`.
  Auth HMAC-SHA256 or RSA-SHA256 over
  `timestamp+apiKey+recvWindow+(query|JSON body)`, `X-BAPI-*` headers
  (`X-BAPI-SIGN-TYPE=2` for RSA), recvWindow default 5000 ms.
  Limits 600 req/5 s/IP; per-UID per-endpoint (`retCode 10006`).
- WS: `stream.bybit.com` public spot/linear/inverse/option/rfq/event
  (event = MM only), `/v5/private`, `/v5/trade` (order entry),
  `/v5/public/misc/status`; testnet `stream-testnet.bybit.com`,
  demo `stream-demo.bybit.com` (private/trade). No `public/spread`
  (Spread Trading suspended 2026-12-01).
  Private/trade auth in-band `{op:auth,args:[key,expires,sig]}`,
  sig = HMAC/RSA over `GET/realtime+expires`; ping every 20 s;
  500 connections/5 min/domain; spot ≤10 args per subscribe.
- FIX 4.4 (Spot only): `fix-oe.bybit.com:9000` /
  `fix-oe-testnet.bybit.com:9000`, TLS, RSA keys only, custom tags
  30001–30051, no gap-fill, seq resets per session. No official FIX
  dictionary XML found — registered in `protocols.yaml`, not counted
  as OpenAPI/AsyncAPI.
- SBE (FIX SBE 1.0, MMWS): binary WS frames, e.g. `ob.50.sbe.{symbol}`;
  XML templates live inside official doc pages — extract verbatim
  before codegen. Registered only.

## Depth

REST orderbook `limit` / WS `orderbook.{depth}`: linear/inverse/spot
1/50/200/1000, option 25/100; `orderbook.full.{symbol}` delta-only +
REST `/v5/market/full-orderbook` snapshot (≤10,000 levels/side).

## Schema completeness (honest)

- REST typed `result`: **70/111 ops = 63%**; typed POST body
  **19/44 = 43%**. Core market/trade/position/account/asset paths are
  field-typed; remainder use `GenericResult`/`GenericRequest`
  (additionalProperties) — codegen compiles, fields untyped.
- WS typed payload: **20/22 channels = 91%** (`dcp`,
  `fiat.compliance.appeal` generic).

## Validation

YAML parses; all `$ref`s resolve (REST 63 refs, WS 45 refs, 0 missing);
`openapi-spec-validator` PASS on REST. No AsyncAPI validator available
in env — structural/ref check only. No live probing, no credentials,
no codegen compile run (collector gate).

## Gaps

Long-tail modules not yet included: earn, full crypto-loan, broker,
affiliate (beyond customer-info), RFQ, event-contract REST, alpha,
institutional (beyond 2026-12-17 liquidity), fiat/TM-onchain appeal
REST, convert long-tail. Changelog additions 2026-12-18/17 included.
Regional hostname table incomplete. FIX dictionary + SBE XML
extraction outstanding. Hand-maintain vs changelog:
https://bybit-exchange.github.io/docs/changelog/v5

## Sources (official, checked 2026-12-22)

- https://bybit-exchange.github.io/docs/v5/intro
- https://bybit-exchange.github.io/docs/v5/ws/connect
- https://bybit-exchange.github.io/docs/changelog/v5
- https://bybit-exchange.github.io/docs/fix-api/guide
- https://bybit-exchange.github.io/docs/v5/sbe/sbe-basic-info
