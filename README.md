
# exchange-collection

**Every exchange API, described once, in a format machines can read.**

Trading across exchanges usually means reading ten documentation sites,
hand-writing ten clients, and then maintaining all of them forever — in
every language you use. This repo takes the other path: collect each
exchange's REST API as an [OpenAPI](https://www.openapis.org/) document and
its WebSocket API as an [AsyncAPI](https://www.asyncapi.com/) document, keep
them in one place, versioned, and generate the clients from there.

> [!IMPORTANT]
> Generated Rust clients live in
> [exchange-collection-rust](https://github.com/kanekoshoyu/exchange-collection-rust).
> Browse the specs themselves at
> [repoch.co/exchange-collection](https://repoch.co/exchange-collection).

[![doc](https://img.shields.io/badge/doc-rapidoc-blue)](https://repoch.co/exchange-collection)
[![license](https://img.shields.io/github/license/kanekoshoyu/exchange-collection)](https://github.com/kanekoshoyu/exchange-collection/blob/master/LICENSE)
[![discord](https://img.shields.io/discord/1153997271294283827)](https://discord.gg/q3j5MYdwnm)

## Why collect specs instead of writing another library?

Cross-exchange libraries exist — ccxt, hummingbot, barter-rs and friends —
and each is good at what it does. But they all share the same structural
cost: someone hand-writes and hand-maintains every exchange integration,
inside one framework, in one primary language. Add an exchange and a
language and the work multiplies: N exchanges × L languages.

A spec is different. Describe an exchange once, accurately, and the
arithmetic flips to N + L:

- **One description, many clients.** The same YAML generates a Rust client
  for production, a Python client for research, and whatever else the
  generators support — no per-language rewrite, no drift between them.
- **Docs and code can't quietly disagree.** When an exchange changes its
  API, the diff lands in one YAML file, in review, with a version bump.
  Generated code is rebuilt from it by CI, not patched by hand in five
  places.
- **No framework tax.** A generated client is just typed requests and
  typed messages. It doesn't bring an opinion about your strategy loop,
  your latency budget, or your architecture. If you want a trading
  abstraction on top, that's a separate, thin layer — see
  [guilder](https://github.com/kanekoshoyu/guilder), which defines trading
  traits over these generated models. If you don't, the specs and clients
  are useful on their own.
- **The long tail becomes reachable.** New perp DEXs launch with a REST +
  WebSocket API and prose docs, often no official SDK in your language.
  Writing a client from scratch for each one is how integrations die.
  Authoring (or vendoring) one spec is a bounded, reviewable job — and
  once it's here, everyone downstream gets the client for free.

That last point is where the collection is growing: beyond the big
centralized venues, into the orderbook perp DEXs — Hyperliquid and Lighter
today, with GRVT, Pacifica, Extended, Paradex, Orderly, Bullet, edgeX and
more on the plan (see the status table below).

## How it fits together

```
exchange docs ──► asset/{exchange}_rest_openapi.yaml   (OpenAPI, REST)
              └─► asset/{exchange}_ws_asyncapi.yaml    (AsyncAPI, WebSocket)
                              │
                              ▼  codegen CI
              exchange-collection-rust (generated clients, versioned)
                              │
                              ▼  optional trait layer
              guilder (unopinionated cross-exchange trading traits)
```

- [`asset/`](./asset/) — the collection itself: one OpenAPI + one AsyncAPI
  YAML per exchange. This is the source of truth; everything else is
  generated from it.
- [`codegen/`](./codegen/README.md) — the Rust code generator and CI that
  turns specs into clients and publishes them to
  [exchange-collection-rust](https://github.com/kanekoshoyu/exchange-collection-rust).
- [`index.html`](./index.html) — a spec viewer, hosted at
  [repoch.co/exchange-collection](https://repoch.co/exchange-collection),
  so you can read any API here without cloning anything.

## Using it

- **Just want a client?** Take the generated Rust crate from
  [exchange-collection-rust](https://github.com/kanekoshoyu/exchange-collection-rust),
  or generate your own language from the YAML in `asset/` with the
  standard OpenAPI/AsyncAPI generators (commands in the codegen section
  below).
- **Just want the spec?** Point your own tooling — mock servers, contract
  tests, docs renderers, another generator — at the raw YAML. That's a
  first-class use, not a fallback.
- **Want the abstraction?** [guilder](https://github.com/kanekoshoyu/guilder)
  layers common market-data / trading traits over the generated models, so
  strategy code talks to one interface while each venue keeps its own
  generated client underneath.

## Contributing

The most valuable contribution is a spec: a new exchange, or a correction
to an existing one. The bar is simple —

1. One exchange per PR; files named `{exchange}_rest_openapi.yaml` and
   `{exchange}_ws_asyncapi.yaml` in `asset/`.
2. OpenAPI v3.x for REST, AsyncAPI v3.0.x for WebSocket. If the exchange
   publishes an official spec, vendor it and say where it came from; if
   it only publishes prose docs, author the spec from them and link the
   pages you used. Never invent endpoints to fill a gap — mark what's
   missing.
3. The spec must validate and the generated client must build. CI checks
   both; a row in the status table only becomes `done` when they pass.

Not sure where to start, or want an exchange that isn't listed? Open an
issue, or contact [Sho](https://github.com/kanekoshoyu). Partnerships and
spec authors are welcome — this stays open source so the collection can
grow faster than any one team could write clients.

## Exchange plan (P0/P1 DEX expansion)

# Exchange plan — DEX expansion (draft for collector PR)

Source of truth in repo today: the "exchange integration status" table in
`README.md` (repo root) — there is no separate planned-exchanges doc.
This draft adds a priority section to that table. Status words below are
honest as of 2026-12-22 research: `spec upstream` = official machine-readable
spec exists to vendor; `author spec` = REST/WS docs exist, we write the
OpenAPI/AsyncAPI ourselves; nothing here is `done` until YAML lands in
`asset/` and codegen passes.

## P0 — collect first (live orderbook perp DEX, real API)

| Exchange | Priority | Status | API type | Spec source | Testnet |
|---|---|---|---|---|---|
| GRVT | P0 | collected in this PR — resolve spec URLs first | RPC-over-HTTP (`POST /full/v1/*`) + WS streams/order entry | upstream claims `openapi.yaml` + `asyncapi.yaml` generated from one contract; exact download URLs not yet captured — resolve from developers.grvt.io, do not guess | yes, free test funds |
| Pacifica | P0 | collected in this PR — author spec | REST + WS (streams + WS trading ops), Solana perp/spot | no official OpenAPI/AsyncAPI found; GitBook prose docs | yes |
| Extended | P0 | collected in this PR — vendor spec | REST + WS stream, Starknet | OpenAPI ships in official Python SDK repo | yes (Sepolia, test USDC) |
| Paradex | P0 | collected in this PR — vendor spec | REST + WS, Starknet | official OpenAPI 3.1 (`docs.paradex.trade/openapi.json` / `.yaml`) | yes (Sepolia) |
| Orderly | P0 | collected in this PR — vendor spec | REST + WS (market + private), omnichain orderbook infra | official OpenAPI files (`evm.openapi.yaml`) | yes |
| Bullet | P0 | collected in this PR — vendor spec, beta access caveat | REST + WS, Binance-FAPI-style, Solana-settling rollup | official OpenAPI 3.1 JSON + WS spec | yes (mock-asset); mainnet invite/private beta reported late 2026 |
| edgeX | P0 | collected in this PR — author spec | REST v2 + WS public/private, own L1 | no official OpenAPI; author from GitBook + SDKs | no public testnet found (hosts behind access control) |

## P1 — collect next

| Exchange | Priority | Status | API type | Spec source | Testnet |
|---|---|---|---|---|---|
| Nado | P1 | collected in this PR — author spec | REST gateway + WS subscribe + WS order entry, Ink L2 (Vertex-derived) | no official spec found | yes (Ink Sepolia) |
| ApeX (Omni) | P1 | collected in this PR — author spec | REST v3 + WS public/private, zkLink | no official spec (the `apexpro-openapi` repo is an SDK, not a spec) | yes (BNB testnet / Base Sepolia) |
| Aevo | P1 | collected in this PR — author spec | REST + WS order flow, perps + options | no official OpenAPI found | yes |
| Hibachi | P1 | collected in this PR — author spec, WS channels unconfirmed | REST + WS (exact WS paths not yet confirmed from official docs) | no official spec; third-party AsyncAPI capture is reference only, do not vendor | to confirm |
| Reya | P1 | collected in this PR — author spec, reconcile testnet naming | REST v2 + WS subscriptions (+ WS order entry in SDK types, unconfirmed) | docs site has Specs pages; exact URLs to resolve, not guessed | devnet/testnet naming conflict to reconcile |
| Backpack | P1 | collected in this PR — vendor REST spec, author AsyncAPI | REST + WS, centralized-style spot + perps (not on-chain DEX — scope call for maintainer) | Redoc-rendered OpenAPI 3.0; exact spec URL to resolve from docs.backpack.exchange; no AsyncAPI | none found — test with fixtures + small live orders |
| Ostium | P1 | collected in this PR — author spec, non-CLOB shape | Builder REST API + WS price stream + GraphQL subgraph; oracle/RWA perps, no order book | no official OpenAPI found | yes (Arbitrum Sepolia staging) |
| Avantis | P1 | collected as Veranta (rebranded) — official v2 API | on-chain contracts on Base via SDK; Pyth prices + socket metadata; **no public REST/WS trading API** | none — collect ABIs/SDK docs labelled non-OpenAPI, do not fabricate a REST spec | to confirm |

## How this slots into the existing table

- Keep the existing rows/statuses untouched in the same PR unless the
  collector batch also lands their YAML (gateio/coinex WIP, bybit/kucoin/htx
  planned, dydx/gmx postponed in README but already researched in the
  20-exchange batch — collector to reconcile, not this draft).
- Suggested README change: add `Priority` as first column only for the new
  DEX section, or a separate "2027 DEX expansion" sub-table under
  "exchange integration status" so the CEX table stays readable.
- File naming per existing guideline: `asset/{exchange}_rest_openapi.yaml`,
  `asset/{exchange}_ws_asyncapi.yaml` (lowercase: `grvt`, `pacifica`,
  `extended`, `paradex`, `orderly`, `bullet`, `edgex`, `nado`, `apex`,
  `aevo`, `hibachi`, `reya`, `backpack`, `ostium`; Avantis gets no YAML
  until a real API exists).
- A row flips to `done` only when the YAML is in `asset/`, validates, and
  the generated client builds — same bar as existing rows.


## project structure
| location                       | feature                                                                             |
| ------------------------------ | ----------------------------------------------------------------------------------- |
| [asset](./asset/)              | OpenAPI and AsyncAPI YAML                                                           |
| [codegen](./codegen/README.md) | code generator script written in rust                                               |
| [index.html](./index.html)     | OpenAPI / AsyncAPI viewer, hosted [here](https://www.repoch.co/exchange-collection) |

this repo includes a CI which generates rust client and pushes to [exchange-collection-rust](https://github.com/kanekoshoyu/exchange-collection-rust)

## guidelines
| specs                           | guidelines                                                                                            |
| ------------------------------- | ----------------------------------------------------------------------------------------------------- |
| OpenAPI format                  | `{exchange}_rest_openapi.yaml`, v3.X.Y, convert swagger to OpenAPI [here](https://editor.swagger.io/) |
| AsyncAPI format                 | `{exchange}_ws_asyncapi.yaml`, YAML, v3.0.X, codegen topology natively supports V3 now                |
| codegen                         | written in Rust                                                                                       |
| official codegen output support | `rust` `python (codegen coming soon)`                                                                 |
| unofficial support              | `typescript` `csharp` `golang` `java` `dart` `kotlin` `php` `cplusplus` `scala`                       |

## exchange integration status

Alphabetical exchange list. `done` = spec YAML in `asset/` and parse-validated;
generated-client build is verified by codegen CI. Deprecated/dead venues are
excluded (e.g. BitMEX, trading ceased 2026-09-23). CCXT-gap + non-CCXT batch 2026-12-23: 159 venues, 301 YAML (CCXT 111 unique); CoinEx removed (dead). More batch 2026-12-23 (workers A/D/E/F, deduped richest/official-vendored file per slug): **222 venues, 391 YAML**, all parse-validated. Excluded conservatively as dead/shutting/unproven/thin: standx, vertex, ethereal (mainnet unproven), azuro/rain/baozi (hold, paths not enumerated), bitpanda_fusion (0-op stub). Duplicates resolved to one slug: cowswap (=cowprotocol), jupiter (incl. jupiter_swap surface), maicoin (=MAX). Scope labels: manifold = play-money, metaculus/predictit = forecasting/read-only, variational/based_atlas = gated/private beta, aggregators (uniswap/1inch/0x/kyberswap/velora/lifi/jupiter/raydium/cowswap/definitive_flash/odos/balancer/meteora/ekubo) are not orderbook exchanges. Quality audit (workers B/C, on the 159/301 corpus): breadth is not codegen-readiness — 133/301 files majority-generic schemas, 90/158 REST without securitySchemes, converter-readiness ~4.5/10; see docs. Tier-1 P0/P1 batch
2026-12-23: Deribit, Upbit, Crypto.com, Bullish, BingX, Bitfinex,
Binance USD-M/COIN-M, Kraken spot, KuCoin Classic+UTA, Bitstamp, Bithumb,
Gemini, bitFlyer, Mercado Bitcoin, Bitso, Bitkub, Coins.ph, Bitvavo,
BTCTurk, WhiteBIT, Phemex, Bitnomial, Derive, Phoenix. Provenance/gaps:
`docs/tier1-group-*.md`.

| Exchange | REST (OpenAPI) | WS (AsyncAPI) |
|---|---|---|
| ace | done | / |
| aevo | done | done |
| alpaca | done | done |
| altcointrader | done | / |
| apex | done | done |
| archprime | done | done |
| arcus | done | done |
| aster_bapi | done | / |
| aster_chain | done | / |
| aster_futures | done | done |
| aster_spot | done | done |
| backpack | done | done |
| balancer | done | / |
| based_atlas | done | done |
| bequant | done | done |
| betfair | done | done |
| biconomy | done | done |
| bigone | done | done |
| binance | done | done |
| binance_coinm | done | done |
| binance_usdm | done | done |
| binanceus | done | done |
| bingx | done | done |
| bit2c | done | / |
| bit2me | done | done |
| bitbank | done | done |
| bitbns | done | done |
| bitexen | done | / |
| bitfinex | done | done |
| bitflyer | done | done |
| bitget_classic_v2 | done | done |
| bitget_uta_v3 | done | done |
| bithumb | done | done |
| bitkub | done | done |
| bitmart | done | done |
| bitnomial | done | done |
| bitoasis | done | / |
| bitopro | done | done |
| bitpanda | done | / |
| bitrue | done | done |
| bitso | done | done |
| bitstamp | done | done |
| bittrade | done | done |
| bitunix | done | done |
| bitvavo | done | done |
| bitwyre | done | done |
| blockchaincom | done | done |
| blofin | done | done |
| brasilbitcoin | done | done |
| bsdex | done | done |
| btcbox | done | / |
| btcmarkets | done | done |
| btcturk | done | done |
| btse | done | done |
| buda | done | done |
| bulk | done | done |
| bullet | done | done |
| bullish | done | done |
| busha | done | / |
| bybit | done | done |
| carbon | done | / |
| cex | done | done |
| coinbase | done | done |
| coinbaseexchange | done | done |
| coincheck | done | done |
| coindcx | done | done |
| coinhako | done | / |
| coinjar | done | / |
| coinmate | done | done |
| coinone | done | done |
| coinsph | done | done |
| coinspot | done | / |
| coinstore | done | done |
| cointr | done | done |
| coinw | done | done |
| cowswap | done | / |
| cryptocom | done | done |
| cryptomarket | done | done |
| decibel | done | done |
| deepcoin | done | done |
| definitive_flash | done | / |
| delta | done | done |
| deribit | done | done |
| derive | done | done |
| digifinex | done | done |
| digitalx | done | done |
| dydx | done | done |
| edgex | done | done |
| ekubo | done | / |
| ekubo_quoter | done | / |
| entropyio | done | done |
| etoro | done | / |
| extended | done | done |
| firi | done | / |
| foxbit | done | done |
| gains | done | done |
| gateio | done | done |
| gemini | done | done |
| gmocoin | done | done |
| gmx | done | done |
| gmxv2 | done | done |
| gopax | done | / |
| grvt | done | done |
| gum | done | done |
| hashkey | done | done |
| hata | done | done |
| hibachi | done | done |
| hotcoin | done | done |
| htx | done | done |
| hunch | done | / |
| hyperliquid | done | done |
| independentreserve | done | done |
| indodax | done | done |
| injective | done | done |
| interactivebrokers | done | done |
| jucoin | done | done |
| jupiter | done | / |
| kalshi | done | done |
| kalshi_perps | done | done |
| katana | done | done |
| kraken | done | done |
| krakenfutures | done | done |
| kucoin_classic | done | done |
| kucoin_uta | done | done |
| kuna | done | done |
| kyberswap | done | / |
| lbank | done | done |
| lifi | done | / |
| lighter | done | done |
| lighterrh | done | done |
| limitless | done | done |
| luno | done | done |
| maicoin | done | done |
| manifold | done | done |
| matchbook | done | / |
| mercadobitcoin | done | done |
| meridian | done | done |
| metaculus | done | / |
| meteora | done | / |
| mexc_futures | done | done |
| mexc_spot | done | done |
| mudrex | done | done |
| myriad | done | done |
| n1 | done | done |
| nado | done | done |
| nbx | done | / |
| ndax | done | done |
| nobitex | done | done |
| novadax | done | / |
| novig | done | done |
| odos | done | / |
| okx | done | done |
| ondoperps | done | done |
| oneinch | done | / |
| onetrading | done | done |
| orderly | done | done |
| orderly_sv | done | / |
| osl | done | done |
| ostium | done | done |
| ourbit | done | done |
| overtime | done | / |
| ovex | done | / |
| pacifica | done | done |
| paradex | done | done |
| paradex_testnet | done | / |
| paragon | done | done |
| paribu | done | done |
| paymium | done | done |
| perpcity | done | done |
| perpl | done | done |
| phemex | done | done |
| phoenix | done | done |
| poloniex | done | done |
| polymarket | done | done |
| powertrade | done | done |
| predictfun | done | done |
| predictit | done | / |
| premia | done | done |
| probable | done | / |
| prophetx | done | done |
| qfex | done | done |
| qfex_mds | / | done |
| quidax | done | / |
| raydium | done | / |
| reku | done | done |
| revolutx | done | / |
| reya | done | done |
| ripio | done | done |
| risex | done | done |
| robinhood | done | / |
| safello | done | / |
| smarkets | done | done |
| sodex | done | done |
| stormtrade | done | / |
| strikefinance | done | done |
| superex | done | done |
| sxbet | done | done |
| synfutures | done | / |
| synthetix | done | done |
| tapbit | done | done |
| thalex | done | done |
| tokocrypto | done | done |
| toobit | done | done |
| tradexyz | done | done |
| txflow | done | done |
| uniswap | done | done |
| upbit | done | done |
| uphold | done | / |
| valr | done | done |
| variational | done | / |
| velora | done | / |
| veranta | done | done |
| wazirx | done | done |
| weex | done | done |
| whitebit | done | done |
| woo | done | done |
| xt | done | done |
| yellowcard | done | / |
| zaif | done | done |
| zebpay | done | / |
| zerox | done | / |
| zonda | done | done |
