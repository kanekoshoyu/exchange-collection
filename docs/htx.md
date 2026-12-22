# HTX (Huobi) — exchange-collection (20-wave worker)

Date checked: **2026-12-22**. Status: **authored** (not official).
HTX publishes **no official machine-readable OpenAPI/AsyncAPI** — verified
wave-2 (`~/workspace/exchange-collection-wave2-htx-coinex-deribit-bitstamp/`)
and re-checked 2026-12-22 against official docs. Specs below are authored
from official human-readable docs and labelled `x-authored: true`,
`x-official: false` in-file. Local commit/patch only; collector makes ONE PR.

## Assets

| File | Spec | Paths/Ops | Channels | Schema % | SHA-256 (16) |
|---|---|---:|---:|---:|---|
| `asset/htx_rest_openapi.yaml` | OpenAPI 3.0.3, authored | 42 / 42 | — | 59.5% typed response (25/42; rest `GenericEnvelope`) | `05569c081aeeeda1` |
| `asset/htx_ws_asyncapi.yaml` | AsyncAPI 3.0.0, authored | — / 48 ops | 24 | 100% channels with typed payload | `a2df97ff7e9a499c` |

Schema % definition: REST = operations whose 200 response is a typed
schema (not the generic envelope); WS = channels whose receive payload
is a named typed schema. All schemas `additionalProperties: true`
(authored core fields only — HTX adds fields frequently, see update record).

Coverage: spot public 11 + spot private 13 (account/order/algo),
USDT-M derivatives public 10 (legacy linear-swap market + v5
funding/OI/price-limit/liquidation), derivatives private v5 8.
WS: spot public 8 + spot private 3, derivatives public 6 + index 2 +
private 5. Depth: **core** (market/account/order/position/funding),
not full surface (HTX has 400+ endpoints across product lines).

## Hosts / auth (official docs, 2026-12-22)

| Product | REST | WS |
|---|---|---|
| Spot | `https://api.huobi.pro` (AWS: `api-aws.huobi.pro`) | `wss://api.huobi.pro/ws` market, `/feed` MBP/BBO, `/ws/v2` private; gzip frames, ping/pong |
| USDT-M derivatives | `https://api.hbdm.com` (`api.hbdm.vn` being discontinued — update record 2026-12-03) | `/linear-swap-ws` public, `/ws_index` index/mark, `/ws/v5/notification` private, `/linear-swap-trade` WS trade API |
| Coin-M swap / delivery | `api.hbdm.com` (`/swap-api/*`, `/api/v1/*`) | `/swap-ws`, `/ws` — registered, **not channelled** here |

Auth (private REST): query `AccessKeyId`, `SignatureMethod=HmacSHA256`,
`SignatureVersion=2`, `Timestamp` (UTC ISO8601), `Signature` =
base64 HMAC-SHA256 over `METHOD\nhost\npath\nsorted-query`.
WS private (spot `/ws/v2`): in-band auth, `signatureVersion=2.1`,
same HMAC construction over `GET/host/path/params`.
Public market data: no auth. Symbols: spot lowercase (`btcusdt`),
derivatives `BTC-USDT`.

⚠️ Derivatives migration: USDT-M futures API upgraded 2026 (v5);
old linear-swap trading interfaces discontinued after migration
deadline 2026-09-19 (official announcement), market data excepted.
This spec uses v5 for private derivatives; legacy paths kept only
for contract-info/market. Verify each v5 field against live docs
before codegen reliance — v5 schemas here are the thinnest part.

## FIX / other protocols (registry, not in OpenAPI/AsyncAPI count)

| Protocol | Status | Evidence |
|---|---|---|
| FIX (spot) | **Exists** — spot order + market-data interfaces, live 2025-03-06 15:00 GMT+8; dictionary/details in HTX OpenAPI docs portal (human-readable), no machine-readable FIX dictionary found 2026-12-22 | HTX announcement "Announcement on HTX Spot API Supporting FIX Protocol" (htx.com/support) |
| FIX (derivatives) | Not found in official docs checked 2026-12-22 | — |
| WS trade API | Exists (spot `/ws/trade`, deriv `/linear-swap-trade`) — request/response over WS; registered, only subscribe/auth modelled in AsyncAPI | official docs / SDK host tables |
| Official SDKs | Python/Java/C++/C#/Go under HuobiRDCenter (spot + contract) | wave-2 finding |
| Testnet | None found / closed | not verified live |

## Gaps (explicit)

- Not covered: margin (isolated/cross) loan/repay, wallet
  deposit/withdraw, sub-user, ETP, copy-trading, options,
  coin-M swap/delivery channels+private, unified-account v6,
  earn/grid bots, RPI order fields (added 2026-07/09/10).
- v5 private response schemas mostly generic envelope (main schema-% drag).
- Rate limits, error-code enum, pagination semantics: not modelled.
- No live account test (no account/spending per brief); endpoints
  grounded in official docs pages + update record, not probed signed.
- Legacy spot docs (huobiapi.github.io) changelog ends 2022-06;
  current source is htx.com/opend (update record latest 2026-12-03).

## Sources (official, fetched 2026-12-22)

- Spot: https://huobiapi.github.io/docs/spot/v1/en/
- Portal + update record: https://www.htx.com/en-us/opend/newApiPages/?id=record
- Derivatives v5 example: https://www.htx.com/en-us/opend/newApiPages/?id=8cb89359-77b5-11ed-9966-19b97d0c0bf (`/v5/market/funding_rate`, host `api.hbdm.com`)
- FIX: HTX support announcement 2025-03-06 (above)
- Prior: wave-2 README (no official spec verdict)

## Validation (2026-12-22)

YAML parses; all `$ref`s resolve (REST 81, WS 182); operationIds unique;
Official-spec validator not installed (pip install timed out 2026-12-22);
validation is structural (parse/refs/unique ids) for both files.
Collector: decide YAML vs JSON convention; re-verify v5 fields;
FIX dictionary needs portal access/human extraction if wanted.
