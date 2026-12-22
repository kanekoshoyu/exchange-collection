# exchange-collection

**Every exchange API, described once, in a format machines can read.**

[![doc](https://img.shields.io/badge/doc-daometric-blue)](https://daometric.com/exchange-collection)
[![license](https://img.shields.io/github/license/kanekoshoyu/exchange-collection)](https://github.com/kanekoshoyu/exchange-collection/blob/main/LICENSE)
[![discord](https://img.shields.io/discord/1153997271294283827)](https://discord.gg/q3j5MYdwnm)

Trading across exchanges usually means reading ten documentation sites,
hand-writing ten clients, and maintaining all of them forever — in every
language you use. This repo takes the other path: collect each exchange's
REST API as an [OpenAPI](https://www.openapis.org/) document and its
WebSocket API as an [AsyncAPI](https://www.asyncapi.com/) document, keep
them in one place, versioned, and generate the clients from there.

> [!IMPORTANT]
> Generated Rust clients live in
> [exchange-collection-rust](https://github.com/kanekoshoyu/exchange-collection-rust).
> Browse the specs at [daometric.com/exchange-collection](https://daometric.com/exchange-collection).

**222 venues · 391 spec files** — centralized exchanges,
orderbook perp DEXs, options venues, prediction markets and aggregators
(scope is labelled per venue in [`docs/`](./docs/)). For comparison, CCXT
covers 111 unique venues; this collection already goes well beyond that,
especially into venues CCXT does not cover.

## Why collect specs instead of writing another library?

Cross-exchange libraries exist — ccxt, hummingbot, barter-rs and friends —
and each is good at what it does. But they share one structural cost:
someone hand-writes and hand-maintains every exchange integration, inside
one framework, in one primary language. Add an exchange and a language and
the work multiplies: N exchanges × L languages.

A spec flips the arithmetic to N + L:

- **One description, many clients.** The same YAML generates a Rust client
  for production, a Python client for research, and whatever else the
  generators support — no per-language rewrite, no drift between them.
- **Docs and code can't quietly disagree.** When an exchange changes its
  API, the diff lands in one YAML file, in review. Generated code is
  rebuilt from it by CI, not patched by hand in five places.
- **No framework tax.** A generated client is just typed requests and
  typed messages. If you want a trading abstraction on top, that's a
  separate thin layer — see [guilder](https://github.com/kanekoshoyu/guilder),
  which defines trading traits over these generated models.
- **The long tail becomes reachable.** New perp DEXs launch with a REST +
  WebSocket API and prose docs, often no official SDK in your language.
  Authoring (or vendoring) one spec is a bounded, reviewable job — and
  once it's here, everyone downstream gets the client for free.

## How it fits together

```
exchange docs ──► asset/{exchange}_rest_openapi.yaml   (OpenAPI, REST)
              └─► asset/{exchange}_ws_asyncapi.yaml    (AsyncAPI, WebSocket)
                              │  codegen CI
                              ▼
              exchange-collection-rust (generated clients, versioned)
                              │  optional trait layer
                              ▼
              guilder (cross-exchange trading traits)
```

| location | feature |
| --- | --- |
| [`asset/`](./asset/) | OpenAPI and AsyncAPI YAML — the source of truth |
| [`docs/`](./docs/) | per-venue provenance, gaps, auth and environment notes |
| [`codegen/`](./codegen/README.md) | code generator written in Rust |
| [`index.html`](./index.html) | spec viewer, hosted at [daometric.com/exchange-collection](https://daometric.com/exchange-collection) |

## Guidelines

| specs | guidelines |
| --- | --- |
| OpenAPI format | `{exchange}_rest_openapi.yaml`, v3.x |
| AsyncAPI format | `{exchange}_ws_asyncapi.yaml`, v3.0.x |
| codegen | written in Rust |
| official codegen output | `rust`, `python` (coming soon) |
| unofficial support | `typescript` `csharp` `golang` `java` `dart` `kotlin` `php` `cplusplus` `scala` |

If an exchange publishes an official spec, we vendor it and record where
it came from in `docs/`. If it only publishes prose docs, we author the
spec from them and mark the source. Gaps are labelled, never invented.
Deprecated/dead venues are excluded.

## Other protocols: FIX, SBE, protobuf, …

Not added for now. We audited all venues: most also offer FIX (21 venues),
some SBE, protobuf, gRPC or GraphQL — but in almost every case these are
**optional extras, usually institutional-gated**, and REST + WebSocket is
sufficient to trade: 58/68 audited venues need nothing else, and no venue's
main product requires FIX to place orders. The known exceptions are
labelled in `docs/` (e.g. Paradex SBE market data, MEXC protobuf WS
downlink, dYdX/GMX/Phoenix on-chain writes).

We are keen to integrate these protocols properly once there is a
collective idea for how — a FIX dictionary / SBE schema / `.proto`
registry alongside the OpenAPI/AsyncAPI assets is the obvious shape.
Ideas and PRs welcome; open an issue to discuss.

## Exchange list

Alphabetical. `done` = spec YAML in `asset/` and parse-validated; click a
venue name for its provenance/gaps note where one exists. **Beeceptor
Mock Server** gives you an instant mock of the REST API from its OpenAPI
spec — handy for client development without an account.

| Exchange | REST (OpenAPI) | WS (AsyncAPI) | Beeceptor Mock Server |
| --- | --- | --- | --- |
| ace | [done](./asset/ace_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/ace_rest_openapi.yaml) |
| [aevo](./docs/aevo.md) | [done](./asset/aevo_rest_openapi.yaml) | [done](./asset/aevo_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/aevo_rest_openapi.yaml) |
| alpaca | [done](./asset/alpaca_rest_openapi.yaml) | [done](./asset/alpaca_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/alpaca_rest_openapi.yaml) |
| altcointrader | [done](./asset/altcointrader_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/altcointrader_rest_openapi.yaml) |
| [apex](./docs/apex.md) | [done](./asset/apex_rest_openapi.yaml) | [done](./asset/apex_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/apex_rest_openapi.yaml) |
| archprime | [done](./asset/archprime_rest_openapi.yaml) | [done](./asset/archprime_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/archprime_rest_openapi.yaml) |
| arcus | [done](./asset/arcus_rest_openapi.yaml) | [done](./asset/arcus_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/arcus_rest_openapi.yaml) |
| aster_bapi | [done](./asset/aster_bapi_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/aster_bapi_rest_openapi.yaml) |
| aster_chain | [done](./asset/aster_chain_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/aster_chain_rest_openapi.yaml) |
| aster_futures | [done](./asset/aster_futures_rest_openapi.yaml) | [done](./asset/aster_futures_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/aster_futures_rest_openapi.yaml) |
| aster_spot | [done](./asset/aster_spot_rest_openapi.yaml) | [done](./asset/aster_spot_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/aster_spot_rest_openapi.yaml) |
| [backpack](./docs/backpack.md) | [done](./asset/backpack_rest_openapi.yaml) | [done](./asset/backpack_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/backpack_rest_openapi.yaml) |
| balancer | [done](./asset/balancer_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/balancer_rest_openapi.yaml) |
| based_atlas | [done](./asset/based_atlas_rest_openapi.yaml) | [done](./asset/based_atlas_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/based_atlas_rest_openapi.yaml) |
| bequant | [done](./asset/bequant_rest_openapi.yaml) | [done](./asset/bequant_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/bequant_rest_openapi.yaml) |
| betfair | [done](./asset/betfair_rest_openapi.yaml) | [done](./asset/betfair_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/betfair_rest_openapi.yaml) |
| biconomy | [done](./asset/biconomy_rest_openapi.yaml) | [done](./asset/biconomy_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/biconomy_rest_openapi.yaml) |
| bigone | [done](./asset/bigone_rest_openapi.yaml) | [done](./asset/bigone_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/bigone_rest_openapi.yaml) |
| [binance](./docs/binance.md) | [done](./asset/binance_rest_openapi.yaml) | [done](./asset/binance_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/binance_rest_openapi.yaml) |
| binance_coinm | [done](./asset/binance_coinm_rest_openapi.yaml) | [done](./asset/binance_coinm_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/binance_coinm_rest_openapi.yaml) |
| binance_usdm | [done](./asset/binance_usdm_rest_openapi.yaml) | [done](./asset/binance_usdm_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/binance_usdm_rest_openapi.yaml) |
| binanceus | [done](./asset/binanceus_rest_openapi.yaml) | [done](./asset/binanceus_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/binanceus_rest_openapi.yaml) |
| bingx | [done](./asset/bingx_rest_openapi.yaml) | [done](./asset/bingx_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/bingx_rest_openapi.yaml) |
| bit2c | [done](./asset/bit2c_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/bit2c_rest_openapi.yaml) |
| bit2me | [done](./asset/bit2me_rest_openapi.yaml) | [done](./asset/bit2me_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/bit2me_rest_openapi.yaml) |
| bitbank | [done](./asset/bitbank_rest_openapi.yaml) | [done](./asset/bitbank_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/bitbank_rest_openapi.yaml) |
| bitbns | [done](./asset/bitbns_rest_openapi.yaml) | [done](./asset/bitbns_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/bitbns_rest_openapi.yaml) |
| bitexen | [done](./asset/bitexen_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/bitexen_rest_openapi.yaml) |
| bitfinex | [done](./asset/bitfinex_rest_openapi.yaml) | [done](./asset/bitfinex_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/bitfinex_rest_openapi.yaml) |
| bitflyer | [done](./asset/bitflyer_rest_openapi.yaml) | [done](./asset/bitflyer_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/bitflyer_rest_openapi.yaml) |
| bitget_classic_v2 | [done](./asset/bitget_classic_v2_rest_openapi.yaml) | [done](./asset/bitget_classic_v2_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/bitget_classic_v2_rest_openapi.yaml) |
| bitget_uta_v3 | [done](./asset/bitget_uta_v3_rest_openapi.yaml) | [done](./asset/bitget_uta_v3_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/bitget_uta_v3_rest_openapi.yaml) |
| bithumb | [done](./asset/bithumb_rest_openapi.yaml) | [done](./asset/bithumb_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/bithumb_rest_openapi.yaml) |
| bitkub | [done](./asset/bitkub_rest_openapi.yaml) | [done](./asset/bitkub_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/bitkub_rest_openapi.yaml) |
| bitmart | [done](./asset/bitmart_rest_openapi.yaml) | [done](./asset/bitmart_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/bitmart_rest_openapi.yaml) |
| bitnomial | [done](./asset/bitnomial_rest_openapi.yaml) | [done](./asset/bitnomial_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/bitnomial_rest_openapi.yaml) |
| bitoasis | [done](./asset/bitoasis_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/bitoasis_rest_openapi.yaml) |
| bitopro | [done](./asset/bitopro_rest_openapi.yaml) | [done](./asset/bitopro_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/bitopro_rest_openapi.yaml) |
| bitpanda | [done](./asset/bitpanda_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/bitpanda_rest_openapi.yaml) |
| bitrue | [done](./asset/bitrue_rest_openapi.yaml) | [done](./asset/bitrue_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/bitrue_rest_openapi.yaml) |
| bitso | [done](./asset/bitso_rest_openapi.yaml) | [done](./asset/bitso_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/bitso_rest_openapi.yaml) |
| bitstamp | [done](./asset/bitstamp_rest_openapi.yaml) | [done](./asset/bitstamp_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/bitstamp_rest_openapi.yaml) |
| bittrade | [done](./asset/bittrade_rest_openapi.yaml) | [done](./asset/bittrade_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/bittrade_rest_openapi.yaml) |
| bitunix | [done](./asset/bitunix_rest_openapi.yaml) | [done](./asset/bitunix_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/bitunix_rest_openapi.yaml) |
| bitvavo | [done](./asset/bitvavo_rest_openapi.yaml) | [done](./asset/bitvavo_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/bitvavo_rest_openapi.yaml) |
| [bitwyre](./docs/bitwyre.md) | [done](./asset/bitwyre_rest_openapi.yaml) | [done](./asset/bitwyre_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/bitwyre_rest_openapi.yaml) |
| blockchaincom | [done](./asset/blockchaincom_rest_openapi.yaml) | [done](./asset/blockchaincom_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/blockchaincom_rest_openapi.yaml) |
| blofin | [done](./asset/blofin_rest_openapi.yaml) | [done](./asset/blofin_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/blofin_rest_openapi.yaml) |
| brasilbitcoin | [done](./asset/brasilbitcoin_rest_openapi.yaml) | [done](./asset/brasilbitcoin_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/brasilbitcoin_rest_openapi.yaml) |
| bsdex | [done](./asset/bsdex_rest_openapi.yaml) | [done](./asset/bsdex_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/bsdex_rest_openapi.yaml) |
| btcbox | [done](./asset/btcbox_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/btcbox_rest_openapi.yaml) |
| btcmarkets | [done](./asset/btcmarkets_rest_openapi.yaml) | [done](./asset/btcmarkets_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/btcmarkets_rest_openapi.yaml) |
| btcturk | [done](./asset/btcturk_rest_openapi.yaml) | [done](./asset/btcturk_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/btcturk_rest_openapi.yaml) |
| btse | [done](./asset/btse_rest_openapi.yaml) | [done](./asset/btse_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/btse_rest_openapi.yaml) |
| buda | [done](./asset/buda_rest_openapi.yaml) | [done](./asset/buda_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/buda_rest_openapi.yaml) |
| bulk | [done](./asset/bulk_rest_openapi.yaml) | [done](./asset/bulk_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/bulk_rest_openapi.yaml) |
| [bullet](./docs/bullet.md) | [done](./asset/bullet_rest_openapi.yaml) | [done](./asset/bullet_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/bullet_rest_openapi.yaml) |
| bullish | [done](./asset/bullish_rest_openapi.yaml) | [done](./asset/bullish_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/bullish_rest_openapi.yaml) |
| busha | [done](./asset/busha_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/busha_rest_openapi.yaml) |
| [bybit](./docs/bybit.md) | [done](./asset/bybit_rest_openapi.yaml) | [done](./asset/bybit_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/bybit_rest_openapi.yaml) |
| carbon | [done](./asset/carbon_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/carbon_rest_openapi.yaml) |
| cex | [done](./asset/cex_rest_openapi.yaml) | [done](./asset/cex_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/cex_rest_openapi.yaml) |
| [coinbase](./docs/coinbase.md) | [done](./asset/coinbase_rest_openapi.yaml) | [done](./asset/coinbase_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/coinbase_rest_openapi.yaml) |
| coinbaseexchange | [done](./asset/coinbaseexchange_rest_openapi.yaml) | [done](./asset/coinbaseexchange_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/coinbaseexchange_rest_openapi.yaml) |
| [coincheck](./docs/coincheck.md) | [done](./asset/coincheck_rest_openapi.yaml) | [done](./asset/coincheck_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/coincheck_rest_openapi.yaml) |
| coindcx | [done](./asset/coindcx_rest_openapi.yaml) | [done](./asset/coindcx_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/coindcx_rest_openapi.yaml) |
| coinhako | [done](./asset/coinhako_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/coinhako_rest_openapi.yaml) |
| coinjar | [done](./asset/coinjar_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/coinjar_rest_openapi.yaml) |
| coinmate | [done](./asset/coinmate_rest_openapi.yaml) | [done](./asset/coinmate_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/coinmate_rest_openapi.yaml) |
| coinone | [done](./asset/coinone_rest_openapi.yaml) | [done](./asset/coinone_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/coinone_rest_openapi.yaml) |
| coinsph | [done](./asset/coinsph_rest_openapi.yaml) | [done](./asset/coinsph_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/coinsph_rest_openapi.yaml) |
| coinspot | [done](./asset/coinspot_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/coinspot_rest_openapi.yaml) |
| coinstore | [done](./asset/coinstore_rest_openapi.yaml) | [done](./asset/coinstore_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/coinstore_rest_openapi.yaml) |
| cointr | [done](./asset/cointr_rest_openapi.yaml) | [done](./asset/cointr_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/cointr_rest_openapi.yaml) |
| coinw | [done](./asset/coinw_rest_openapi.yaml) | [done](./asset/coinw_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/coinw_rest_openapi.yaml) |
| cowswap | [done](./asset/cowswap_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/cowswap_rest_openapi.yaml) |
| cryptocom | [done](./asset/cryptocom_rest_openapi.yaml) | [done](./asset/cryptocom_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/cryptocom_rest_openapi.yaml) |
| cryptomarket | [done](./asset/cryptomarket_rest_openapi.yaml) | [done](./asset/cryptomarket_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/cryptomarket_rest_openapi.yaml) |
| decibel | [done](./asset/decibel_rest_openapi.yaml) | [done](./asset/decibel_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/decibel_rest_openapi.yaml) |
| deepcoin | [done](./asset/deepcoin_rest_openapi.yaml) | [done](./asset/deepcoin_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/deepcoin_rest_openapi.yaml) |
| definitive_flash | [done](./asset/definitive_flash_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/definitive_flash_rest_openapi.yaml) |
| delta | [done](./asset/delta_rest_openapi.yaml) | [done](./asset/delta_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/delta_rest_openapi.yaml) |
| deribit | [done](./asset/deribit_rest_openapi.yaml) | [done](./asset/deribit_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/deribit_rest_openapi.yaml) |
| derive | [done](./asset/derive_rest_openapi.yaml) | [done](./asset/derive_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/derive_rest_openapi.yaml) |
| digifinex | [done](./asset/digifinex_rest_openapi.yaml) | [done](./asset/digifinex_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/digifinex_rest_openapi.yaml) |
| digitalx | [done](./asset/digitalx_rest_openapi.yaml) | [done](./asset/digitalx_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/digitalx_rest_openapi.yaml) |
| [dydx](./docs/dydx.md) | [done](./asset/dydx_rest_openapi.yaml) | [done](./asset/dydx_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/dydx_rest_openapi.yaml) |
| [edgex](./docs/edgex.md) | [done](./asset/edgex_rest_openapi.yaml) | [done](./asset/edgex_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/edgex_rest_openapi.yaml) |
| ekubo | [done](./asset/ekubo_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/ekubo_rest_openapi.yaml) |
| ekubo_quoter | [done](./asset/ekubo_quoter_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/ekubo_quoter_rest_openapi.yaml) |
| entropyio | [done](./asset/entropyio_rest_openapi.yaml) | [done](./asset/entropyio_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/entropyio_rest_openapi.yaml) |
| etoro | [done](./asset/etoro_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/etoro_rest_openapi.yaml) |
| [extended](./docs/extended.md) | [done](./asset/extended_rest_openapi.yaml) | [done](./asset/extended_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/extended_rest_openapi.yaml) |
| firi | [done](./asset/firi_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/firi_rest_openapi.yaml) |
| foxbit | [done](./asset/foxbit_rest_openapi.yaml) | [done](./asset/foxbit_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/foxbit_rest_openapi.yaml) |
| gains | [done](./asset/gains_rest_openapi.yaml) | [done](./asset/gains_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/gains_rest_openapi.yaml) |
| [gateio](./docs/gateio.md) | [done](./asset/gateio_rest_openapi.yaml) | [done](./asset/gateio_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/gateio_rest_openapi.yaml) |
| gemini | [done](./asset/gemini_rest_openapi.yaml) | [done](./asset/gemini_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/gemini_rest_openapi.yaml) |
| gmocoin | [done](./asset/gmocoin_rest_openapi.yaml) | [done](./asset/gmocoin_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/gmocoin_rest_openapi.yaml) |
| [gmx](./docs/gmx.md) | [done](./asset/gmx_rest_openapi.yaml) | [done](./asset/gmx_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/gmx_rest_openapi.yaml) |
| gmxv2 | [done](./asset/gmxv2_rest_openapi.yaml) | [done](./asset/gmxv2_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/gmxv2_rest_openapi.yaml) |
| gopax | [done](./asset/gopax_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/gopax_rest_openapi.yaml) |
| [grvt](./docs/grvt.md) | [done](./asset/grvt_rest_openapi.yaml) | [done](./asset/grvt_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/grvt_rest_openapi.yaml) |
| gum | [done](./asset/gum_rest_openapi.yaml) | [done](./asset/gum_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/gum_rest_openapi.yaml) |
| [hashkey](./docs/hashkey.md) | [done](./asset/hashkey_rest_openapi.yaml) | [done](./asset/hashkey_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/hashkey_rest_openapi.yaml) |
| hata | [done](./asset/hata_rest_openapi.yaml) | [done](./asset/hata_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/hata_rest_openapi.yaml) |
| [hibachi](./docs/hibachi.md) | [done](./asset/hibachi_rest_openapi.yaml) | [done](./asset/hibachi_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/hibachi_rest_openapi.yaml) |
| hotcoin | [done](./asset/hotcoin_rest_openapi.yaml) | [done](./asset/hotcoin_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/hotcoin_rest_openapi.yaml) |
| [htx](./docs/htx.md) | [done](./asset/htx_rest_openapi.yaml) | [done](./asset/htx_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/htx_rest_openapi.yaml) |
| hunch | [done](./asset/hunch_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/hunch_rest_openapi.yaml) |
| [hyperliquid](./docs/hyperliquid.md) | [done](./asset/hyperliquid_rest_openapi.yaml) | [done](./asset/hyperliquid_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/hyperliquid_rest_openapi.yaml) |
| independentreserve | [done](./asset/independentreserve_rest_openapi.yaml) | [done](./asset/independentreserve_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/independentreserve_rest_openapi.yaml) |
| indodax | [done](./asset/indodax_rest_openapi.yaml) | [done](./asset/indodax_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/indodax_rest_openapi.yaml) |
| injective | [done](./asset/injective_rest_openapi.yaml) | [done](./asset/injective_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/injective_rest_openapi.yaml) |
| interactivebrokers | [done](./asset/interactivebrokers_rest_openapi.yaml) | [done](./asset/interactivebrokers_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/interactivebrokers_rest_openapi.yaml) |
| jucoin | [done](./asset/jucoin_rest_openapi.yaml) | [done](./asset/jucoin_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/jucoin_rest_openapi.yaml) |
| jupiter | [done](./asset/jupiter_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/jupiter_rest_openapi.yaml) |
| kalshi | [done](./asset/kalshi_rest_openapi.yaml) | [done](./asset/kalshi_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/kalshi_rest_openapi.yaml) |
| kalshi_perps | [done](./asset/kalshi_perps_rest_openapi.yaml) | [done](./asset/kalshi_perps_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/kalshi_perps_rest_openapi.yaml) |
| katana | [done](./asset/katana_rest_openapi.yaml) | [done](./asset/katana_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/katana_rest_openapi.yaml) |
| kraken | [done](./asset/kraken_rest_openapi.yaml) | [done](./asset/kraken_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/kraken_rest_openapi.yaml) |
| [krakenfutures](./docs/krakenfutures.md) | [done](./asset/krakenfutures_rest_openapi.yaml) | [done](./asset/krakenfutures_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/krakenfutures_rest_openapi.yaml) |
| kucoin_classic | [done](./asset/kucoin_classic_rest_openapi.yaml) | [done](./asset/kucoin_classic_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/kucoin_classic_rest_openapi.yaml) |
| kucoin_uta | [done](./asset/kucoin_uta_rest_openapi.yaml) | [done](./asset/kucoin_uta_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/kucoin_uta_rest_openapi.yaml) |
| kuna | [done](./asset/kuna_rest_openapi.yaml) | [done](./asset/kuna_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/kuna_rest_openapi.yaml) |
| kyberswap | [done](./asset/kyberswap_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/kyberswap_rest_openapi.yaml) |
| lbank | [done](./asset/lbank_rest_openapi.yaml) | [done](./asset/lbank_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/lbank_rest_openapi.yaml) |
| lifi | [done](./asset/lifi_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/lifi_rest_openapi.yaml) |
| [lighter](./docs/lighter.md) | [done](./asset/lighter_rest_openapi.yaml) | [done](./asset/lighter_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/lighter_rest_openapi.yaml) |
| [lighterrh](./docs/lighterrh.md) | [done](./asset/lighterrh_rest_openapi.yaml) | [done](./asset/lighterrh_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/lighterrh_rest_openapi.yaml) |
| limitless | [done](./asset/limitless_rest_openapi.yaml) | [done](./asset/limitless_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/limitless_rest_openapi.yaml) |
| luno | [done](./asset/luno_rest_openapi.yaml) | [done](./asset/luno_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/luno_rest_openapi.yaml) |
| maicoin | [done](./asset/maicoin_rest_openapi.yaml) | [done](./asset/maicoin_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/maicoin_rest_openapi.yaml) |
| manifold | [done](./asset/manifold_rest_openapi.yaml) | [done](./asset/manifold_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/manifold_rest_openapi.yaml) |
| matchbook | [done](./asset/matchbook_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/matchbook_rest_openapi.yaml) |
| mercadobitcoin | [done](./asset/mercadobitcoin_rest_openapi.yaml) | [done](./asset/mercadobitcoin_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/mercadobitcoin_rest_openapi.yaml) |
| meridian | [done](./asset/meridian_rest_openapi.yaml) | [done](./asset/meridian_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/meridian_rest_openapi.yaml) |
| metaculus | [done](./asset/metaculus_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/metaculus_rest_openapi.yaml) |
| meteora | [done](./asset/meteora_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/meteora_rest_openapi.yaml) |
| mexc_futures | [done](./asset/mexc_futures_rest_openapi.yaml) | [done](./asset/mexc_futures_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/mexc_futures_rest_openapi.yaml) |
| mexc_spot | [done](./asset/mexc_spot_rest_openapi.yaml) | [done](./asset/mexc_spot_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/mexc_spot_rest_openapi.yaml) |
| mudrex | [done](./asset/mudrex_rest_openapi.yaml) | [done](./asset/mudrex_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/mudrex_rest_openapi.yaml) |
| myriad | [done](./asset/myriad_rest_openapi.yaml) | [done](./asset/myriad_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/myriad_rest_openapi.yaml) |
| n1 | [done](./asset/n1_rest_openapi.yaml) | [done](./asset/n1_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/n1_rest_openapi.yaml) |
| [nado](./docs/nado.md) | [done](./asset/nado_rest_openapi.yaml) | [done](./asset/nado_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/nado_rest_openapi.yaml) |
| nbx | [done](./asset/nbx_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/nbx_rest_openapi.yaml) |
| ndax | [done](./asset/ndax_rest_openapi.yaml) | [done](./asset/ndax_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/ndax_rest_openapi.yaml) |
| nobitex | [done](./asset/nobitex_rest_openapi.yaml) | [done](./asset/nobitex_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/nobitex_rest_openapi.yaml) |
| novadax | [done](./asset/novadax_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/novadax_rest_openapi.yaml) |
| novig | [done](./asset/novig_rest_openapi.yaml) | [done](./asset/novig_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/novig_rest_openapi.yaml) |
| odos | [done](./asset/odos_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/odos_rest_openapi.yaml) |
| [okx](./docs/okx.md) | [done](./asset/okx_rest_openapi.yaml) | [done](./asset/okx_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/okx_rest_openapi.yaml) |
| ondoperps | [done](./asset/ondoperps_rest_openapi.yaml) | [done](./asset/ondoperps_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/ondoperps_rest_openapi.yaml) |
| oneinch | [done](./asset/oneinch_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/oneinch_rest_openapi.yaml) |
| onetrading | [done](./asset/onetrading_rest_openapi.yaml) | [done](./asset/onetrading_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/onetrading_rest_openapi.yaml) |
| [orderly](./docs/orderly.md) | [done](./asset/orderly_rest_openapi.yaml) | [done](./asset/orderly_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/orderly_rest_openapi.yaml) |
| orderly_sv | [done](./asset/orderly_sv_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/orderly_sv_rest_openapi.yaml) |
| osl | [done](./asset/osl_rest_openapi.yaml) | [done](./asset/osl_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/osl_rest_openapi.yaml) |
| [ostium](./docs/ostium.md) | [done](./asset/ostium_rest_openapi.yaml) | [done](./asset/ostium_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/ostium_rest_openapi.yaml) |
| ourbit | [done](./asset/ourbit_rest_openapi.yaml) | [done](./asset/ourbit_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/ourbit_rest_openapi.yaml) |
| overtime | [done](./asset/overtime_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/overtime_rest_openapi.yaml) |
| ovex | [done](./asset/ovex_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/ovex_rest_openapi.yaml) |
| [pacifica](./docs/pacifica.md) | [done](./asset/pacifica_rest_openapi.yaml) | [done](./asset/pacifica_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/pacifica_rest_openapi.yaml) |
| [paradex](./docs/paradex.md) | [done](./asset/paradex_rest_openapi.yaml) | [done](./asset/paradex_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/paradex_rest_openapi.yaml) |
| paradex_testnet | [done](./asset/paradex_testnet_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/paradex_testnet_rest_openapi.yaml) |
| paragon | [done](./asset/paragon_rest_openapi.yaml) | [done](./asset/paragon_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/paragon_rest_openapi.yaml) |
| paribu | [done](./asset/paribu_rest_openapi.yaml) | [done](./asset/paribu_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/paribu_rest_openapi.yaml) |
| paymium | [done](./asset/paymium_rest_openapi.yaml) | [done](./asset/paymium_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/paymium_rest_openapi.yaml) |
| perpcity | [done](./asset/perpcity_rest_openapi.yaml) | [done](./asset/perpcity_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/perpcity_rest_openapi.yaml) |
| perpl | [done](./asset/perpl_rest_openapi.yaml) | [done](./asset/perpl_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/perpl_rest_openapi.yaml) |
| phemex | [done](./asset/phemex_rest_openapi.yaml) | [done](./asset/phemex_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/phemex_rest_openapi.yaml) |
| phoenix | [done](./asset/phoenix_rest_openapi.yaml) | [done](./asset/phoenix_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/phoenix_rest_openapi.yaml) |
| poloniex | [done](./asset/poloniex_rest_openapi.yaml) | [done](./asset/poloniex_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/poloniex_rest_openapi.yaml) |
| polymarket | [done](./asset/polymarket_rest_openapi.yaml) | [done](./asset/polymarket_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/polymarket_rest_openapi.yaml) |
| powertrade | [done](./asset/powertrade_rest_openapi.yaml) | [done](./asset/powertrade_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/powertrade_rest_openapi.yaml) |
| predictfun | [done](./asset/predictfun_rest_openapi.yaml) | [done](./asset/predictfun_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/predictfun_rest_openapi.yaml) |
| predictit | [done](./asset/predictit_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/predictit_rest_openapi.yaml) |
| premia | [done](./asset/premia_rest_openapi.yaml) | [done](./asset/premia_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/premia_rest_openapi.yaml) |
| probable | [done](./asset/probable_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/probable_rest_openapi.yaml) |
| prophetx | [done](./asset/prophetx_rest_openapi.yaml) | [done](./asset/prophetx_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/prophetx_rest_openapi.yaml) |
| qfex | [done](./asset/qfex_rest_openapi.yaml) | [done](./asset/qfex_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/qfex_rest_openapi.yaml) |
| qfex_mds | / | [done](./asset/qfex_mds_ws_asyncapi.yaml) |  |
| quidax | [done](./asset/quidax_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/quidax_rest_openapi.yaml) |
| raydium | [done](./asset/raydium_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/raydium_rest_openapi.yaml) |
| reku | [done](./asset/reku_rest_openapi.yaml) | [done](./asset/reku_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/reku_rest_openapi.yaml) |
| revolutx | [done](./asset/revolutx_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/revolutx_rest_openapi.yaml) |
| [reya](./docs/reya.md) | [done](./asset/reya_rest_openapi.yaml) | [done](./asset/reya_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/reya_rest_openapi.yaml) |
| ripio | [done](./asset/ripio_rest_openapi.yaml) | [done](./asset/ripio_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/ripio_rest_openapi.yaml) |
| risex | [done](./asset/risex_rest_openapi.yaml) | [done](./asset/risex_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/risex_rest_openapi.yaml) |
| robinhood | [done](./asset/robinhood_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/robinhood_rest_openapi.yaml) |
| safello | [done](./asset/safello_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/safello_rest_openapi.yaml) |
| smarkets | [done](./asset/smarkets_rest_openapi.yaml) | [done](./asset/smarkets_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/smarkets_rest_openapi.yaml) |
| sodex | [done](./asset/sodex_rest_openapi.yaml) | [done](./asset/sodex_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/sodex_rest_openapi.yaml) |
| stormtrade | [done](./asset/stormtrade_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/stormtrade_rest_openapi.yaml) |
| strikefinance | [done](./asset/strikefinance_rest_openapi.yaml) | [done](./asset/strikefinance_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/strikefinance_rest_openapi.yaml) |
| superex | [done](./asset/superex_rest_openapi.yaml) | [done](./asset/superex_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/superex_rest_openapi.yaml) |
| sxbet | [done](./asset/sxbet_rest_openapi.yaml) | [done](./asset/sxbet_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/sxbet_rest_openapi.yaml) |
| synfutures | [done](./asset/synfutures_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/synfutures_rest_openapi.yaml) |
| synthetix | [done](./asset/synthetix_rest_openapi.yaml) | [done](./asset/synthetix_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/synthetix_rest_openapi.yaml) |
| tapbit | [done](./asset/tapbit_rest_openapi.yaml) | [done](./asset/tapbit_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/tapbit_rest_openapi.yaml) |
| thalex | [done](./asset/thalex_rest_openapi.yaml) | [done](./asset/thalex_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/thalex_rest_openapi.yaml) |
| tokocrypto | [done](./asset/tokocrypto_rest_openapi.yaml) | [done](./asset/tokocrypto_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/tokocrypto_rest_openapi.yaml) |
| toobit | [done](./asset/toobit_rest_openapi.yaml) | [done](./asset/toobit_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/toobit_rest_openapi.yaml) |
| tradexyz | [done](./asset/tradexyz_rest_openapi.yaml) | [done](./asset/tradexyz_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/tradexyz_rest_openapi.yaml) |
| txflow | [done](./asset/txflow_rest_openapi.yaml) | [done](./asset/txflow_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/txflow_rest_openapi.yaml) |
| uniswap | [done](./asset/uniswap_rest_openapi.yaml) | [done](./asset/uniswap_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/uniswap_rest_openapi.yaml) |
| upbit | [done](./asset/upbit_rest_openapi.yaml) | [done](./asset/upbit_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/upbit_rest_openapi.yaml) |
| uphold | [done](./asset/uphold_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/uphold_rest_openapi.yaml) |
| valr | [done](./asset/valr_rest_openapi.yaml) | [done](./asset/valr_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/valr_rest_openapi.yaml) |
| variational | [done](./asset/variational_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/variational_rest_openapi.yaml) |
| velora | [done](./asset/velora_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/velora_rest_openapi.yaml) |
| [veranta](./docs/veranta.md) | [done](./asset/veranta_rest_openapi.yaml) | [done](./asset/veranta_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/veranta_rest_openapi.yaml) |
| wazirx | [done](./asset/wazirx_rest_openapi.yaml) | [done](./asset/wazirx_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/wazirx_rest_openapi.yaml) |
| weex | [done](./asset/weex_rest_openapi.yaml) | [done](./asset/weex_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/weex_rest_openapi.yaml) |
| whitebit | [done](./asset/whitebit_rest_openapi.yaml) | [done](./asset/whitebit_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/whitebit_rest_openapi.yaml) |
| woo | [done](./asset/woo_rest_openapi.yaml) | [done](./asset/woo_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/woo_rest_openapi.yaml) |
| xt | [done](./asset/xt_rest_openapi.yaml) | [done](./asset/xt_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/xt_rest_openapi.yaml) |
| yellowcard | [done](./asset/yellowcard_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/yellowcard_rest_openapi.yaml) |
| zaif | [done](./asset/zaif_rest_openapi.yaml) | [done](./asset/zaif_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/zaif_rest_openapi.yaml) |
| zebpay | [done](./asset/zebpay_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/zebpay_rest_openapi.yaml) |
| zerox | [done](./asset/zerox_rest_openapi.yaml) | / | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/zerox_rest_openapi.yaml) |
| zonda | [done](./asset/zonda_rest_openapi.yaml) | [done](./asset/zonda_ws_asyncapi.yaml) | [mock](https://beeceptor.com/openapi-mock-server/?utm_source=github-exchange-collection&url=https://raw.githubusercontent.com/kanekoshoyu/exchange-collection/refs/heads/main/asset/zonda_rest_openapi.yaml) |

## Deprecated / excluded venues

Dead venues are not collected — a spec for an exchange you cannot trade on
is worse than no spec. Notable exclusions and why:

| Venue | Why excluded |
| --- | --- |
| BitMEX | Ceased trading 2026-09-23 |
| CoinEx | Spot trading stopped 2026-09-29; removed from the collection |
| Drift, Flash, Zeta, Kwenta | Shut down / wound down |
| Vertex, ApolloX, Satori, Polynomial, Perpetual Protocol, MCDEX, RabbitX, BSX, LogX, IntentX, KTX, Morpher, Levana, Bluefin perps, Velocity | Dead or discontinued perp DEXs |
| Ethereal, StandX | Mainnet unproven at collection time — revisit if they launch for real |
| Azuro, Rain, Baozi | Too thin / endpoints not enumerable yet — held, not collected |
| Bitpanda Fusion | Zero-operation stub spec only |
| WOO X | Collapsed (OI ~$14M, hack, sold) |
| AscendEX, BitMart, Zonda | Dead / distressed at collection time |
| GOPAX | Watchlist only |

Deprecated APIs on live venues are likewise dropped in favour of the
current version (e.g. Bitget Classic v2 / UTA v3 and MEXC spot/futures
replace the old single-file specs; Avantis is collected under its new
name, Veranta).

## Contributing

The most valuable contribution is a spec: a new exchange, or a correction
to an existing one.

1. One exchange per PR; files named `{exchange}_rest_openapi.yaml` and
   `{exchange}_ws_asyncapi.yaml` in `asset/`.
2. OpenAPI v3.x for REST, AsyncAPI v3.0.x for WebSocket. Vendor the
   official spec if one exists; otherwise author from the official docs
   and link the pages you used. Never invent endpoints to fill a gap.
3. Add a row to the table above (alphabetical) and a provenance note in
   `docs/`.

Not sure where to start, or want an exchange that isn't listed? Open an
issue, or contact [Sho](https://github.com/kanekoshoyu).

Maintained by [Daometric](https://daometric.com).
