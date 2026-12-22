# Worker D — Tier-1 P1 collect: Bitstamp, Bithumb, Gemini, bitFlyer

Collected 2026-12-23 HKT. Official vendor spec where published, else authored
from official docs. Deprecated excluded. Nothing invented — gaps stated.
All 8 files validated: YAML parses (PyYAML `safe_load`), counts below from the
parsed files.

| File | Source | Kind | Counts |
|---|---|---|---|
| `asset/bitstamp_rest_openapi.yaml` | Vendor OpenAPI 3.0.3 embedded in https://www.bitstamp.net/api/ ("Download OpenAPI specification"), extracted verbatim, re-serialized | vendor | 90 paths / 94 ops |
| `asset/bitstamp_ws_asyncapi.yaml` | Authored, official https://www.bitstamp.net/websocket/v2/ | authored | 6 channels (5 public + control) / 11 operations |
| `asset/bithumb_rest_openapi.yaml` | Vendor OpenAPI 3.1.0 fragments embedded in each https://apidocs.bithumb.com/reference/* page, merged, per-operation servers | vendor (merged) | 35 paths / 42 ops |
| `asset/bithumb_ws_asyncapi.yaml` | Authored, official apidocs.bithumb.com WS pages | authored | 6 channels (ticker/trade/orderbook/myOrder/myAsset + control) / 7 operations |
| `asset/gemini_rest_openapi.yaml` | Vendor https://developer.gemini.com/specs/openapi/rest.yaml | vendor | 76 paths / 76 ops (78 before deprecated removal) |
| `asset/gemini_ws_asyncapi.yaml` | Vendor https://developer.gemini.com/specs/asyncapi/websocket.yaml | vendor | 21 channels / 22 operations |
| `asset/bitflyer_rest_openapi.yaml` | Authored, official https://lightning.bitflyer.com/docs (no vendor OpenAPI) | authored | 44 paths / 44 ops (20 public incl. documented aliases, 24 private) |
| `asset/bitflyer_ws_asyncapi.yaml` | Authored, official https://bf-lightning-api.readme.io | authored | 7 channels (4 public + 2 private + rpc) / 8 operations |

## Deprecated excluded

- Gemini REST: removed `POST /v1/staking/stake`, `POST /v1/staking/unstake`
  (vendor `deprecated: true`). Vendor file also had 4 tab characters making it
  invalid YAML — replaced with spaces, CRLF→LF; no other changes.
- Bithumb: Private WebSocket v1 (`myOrder`/`myAsset` on v1) excluded —
  termination scheduled; private v2 modelled. No REST op marked deprecated.
- Bitstamp: no op marked deprecated; obsolete `/api/v2/trading-pairs-info/`
  already absent from vendor spec.
- bitFlyer: Lightning FX terminated 2024-03-28; Crypto CFD is API-compatible
  (`market_type: FX`, `FX_BTC_JPY`) and included as documented.

## Auth

- **Bitstamp REST**: private = `X-Auth: BITSTAMP <key>`, `X-Auth-Signature`
  HMAC-SHA256 over `BITSTAMP <key>+method+host+path+query+content-type+nonce+timestamp+v2+body`,
  `X-Auth-Nonce`, `X-Auth-Timestamp` (ms, ±150s), `X-Auth-Version: v2`
  (+ optional `X-Auth-Sub-Account-Id`). Limits 400 req/s, 10,000/10min.
  **WS**: public no auth; private needs token from
  `POST /api/v2/websockets_token/` in subscribe `data.auth`. Max 1024
  channels/connection, 90-day connection life.
- **Bithumb REST**: private = `Authorization: Bearer <JWT>`, HS256 signed with
  secret; payload `access_key`, `nonce` (UUID), `timestamp` (ms), plus
  `query_hash` (SHA-512 of urlencoded params) + `query_hash_alg: "SHA512"`
  when parameters present. Bases mixed: most `/v1`, orders write/cancel/
  search/batch/pending/history + fee on `/v2` (per-operation servers in file).
  Limits per IP per category: public 150/s, private 140/s, bulk order
  create/cancel 20/s. **WS**: public no auth; private v2 JWT Bearer on
  handshake (no query_hash). Public codes cap 250/session from 2026-12-29.
- **Gemini REST**: `X-GEMINI-APIKEY`, `X-GEMINI-PAYLOAD` (base64 JSON incl.
  request + nonce), `X-GEMINI-SIGNATURE` HMAC-SHA384 hex. **WS**: auth headers
  on upgrade (account-scoped key, time-based nonce) or Bearer token; private
  streams + `order.place`/`order.cancel` methods in vendor AsyncAPI.
- **bitFlyer REST**: private = `ACCESS-KEY`, `ACCESS-TIMESTAMP`,
  `ACCESS-SIGN` = HMAC-SHA256(secret, timestamp+method+path+body) hex.
  Limits 500/5min IP, 500/5min private, 300/5min order-place/cancel-all total.
  Withdrawal needs 2FA `code`. **WS**: JSON-RPC `auth` method
  (api_key/timestamp/nonce/signature=HMAC-SHA256(secret, timestamp+nonce))
  before private channels; check `result: true`.

## Testnet / sandbox

- **Bitstamp**: REST vendor spec lists `https://sandbox.bitstamp.net`
  ("Test server") alongside production. No sandbox WS documented.
- **Gemini**: full sandbox — `https://api.sandbox.gemini.com`,
  `wss://ws.sandbox.gemini.com` (in both vendor specs).
- **Bithumb**: no testnet/sandbox documented.
- **bitFlyer**: no testnet/sandbox documented; API Playground is live
  environment (real secret, own risk).

## Gaps (not invented)

- **Bitstamp WS private channels**: official page
  https://www.bitstamp.net/websocket/v2/ was bot-blocked on direct fetch
  (Incapsula) and timed out via text fetch. Public channels
  (live_trades/live_orders/order_book/detail_order_book/diff_order_book),
  subscribe/unsubscribe, `bts:subscription_succeeded`, `bts:heartbeat`,
  `bts:request_reconnect` are modelled; private-channel names/schemas and the
  funding-rate/announcement channels the official page lists are **omitted**
  until re-verified against the official page in a real browser.
- **Gemini Prediction Markets**: separate vendor spec
  (`specs/openapi/prediction-markets.yaml`) not merged into
  `gemini_rest_openapi.yaml`; collect separately if in scope. FIX 4.4 also
  offered, out of scope here.
- **Bithumb SIMPLE format**: abbreviated response field names exist per
  official tables but are not modelled as separate schemas. REST fragments
  carry no `securitySchemes`; auth described above/in info, public ops declare
  `security: []`.
- **bitFlyer**: response schemas built from documented examples
  (`additionalProperties: true`); Socket.IO realtime transport not modelled
  (JSON-RPC only). Alias paths (`/v1/markets`, `/v1/board`, `/v1/ticker`,
  `/v1/executions`, regional variants) included as documented.
- Hindsight recall at start failed (IncompleteRead from the service); no
  prior-collection context was retrieved. Retain attempted at finish.
