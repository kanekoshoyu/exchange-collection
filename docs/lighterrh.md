# Lighter RH (Robinhood Chain) — exchange-collection

Retrieved/verified **2026-12-22** from official docs:
- https://docs.lighter.xyz/developers/robinhood-chain/overview.md ("only what's different")
- https://docs.lighter.xyz/api/websocket.md
- REST shape: official snapshot `elliottech/lighter-python/openapi.json` (via existing
  `~/workspace/lighter-exchange-collection-patch`, 92 paths)

## Files (copy into repo `asset/`)
- `asset/lighterrh_rest_openapi.yaml` — OpenAPI 3.0.0, **92 paths / 92 ops** (73 GET, 19 POST),
  **177 schemas, 1229/1229 properties typed (100%)**, 92 unique operationIds, 17 tags.
  Enriched: per-server signing chain IDs, `security: [apiKey]` on 47 authed ops (duplicate
  `authorization` header params removed), `x-rate-limit-weight` on all 92 ops (RH weight table,
  default "others" = 300), 22 string→int default fixes, `x-other-protocols`.
- `asset/lighterrh_ws_asyncapi.yaml` — AsyncAPI 3.0.0 (authored; Lighter publishes none),
  **26 channels + control, 30 operations, 18 schemas, 107/107 properties typed (100%)**.
  Dedicated typed payloads: 6/26 channels (23.1%) — orderBook, ticker, marketStats, trade,
  livePoints, rfq; other 20 are envelope-typed (`additionalProperties: true`) — see Gaps.
  Per-channel `x-auth`: 12 public, 13 private, 1 unknown (rfq).

README table row for collector:
`| [lighterrh](https://docs.lighter.xyz/developers/robinhood-chain/overview.md) | no | done | done |`

## Hosts / auth / depth
| | Mainnet | Testnet |
|---|---|---|
| REST | `https://api.rh.lighter.xyz` (`/api/v1/`) | `https://api.rh-testnet.lighter.xyz` |
| WS | `wss://api.rh.lighter.xyz/stream` (+`?readonly=true`) | `wss://api.rh-testnet.lighter.xyz/stream` |
| Explorer | `https://explorerapi.rh.lighter.xyz/api/` | `https://explorerapi.rh-testnet.lighter.xyz/api/` |
| Signing chain ID | **466324** | 300 (shared with Lighter testnet — keep base URL + chain ID together) |
| EVM chain | Robinhood Chain **4663**, contract `0x94bAB9693Ba2f6358507eFfcbd372b0660AFfF9d` | — |

Auth: REST `Authorization` auth-token (JWT) from ECgFp5 Schnorr API key (indexes 4–156, 158–254;
0–3, 157 reserved); `sendTx`/`sendTxBatch` carry L2 Schnorr signature (chain 466324), no ECDSA;
transfers/fast withdrawals also need owner L1 signature. WS private channels: `auth` token inside
subscribe message; RH has no tier WS limits; keepalive frame every 2 min (ping→pong).
Depth: WS `order_book/{id}` full snapshot then 50 ms deltas, **no depth parameter documented**
(verify `begin_nonce` == previous `nonce`); REST `orderBookOrders` `limit` 1–250.

## Exact diff vs Lighter main (official docs)
| Dimension | Lighter main | Lighter RH |
|---|---|---|
| Exchange | mainnet, Ethereum | **separate exchange**, Robinhood Chain |
| Accounts/balances/keys/nonces/market IDs | — | **do not carry over**; store per exchange |
| REST host | `mainnet.zklighter.elliot.ai` | `api.rh.lighter.xyz` |
| WS host | `mainnet.zklighter.elliot.ai/stream` | `api.rh.lighter.xyz/stream` |
| Signing chain ID | 304 | **466324** (testnet both 300) |
| EVM settlement | Ethereum | Robinhood Chain 4663 |
| Collateral | USDC | **USDG** (6 dp); + ETH spot-only, tokenized stocks/ETFs (SPY, QQQ, NVDA, AAPL…) |
| API keys | Schnorr + ECDSA | **Schnorr only**; ECDSA = Core only |
| REST paths/schemas | 92 / 177 | **identical set** (verified set-equal) |
| WS channels | 25 | **26** = same + `live_points/{accountId}` (RH only; REST `livePoints/total` exists in shared spec) |
| Candle open | first trade | **previous candle's close** (REST + WS candle) |
| Deposits | contract `deposit`, bridge | contract `deposit(_to,_assetIndex,_routeType,_amount)` **or intent address** (plain USDG transfer credits, no contract call); min 1 USDG |
| Fast withdrawal | USDC | USDG only, min 1 USDG, 20/hour |
| Rate weights | e.g. `trades` 200 | `trades`/`recentTrades` **600**; full RH table in spec `x-rate-limit-weight` |
| Tiers/fees/latency | mainnet tiers | Standard/Plus/Advanced by 14-day volume (Advanced 0.0120%/0.0350% → 0.0084%/0.0245%); Robinhood Wallet tier 5 bps both sides; taker latency 300/300/140 ms |
| Quota | mainnet rules | 1 quota/$2 (1/$1 selected markets), start 1,000, caps 15M/30M, `buyVolumeQuota` payment account 51687 |
| WS tier limits / auth conn | authenticated-connection limits | **none on RH** |
| market_stats partial | shared baseline | **not yet deployed on RH mainnet** (2026-12-22) |
| Explorer | mainnet explorer | `explorerapi.rh.lighter.xyz`, 90 weighted/min burst 90 |

Same: transaction format, signer, REST API shape, WS channel set (bar live_points), secure
withdrawal via contract `withdraw`, auth/read-only/maker-only keys and key restrictions.

## Other protocols registered
In REST `x-other-protocols` + here: WS + readonly WS (AsyncAPI file), Explorer REST (no published
OpenAPI — not specced), EVM contract deposit/withdraw + intent-address plain transfers,
WASM ECgFp5 Schnorr signer, WS `jsonapi/sendtx` / `jsonapi/sendtxbatch` (≤50/batch, in AsyncAPI
control channel). Docs MCP (`docs.lighter.xyz/~gitbook/mcp`) is documentation only, not trading.

## Validation (2026-12-22, local)
YAML parse OK both; all `$ref`s resolve (REST 302, WS 159, 0 unresolved); path/schema sets
set-equal vs Lighter main snapshot; counts above recomputed from delivered files.
No live account calls made (no account/spending per brief); hosts/auth from official docs only.

## Gaps
1. WS: 20/26 channels envelope-only (account_*, candle, spot/bo stats, height, pool, notification,
   up_down_candle…) — payload fields exist in docs page but were not all transcribed; deepen before
   relying on codegen for those. `rfq` auth requirement unverified.
2. `total_live_points`: docs structure says INTEGER, example `1234.56` → typed `number`.
3. Explorer API: no OpenAPI published; weights only.
4. RH testnet EVM chain ID / contract not in official overview — omitted, not guessed.
5. Clone blocker known: no PR/push from worker; collector copies `asset/*` + README row into
   kanekoshoyu/exchange-collection in the ONE combined PR.
