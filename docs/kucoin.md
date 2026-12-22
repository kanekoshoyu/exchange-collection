# KuCoin — exchange-collection (20-wave worker patch)

Checked **2026-12-22** against official sources only. Local patch only:
no PR/push (collector makes ONE PR). Clone blocker known.

## Verdict in one line

Official machine-readable spec exists **for Classic only** and is enriched
here (220 paths / 250 ops REST + 38 WS topics → AsyncAPI). The current
**UTA V2** surface (live 2026-08-27, changelog latest 2026-12-03) has
**no official OpenAPI/AsyncAPI** in `Kucoin/kucoin-universal-sdk/spec/`
(HEAD `c2f39bd`, 2026-09-15; code search `api/ua path:spec` = 0 hits,
rechecked 2026-12-22) — it is registered by name in `asset/registry.json`
(91 REST endpoints + 20 WS channels from the official docs index), not
fabricated. Do not present the Classic files as the current KuCoin API.

## Asset

| File | What |
|---|---|
| `asset/rest/classic/openapi-{account,affiliate,broker,copytrading,earn,futures,margin,spot,viplending}.json` | Official Classic OpenAPI 3.0.1 (upstream `spec/rest/entry/`, source SHA-256 in `info.x-source-sha256` + registry manifest), enriched: `servers` per `x-domain`, 5 `KC-API-*` securitySchemes + per-op `security`, tags, `x-audited`. Paths/schemas untouched. |
| `asset/ws/classic_asyncapi.yaml` | AsyncAPI 2.6 converted from official `spec/ws/` trace-docs (6 files); 38 channels keyed by `x-topic`, payload schemas verbatim, push frequency/private flags kept as `x-` extensions. |
| `asset/registry.json` | Hosts, auth, depth, UTA V2 gap registry, FIX/other surfaces, provenance, sources. |
| `enrich.py` / `validate.py` | Reproducible enrichment + structural validation (no network/credentials). |

## Counts (validator, 2026-12-22)

- REST Classic: **220 path entries, 250 ops** (unique by
  domain+method+path — 12 method+path pairs repeat across spot/futures
  hosts, so host is part of endpoint identity; never merge by path alone).
  206 private / 44 public; 42 deprecated (`x-abandon`).
  Per product (paths/ops/private): spot 58/70/51, futures 51/54/36,
  account 46/52/52, margin 29/33/26, broker 14/17/17, copytrading
  10/11/11, earn 8/9/9, viplending 3/3/3, affiliate 1/1/1.
- WS Classic: **38 topics** — spot public 12/private 4, futures public
  10/private 8, margin public 2/private 2.
- Schema depth: response schema on **250/250 ops**, request schema on
  **61/61** requestBody ops, typed parameters 433/433, schema nodes
  typed **5,036/5,036 = 100%** (validator metric; 4,474 properties).
  Caveat: numeric fields are mostly `string` type by KuCoin design —
  typed ≠ numeric. No `components/schemas` reuse in REST (inline only).
- UTA V2 (registered, no spec): **91 REST** (Market 24, Account&Funding
  24, Sub 9, Deposit 2, Transfer 2, Withdraw 4, Orders 12, Positions 6,
  Affiliate 5, VIP Lending 3) + **20 WS** (Public 9, Private 8, Trade 3).
  Covers spot/cross-margin/cross+isolated futures; earn, copy-trading
  and broker stay Classic. UTA V1 is in Abandoned Endpoints — do not author.

## Hosts / auth / depth

| Surface | Host | Auth |
|---|---|---|
| Classic REST spot/margin/account | `https://api.kucoin.com` | `KC-API-KEY/SIGN/TIMESTAMP/PASSPHRASE/KEY-VERSION`; Base64 HMAC-SHA256(secret, `timestamp+method+endpoint+body`), passphrase likewise; optional `KC-API-RECV-WINDOW` 1–60000 ms (default 5000, then prehash includes it) |
| Classic REST futures (+copytrading) | `https://api-futures.kucoin.com` | same |
| Classic REST broker (ND) | `https://api-broker.kucoin.com` | same + partner headers for broker program |
| Classic WS spot/margin / futures | `wss://ws-api-spot.kucoin.com` / `wss://ws-api-futures.kucoin.com` | connect token via `POST /api/v1/bullet-public\|bullet-private` |
| Classic + UTA WS trade | `wss://wsapi.kucoin.com` | Classic token / UTA signature |
| UTA REST V2 | `https://api.kucoin.com/api/ua/v2/...` | same KC-API-* HMAC |
| UTA WS V2 public spot / futures | `wss://x-push-spot.kucoin.com` / `wss://x-push-futures.kucoin.com` | none (public) |
| UTA WS V2 private push | `wss://wsapi-push.kucoin.com` | signature-based (not connect token) |

Depth: Classic spot REST level1 / level2_20 / level2_100 / level2 full;
futures `level2/depth{size}` + `level2/snapshot` full; Classic WS
level1 (spot) / depth5 / depth50 / increment (all depth).
UTA REST orderbook 1–1000 (spot also `FULL`; weight 5/20/50/250 by band);
UTA WS orderbook 1/5/50, `increment` deprecated 2026-07-15,
`increment@10ms` = best-500 snapshot + 10 ms deltas (upgraded 2026-12-03).

## FIX / other

- **FIX: none found** — no FIX section in the official docs index
  (`llms.txt`) or docs-new search on 2026-12-22. Not proof of
  non-existence; recheck before claiming absence.
- Other documented surfaces not in official spec files (registered in
  `registry.json`): Classic WS trade add/cancel, Convert, Broker Fast
  API/OAuth 2.0, Exchange Broker webhook, offline data download,
  Web3 wallet (out of scope).

## Gaps / collector actions

1. Merge Classic REST+WS labelled **Classic**; schedule re-fetch of
   upstream `spec/` (HEAD unchanged since 2026-09-15 while docs changelog
   moved to 2026-12-03 — spec lags docs).
2. UTA V2 spec must be **authored** from official per-endpoint `.md`
   pages (`docs-new/llms.txt` index) or generated from the universal
   SDK's UTA models — 91 REST + 20 WS; registry here is the checklist.
   Validate authored schemas against public endpoints (ticker/orderbook)
   before codegen; UTA `data` shape varies by account mode per SDK notes.
3. No sandbox (suspended 2023, no relaunch found) — testnet column = none.

## Validation

`python3 validate.py` → ALL PASS (counts, security split, servers,
AsyncAPI refs, schema-typed %, registry counts, zero `/api/ua` in
Classic). No live API calls, no credentials, no account/spending.

Sources: https://www.kucoin.com/docs-new ·
https://www.kucoin.com/docs-new/llms.txt ·
https://www.kucoin.com/docs-new/change-log ·
https://www.kucoin.com/docs-new/authentication ·
https://github.com/Kucoin/kucoin-universal-sdk/tree/main/spec
