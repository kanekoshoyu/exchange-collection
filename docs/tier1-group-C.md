# Worker C — Tier-1 P0 completions (2026-12-23)

Output only here (`asset/` + this README). No existing collector asset overwritten, no PR.
Existing companions stay separate: `binance_*` (spot), `krakenfutures_*`, `kucoin_classic_ws_asyncapi.yaml`.

## Files

| File | Source (official) | Mode | Size / count |
|---|---|---|---|
| `asset/binance_usdm_rest_openapi.yaml` | Binance Download-schema `.../core-trading-derivatives-trading-usd-s-m-futures/api/rest-api/1.0.0/schema.yaml` (developers.binance.com; fetched via developers.binance.info mirror, same path) | vendored OpenAPI 3.0.2, info annotated | 83 paths / 95 ops (`/fapi/*` 76 + `/futures/data/*` 7), prod `fapi.binance.com` + testnet |
| `asset/binance_usdm_ws_asyncapi.yaml` | Binance Download-schema `ws-streams` + `ws-api` 1.0.0 schemas, same catalog | mechanically converted to AsyncAPI 3.0; payload schemas verbatim | 39 channels (20 streams + userDataStream w/ 11 event schemas + 18 WS-API methods), 57 ops |
| `asset/binance_coinm_rest_openapi.yaml` | Binance Download-schema `.../core-trading-derivatives-trading-coin-m-futures/api/rest-api/1.0.0/schema.yaml` | vendored OpenAPI 3.0.2, info annotated | 60 paths / 70 ops (`/dapi/*` 54 + `/futures/data/*` 6), prod `dapi.binance.com` + testnet |
| `asset/binance_coinm_ws_asyncapi.yaml` | Binance Download-schema `ws-streams` + `ws-api` (COIN-M) | converted AsyncAPI 3.0, schemas verbatim | 32 channels (19 streams + userDataStream + 12 WS-API methods), 44 ops |
| `asset/kraken_rest_openapi.yaml` | `https://docs.kraken.com/openapi/spot-rest.yaml` | vendored OpenAPI 3.0.0 v1.1.0, info annotated | 82 paths / 85 ops, `api.kraken.com/0`; spot only, futures excluded |
| `asset/kraken_ws_asyncapi.yaml` | `docs.kraken.com/exchange/api-reference/spot-websocket-v2/<channel>.md` (18 pages) | authored AsyncAPI 3.0 (no official AsyncAPI found); fields mechanically extracted | 18 channels/methods (book, level3, ticker, trade, ohlc, instrument, executions, balances, add/amend/cancel_order, batch_add/cancel, cancel_all/after, ping, heartbeat, status), public+private+beta servers |
| `asset/kucoin_classic_rest_openapi.yaml` | `kucoin.com/docs-new` Classic REST per-endpoint OpenAPI fragments (llms.txt inventory, 276 pages) + 4 classic bullet-token pages from Classic WebSocket > Base Info | merged verbatim OpenAPI 3.0.1; per-op `x-source-url`, futures/broker ops carry operation-level `servers` | 237 paths / 262 ops; hosts api / api-futures / api-broker.kucoin.com |
| `asset/kucoin_uta_rest_openapi.yaml` | `kucoin.com/docs-new` UTA REST V2 fragments (97 pages) | merged verbatim OpenAPI 3.0.1 | 88 paths / 91 ops, all `/api/ua/v2/*`, host `api.kucoin.com` |
| `asset/kucoin_uta_ws_asyncapi.yaml` | `kucoin.com/docs-new` UTA WebSocket V2 pages (21) | authored AsyncAPI 3.0 (no official AsyncAPI); subscribe/response examples verbatim | 20 channels (9 public, 8 private, 3 trade), servers x-push-spot / x-push-futures / wsapi-push / wsapi |

IDs as briefed: `binance_usdm`, `binance_coinm`, `kraken`, `kucoin_classic_rest`, `kucoin_uta_rest`, `kucoin_uta_ws`.

## Decisions / gaps (nothing invented)

- Binance: `binance/binance-api-swagger` is deprecated and never covered `/fapi|/dapi`; the catalog Download-schema is the current official route. USD-M/COIN-M algo, convert, listenKey, `/futures/data/*` are inside the vendored REST schemas. Portfolio Margin `/papi`, Options `/eapi` are separate products, not included.
- Kraken WS: v2 only (recommended upstream); v1 maintained but not modelled. Nested field properties are flattened in payload schemas — source page per message in `x-source-url`; verify nesting/examples before strict codegen.
- KuCoin UTA = V2 only. UTA V1 (`/api/ua/v1/*`, 83 pages) and old UTA WS sit in upstream **Abandoned Endpoints** and are excluded. Earn/copy-trading/broker remain classic-only upstream (in classic file). UTA private-token page is also abandoned upstream (V2 signature auth) — not included; private-push auth flow should be re-verified against the Authentication page at integration time.
- KuCoin classic same path+method on spot vs futures hosts (6: `trade-fees`, `mark-price/{symbol}/current`, `timestamp`, `status`, `bullet-public`, `bullet-private`): spot variant kept as the operation, futures variant recorded in `x-host-variants` with source URL. OpenAPI cannot hold both under one path.
- KuCoin upstream fragment gaps: `DELETE /api/v1/stop-order/cancel` fragment omits parameters/responses (labelled `x-upstream-gap`, placeholder 200). 250 classic + 47 UTA ops lacked `operationId` upstream — generated deterministically as `method_path`, labelled `x-operationId-generated`.
- KuCoin UTA WS payload schemas: upstream `DataSchema` components are not exposed in the .md pages, so payloads are open objects with verbatim examples (`x-subscribe-example` / `x-response-example`). Do not codegen strict types from these alone.
- Auth signing (Binance query signature, Kraken HMAC-SHA512, KuCoin KC-API-SIGN) is documented in info/securitySchemes but not expressible in OpenAPI; per-endpoint params are as upstream.

## Validation

YAML parse all 9; local `$ref` resolution 0 bad (Binance WS 289/232, Kraken REST 316, KuCoin 9/12, Kraken WS 160, KuCoin UTA WS 129); duplicate operationIds 0; prefix purity checked (USD-M only fapi+futures/data, COIN-M only dapi+futures/data, KuCoin UTA only `/api/ua/v2`, classic no `/ua/`). No live calls, no credentials used.

Note: a sparse clone of Kucoin/kucoin-universal-sdk made during scouting was flagged by an execution-risk check and was not used/copied; KuCoin specs above were fetched directly from kucoin.com docs-new (SDK `spec/apis.csv` used only as a count cross-check: classic subset, 250 APIs, no UTA).
