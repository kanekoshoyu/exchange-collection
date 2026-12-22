# MEXC — exchange-collection enrichment (W1-05)

Verified: **2026-12-22**. Worker local patch only — no PR/push, collector makes ONE PR.
Clone blocker known; built from existing asset copy (`exchange-collection-lighter/asset/mexc_*`,
51 spot paths / 11 WS channels) + patch `exchange-collection-patch-b-fix` + official docs check.
`www.mexc.com` page fetch was blocked in this environment; official facts below come from MEXC's
own announcement/changelog index (search-indexed, mexc.io mirror) + prior patch verification same day.
Collector: re-read primary `mexc.com/api-docs` pages before merge, esp. items marked unverified.

## Four numbers (proposal counting rule)

| File | Count | Schema completeness | Depth |
|---|---|---|---|
| `asset/mexc_spot_rest_openapi.yaml` | **53 paths / 68 ops** (was 51/62) | 436/436 declared properties typed = 100% of declared; field accuracy vs live docs NOT exhaustively diffed | Layer 1+2 (+rebate L3 inherited) |
| `asset/mexc_futures_rest_openapi.yaml` | **25 paths / 26 ops** (was 0 — spot-only gap closed at core level) | Envelope only; endpoint `data` untyped = effectively **0% typed endpoint fields** — do not codegen typed futures models yet | Layer 1 core only |
| `asset/mexc_spot_ws_asyncapi.yaml` | **13 channels** (12 data + control; was 11 wrong JSON channels) | **0% in-spec** — real schemas are protobuf `.proto`, wrapper approximated | Layer 1 |
| `asset/mexc_futures_ws_asyncapi.yaml` | **9 channels** (8 public + 1 private placeholder) | **0% in-spec** — protobuf, see below | Layer 1, private unverified |

Last verified: 2026-12-22. No official OpenAPI/AsyncAPI exists to vendor; all four files are
hand-maintained (`info.x-source`, `info.x-audited: 2026-12-22`). Official machine-readable spec =
protobuf only: `github.com/mexcdevelop/websocket-proto` (spot, 16 `.proto`, `PushDataV3ApiWrapper`
oneof of 15 types) and `github.com/mexcdevelop/websocket-future-proto` (futures).

## What was fixed / added

- **Spot WS host + wire format (was wrong):** `wbs.mexc.com/ws` + invented JSON channels
  (`{symbol}-trades`, "Coincheck" description) → `wss://wbs-api.mexc.com/ws`, real
  `spot@public.*.v3.api.pb@…` channels, `contentType: application/octet-stream`, `x-protobuf-message`
  per channel. Control plane is JSON `SUBSCRIPTION/UNSUBSCRIPTION/PING`.
- **@10ms removed:** aggregated deals/depth/bookTicker `@10ms` → `@50ms|@100ms` only
  (MEXC announcement, effective 2026-12-01 08:00 UTC).
- **Spot REST +2 paths:** `/api/v3/userDataStream` (POST create / PUT keepalive / DELETE close /
  GET query-all listenKeys — private WS was previously unusable from spec) and
  `/api/v3/apiKeyInfo` (GET/POST, documented in 2026-12-01 changelog).
- **Futures surface added (was missing entirely):** contract REST core (market/account/position/
  order) + futures WS. Separate files, not merged into spot — different host, auth, symbol format
  (`BTC_USDT` vs `BTCUSDT`).
- **Auth documented in-spec:** spot = `X-MEXC-APIKEY` header + `timestamp`/`recvWindow` +
  `signature`=HMAC-SHA256(secret,totalParams) hex query param. Futures = `ApiKey` + `Request-Time`
  + `Signature`=HMAC-SHA256(secret, accessKey+timestamp+requestParam) headers. Futures API needs
  KYC/KYB + authorization per MEXC 2026 announcements; order-placement endpoints have been flagged
  maintenance/restricted at times — verify live status before relying on `order/submit`.
- **Hosts:** spot REST `https://api.mexc.com`, spot WS `wss://wbs-api.mexc.com/ws`
  (private `?listenKey=…`, 60 min validity), futures REST `https://contract.mexc.com`,
  futures WS `wss://contract.mexc.com/edge?Trans-Protocol=Protobuf`. **No sandbox/testnet**
  in official docs (spot `POST /api/v3/order/test` only validates).
- **Limits:** spot REST weight IP 300/10s, UID 500/10s, 429→418 ban 2min–3days;
  spot WS 30 subs/conn, 100 req/s, 24h life, drop 30s unsubscribed / 60s idle.
  Futures WS limits: not found on official pages read — gap.

## Protobuf honesty

AsyncAPI cannot express the real payloads. Data frames are binary protobuf; the AsyncAPI
`payload` is a JSON-shape approximation of `PushDataV3ApiWrapper` (spot) / generic object
(futures). Codegen from these AsyncAPI files alone will NOT produce a working WS client —
converter must consume the `.proto` repos. Futures JSON downlink migration deadline was
2026-12-01 10:00 UTC; treat JSON futures pushes as dead.

## FIX / other protocols registry

| Item | Value |
|---|---|
| FIX offered | **未确认 / not found** — no mention on official MEXC API/institutional pages read 2026-12-22; secondary claims exist but no official dictionary/version/access terms found. Do not register as offered. |
| FIX version / dictionary / access | n/a (unconfirmed) |
| Protobuf/gRPC | Protobuf yes (WS data plane, both spot+futures, repos above); gRPC not found |
| On-chain surface | None (centralised venue) |
| Verified | 2026-12-22 |

## Gaps / unverified (collector must check on primary docs)

1. Futures REST field-level schemas (all endpoint `data` shapes), plan-order path spelling
   (`/private/planorder/place` vs `/private/plan/order`), stop-order / margin / transfer /
   sub-account futures endpoints not included (Layer 2).
2. Futures WS: private `push.personal.*` sub-channels, `sub.index.price`/`sub.fair.price`/
   `sub.funding.rate` method spellings, proto message names, connection limits.
3. Spot WS `increase.depth` channel spelling (proto type attested, channel string not re-read
   on primary page); miniTicker timezone parameter form.
4. Spot REST field-level diff vs current docs not exhaustive; error code 30035 (2026-10-23)
   noted, full error table not imported. Margin/convert/ETF surfaces beyond inherited file unchecked.
5. No live probe run (no account/credentials; public probe left to collector gate), no codegen
   compile run. Validation done: YAML parse + OpenAPI 3 / AsyncAPI 3 structure + internal
   `$ref` resolution on all 4 files — OK (`validate.py`).
6. Hindsight recall timed out (120s, empty) this run; retain attempted separately, see report.

## Sources

- Official: `https://www.mexc.com/api-docs/` (spot-v3 + futures), MEXC API-update announcements
  (2026-12-01 spot @50ms + futures protobuf migration), `github.com/mexcdevelop/websocket-proto`,
  `github.com/mexcdevelop/websocket-future-proto`, `github.com/mexcdevelop/mexc-api-demo`.
- Prior local work: `~/workspace/exchange-collection-patch-b-fix/` (host/protobuf/spot-only findings).
- Stale, do not sync: `mexcdevelop.github.io/apidocs/spot_v3_en/` (changelog ends 2025-02-24).
