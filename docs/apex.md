# ApeX (Omni) — API collection patch (P1, 2026-12-23)

**Verdict: collect. No downloadable official OpenAPI/AsyncAPI spec — both
specs here are AUTHORED from official docs.** Perp DEX (zkLink), v3 API.
Note: ApeX's "OpenApi" naming = their SDK programme, not an OpenAPI document.
Legacy ApeX Pro (pro.apex.exchange) excluded — Omni is current.

## Files
- `openapi.yaml` — authored OpenAPI 3.1, **40 paths / 41 operations** (docs v3).
- `asyncapi.yaml` — authored AsyncAPI 3.0, 7 topic channels.

## Official sources (source of truth)
- Docs: https://api-docs.omni.apex.exchange/ (v3.0.0, Slate single-page,
  retrieved 2026-12-23; request/response parameter tables parsed)
- Official SDK: github.com/ApeX-Protocol/apexpro-openapi (Python `apexomni`,
  cloned; endpoint strings cross-checked)
- Official-spec check: `api-docs.omni.apex.exchange/openapi.json` → 403;
  no spec file in SDK repo. Hence authored.

## Coverage (docs vs SDK)
- Docs: 41 operations incl. RWA sub-account (`/v3/stock/register-account`,
  `/v3/stock/generate-api`, `/v3/stock/account`; RWA order reuses
  `POST /v3/order` with `account_type=rwa`).
- SDK-only v3 paths NOT in docs (17, excluded from spec, collector decide):
  all-api-keys, batch-orders, bind-ip, change-pub-key, contract-transfer,
  contract-transfers, delete-api-key, delete-client-order-ids, delete-orders,
  generate-api-key, new-onboarding, order-fills, stock, transfer,
  transfer-out-to-address, withdraw-list, withdraws-by-time-and-status.
- Docs-only (not in SDK strings): onboarding, submit-withdraw-claim, symbols,
  time, stock/* (RWA newer than SDK snapshot).
- Request params/types/required from docs tables; POST bodies
  `application/x-www-form-urlencoded`; responses permissive envelope
  `{code,data}` — not vendor schema.

## Endpoints / testnet
- Mainnet REST `https://omni.apex.exchange/api`, WS
  `wss://quote.omni.apex.exchange/realtime_{public,private}`.
- Testnet REST per docs `https://testnet.omni.apex.exchange/api`, WS
  `wss://qa-quote.omni.apex.exchange/...`; faucet at
  testnet.omni.apex.exchange/faucet (BNB test chain / Base Sepolia).
  **Discrepancy:** SDK constant `APEX_OMNI_HTTP_TEST=https://qa.omni.apex.exchange`.
  Live-probed 2026-12-23: `/api/v3/time` 200 on mainnet, testnet.omni AND
  qa.omni — both testnet hosts answer; docs host used as canonical.

## Auth (two signatures)
- Private REST: headers `APEX-API-KEY`, `APEX-PASSPHRASE`, `APEX-TIMESTAMP`,
  `APEX-SIGNATURE` = HMAC-SHA256(base64(secret), timestamp+method+path+sorted
  body). Keys from omni.apex.exchange/keyManagement or SDK registration.
- Orders/transfers/withdrawals additionally: zkKeys payload signature
  (`l2Key`/`seeds` derived from wallet onboarding signature) in body.
- Public: time, symbols, depth, trades, klines, ticker, history-funding,
  generate-nonce, onboarding. Zero-balance: public reads + testnet faucet
  account exercisable; mainnet trading needs funded account.
- Rate limits (docs): 600 req/60s per IP, 300 POST/60s; 403 when exceeded.

## WebSocket
- Public topics: `orderBook{25|200}.H.{symbol}`, `recentlyTrade.H.{symbol}`,
  `instrumentInfo.H.{symbol}`, `instrumentInfo.all`,
  `candle.{interval}.{symbol}`. Private: `ws_zk_accounts_v3`, `ws_notify_v1`
  (auth message after connect). Subscribe `{"op":"subscribe","args":[...]}`,
  ping 15s.

## Gaps
1. 17 SDK-only endpoints undocumented — verify against live/docs changelog
   before adding (batch-orders especially).
2. Response schemas permissive; zk signing not expressible in OpenAPI
   (documented in spec description only).
3. Testnet host discrepancy (above); RWA account/key routing rules in docs
   prose only.
