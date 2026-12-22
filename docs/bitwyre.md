# Bitwyre — exchange-collection worker deliverable

Verified **2026-12-22** against official docs: https://docs.bitwyre.com/ and the
full Bitwyre API docs at https://www.yefta.com/ (crawled 2026-12-22 08:00 UTC).
Local patch only — no PR/push. Collector: copy `asset/` over the repo `asset/`
(or run `apply_patch.py --root <checkout> --apply`), then repo codegen +
clippy/check gate. Note `--apply` re-dumps YAML (formatting changes wholesale).

## Four numbers (uniform count)

| Metric | Value |
|---|---|
| REST paths / operations | **98 paths / 114 ops** — of which **39 ops on 37 paths are in official docs**; 75 ops flagged `x-unverified` |
| WS channels | **19 total = 15 verified** (9 public + 6 private) **+ 4 unverified** inherited (`stream`, `chat/`, `chats`, `notifications`); 29 send/receive operations |
| Schema completeness | REST: 102 schemas, 75 with typed properties = **73.5%**, 490 typed properties, 114/114 ops have a typed 200 envelope (`error[]`+`result`). WS: 43 schemas, 27 typed = **62.8%**, 146 properties |
| Last verified | **2026-12-22** (docs only — see unverified below) |

Schema % definition: schemas carrying a non-empty `properties` map ÷ all
component schemas. It is a depth proxy, not field-level accuracy.

## Hosts & auth

- REST `https://api.bitwyre.com` — public = GET, no auth (`security: []`);
  private = headers **`API-Key` AND `API-Sign`** (inherited spec wrongly had
  `X-API-KEY`/`X-API-SIGN` and either-or semantics). `API-Sign` =
  HMAC-SHA512(URI path + SHA256(nonce + checksum), api-secret); body/query
  carries `nonce` (increasing u64), `checksum` (SHA256 of payload), `payload`.
- WS `wss://api.bitwyre.com/ws` — public channels unauthenticated
  (connect = subscribe); private channels take **no HTTP headers**, each
  request message carries `command/nonce/checksum/api_key/api_sign/payload`
  (inherited JWT/header schemes removed).
- **FIX 4.4** (registered in REST `x-interfaces`): order entry, drop copy,
  market data. SSL/TCP to an **assigned host:port** obtained by contacting
  Bitwyre for onboarding — no public endpoint or dictionary file. Logon<A>
  with assigned SenderCompID, RawData<96> signature, Password<554>,
  CancelOrdersOnDisconnect<8013>, HeartBtInt ≤30. Messages: admin
  A/0/1/2/3/4/5; D NewOrderSingle, F Cancel, 8 ExecutionReport,
  TradeCaptureReport (drop copy), x/y SymbolList, V/W/X market data.
- **TradingView UDF** `https://api.bitwyre.com/udf` (public): only
  `/udf/config` is documented (added, typed `UdfConfig`); inherited
  `/private/udf/*` routes kept flagged unverified.

## What changed vs inherited asset (93 paths / 11 channels)

REST: global security removed; correct header names + AND semantics;
`withdrawl/gateway` → `withdrawal/gateway` (official spelling proves it);
`banking/get|post` merged to official `/private/account/banking` GET+POST;
added official `/private/pairs`, `/private/account/balance`,
`/private/orders/cancel/{order_id}`, `/private/account/deposit/fiat`,
`/private/search`, `/udf/config`; every non-official op flagged
`x-unverified` (kept, not deleted — likely frontend/internal routes);
`info.x-source-url`/`x-fetched-at`; `x-interfaces` registry (REST/WS/FIX/UDF).

WS: one server `wss://api.bitwyre.com/ws` + full channel addresses
(`public/…`, `private/…`); added 8 missing official public channels —
`pairs`, `ticker/{instrument}`, `trades/{instrument}`,
`depth/all|10|25|incremental/{instrument}`, `announcement` (singular);
typed `instrument` parameter; `PrivateRequest` envelope schema; operations
renamed to AsyncAPI-3 `send_*`/`receive_*` (pseudo `.publish`/`.subscribe`
gone); `defaultContentType: application/json`.

## Depth / gaps (honest)

- **Live endpoints NOT probed**: public-endpoint fetch was blocked by a
  browser-service 429 on 2026-12-22 and not retried. Hosts/channels are
  docs-verified only; private/FIX never tested (no account, by design).
- 75/114 REST ops and 4/19 WS channels are **unverified inherited routes**
  (convert, derivatives, escrow, forum, KYC, insider, chat WS, …). Do not
  trust codegen for them until endpoint-by-endpoint live checks; collector
  may prefer deleting them — flagged, not silently dropped.
- New public WS channels use a generic `PublicEnvelope` payload (except
  `public/time`): per-channel field tables exist in official docs but are
  not yet deep-typed. Same for added REST paths (envelope-typed only).
- Docs inconsistencies noted, not resolved: `depth/incremental` example URL
  omits `{instrument}` while its endpoint line includes it; FIX symbol table
  has placeholder min-order-size and a duplicated `eth_btc_spot` row.
- Validation: `validate.py` PASS (all `$ref`s resolve, auth matrix,
  path/channel params defined); `apply_patch.py` idempotent (byte-stable
  second run). Repo codegen/viewer acceptance **not** run (clone blocker).

## Files

- `asset/bitwyre_rest_openapi.yaml` — OpenAPI 3.0.0, 98 paths
- `asset/bitwyre_ws_asyncapi.yaml` — AsyncAPI 3.0.0, 19 channels
- `apply_patch.py` — idempotent transform (dry-run default)
- `validate.py` — structural validation + counts
