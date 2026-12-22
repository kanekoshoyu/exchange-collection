# Lighter (main) — exchange-collection asset

Date verified: **2026-12-22**. Local patch only, no PR/push. Collector copies
`asset/*` into repo `asset/`, adds README row, runs repo codegen + clippy/check,
one combined PR. Clone blocker known (prior session); no commit inside clone.

README row: `| [lighter](https://docs.lighter.xyz) | no | done | partial |`
(WS payload depth is envelope-level for most channels — "done" would overstate.)

## Files
- `asset/lighter_rest_openapi.yaml` — OpenAPI 3.0.0, **95 paths / 95 ops /
  183 schemas**, typed-200 schema **95/95 = 100%**, schemas-with-properties
  183/183. Base: official `elliottech/lighter-python` `openapi.json`
  (92 paths, retrieved 2026-12-22) + 3 docs-verified additions (below) +
  29 string-typed defaults fixed to int/bool (codegen breakers) +
  `x-signing-chain-ids {mainnet:304, testnet:300}` + auth scheme registered.
- `asset/lighter_ws_asyncapi.yaml` — AsyncAPI 3.0.0, **29 channels
  (28 data + control) / 33 operations**. Authored (Lighter publishes none)
  from docs websocket page; patch-F codegen fix applied (typed channel
  parameters, receive op per data channel, control subscribe/unsubscribe/
  ping/sendTx, variant `*/all` channels, order-book nonce continuity),
  plus auth/shutdown/pong control messages. Payload depth: deep schemas
  **2/28 data channels (orderBook, trade) = 7%**; other 26 envelope-level.
  Codegen-ready structurally; do not rely on per-channel payload types yet.
- `enrich.py` (idempotent enrichment, re-runnable), `validate.py` (**PASS**:
  311 REST + 114 WS `$ref`s, 0 dangling; unique operationIds; all channel
  params defined; receive op per channel). No openapi/asyncapi validator
  installed here; repo codegen compile test not run (no clone).

## Hosts / auth
| Env | REST | WS | Signing chain |
|---|---|---|---|
| Mainnet | https://mainnet.zklighter.elliot.ai | wss://mainnet.zklighter.elliot.ai/stream | 304 |
| Testnet | https://api.testnet.lighter.xyz | wss://api.testnet.lighter.xyz/stream | 300 |

Robinhood Chain is a **separate exchange** (`lighterrh` asset, chain 466324);
its server was removed from this asset. Auth: short-lived token derived from
registered API key (Schnorr; ECDSA keys Core-only). REST: `authorization`
header param on 49/95 ops (official shape kept). Writes are signed txs via
`sendTx`/`sendTxBatch` (REST or WS `jsonapi/sendtx(batch)`, batch ≤50).
WS private channels: token inside subscribe message; mainnet also
connection-level auth (header/`?auth=`/`{type:auth}`, tier limits);
`?readonly=true` restricted-region reads; keepalive frame ≤2 min;
`shutdown` + `close_in_ms`, close 1012.

## Docs vs spec diff (2026-12-22, docs llms.txt index vs SDK openapi.json)
Docs are **newer than the SDK spec**. Added with full verified schema:
`POST /api/v1/buyVolumeQuota`, `GET /api/v1/notification/history`,
`GET /api/v1/aggregatedTrades` (92 → 95 paths).

Docs-listed, **missing in spec, NOT added** (schema not verified this pass —
collector/follow-up merges from each page's embedded OpenAPI, do not invent):
`accountOrderFills`, `operatorMarkets`, `event/create`, `event/update`,
`event/registerOrderBook`, guilds ×16 (`guildList`, `guild`, `guildLeaderboard`,
`guildByReferralCode`, `guildMembership`, `guildJoinRequest`, `guildLeave`,
`guildMyDuels`, `guildMyDuel`, `guildDuelMetrics`, `guildDuelList`, `guildDuel`,
`guildDuelChallenge`, `guildDuelAccept`, `guildDuelDecline`, `guildDuelStake`),
`partnerStats (batched)` variant. Explorer API is a separate host
(`https://explorer.elliot.ai/api`), excluded by design, registered below.

In spec but not in docs index (kept, official snapshot): `/api/v1/accountTxs`,
`block`, `blockTxs`, `blocks`, `currentHeight`, `txs`. RH-only per docs but
present in snapshot, flagged `x-availability: robinhood-only`, not deleted:
`livePoints/total`, `leaderboard`, `referral/points`.

## Other protocols (registered, verified 2026-12-22)
- **FIX: none** found in official docs index. **gRPC: none** found.
- WS sendTx/sendTxBatch — in AsyncAPI control channel.
- Explorer REST — separate host, not in spec. Deposit bridge REST —
  `https://bridge.lighter.xyz`, not in spec. Lighter EVM JSON-RPC —
  docs `/evm/json-rpc-api`, not exchange trading, not in spec.
  (Also mirrored as `x-other-protocols` in both asset files.)

## Gaps / depth verdict
REST: deep (official typed schemas, 100% typed-200), coverage 95/~117
docs-listed main-host endpoints (~81%). WS: channel-complete (28 data),
payload-shallow (7% deep) — next step is per-channel payload schemas from
docs Types section (Order/Trade/Transaction JSON already documented there).
`rfq` channel address is bare in source asset; verify against docs before
codegen reliance. No credentials, no live probing, no account/spending.

## Sources (official, checked 2026-12-22)
- https://docs.lighter.xyz/llms.txt (full index)
- https://docs.lighter.xyz/api/readme.md · /api/websocket.md
- https://docs.lighter.xyz/developers/getting-started/environments.md
- https://docs.lighter.xyz/api/account/buyvolumequota.md
- https://docs.lighter.xyz/api/notifications/notification_history.md
- https://docs.lighter.xyz/api/orders/aggregatedtrades.md
- https://raw.githubusercontent.com/elliottech/lighter-python/main/openapi.json
- Prior: `~/workspace/lighter-exchange-collection-patch/`,
  `~/workspace/exchange-collection-patch-f/` (AsyncAPI codegen fix)
