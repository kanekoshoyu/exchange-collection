# Avantis — API docs patch candidate

Checked: 2026-12-22. Status: candidate. **Contract/SDK venue, no official trading REST/WS API found.** No account created.

## Official sources
- Official Python Trader SDK: https://github.com/Avantis-Labs/avantis_trader_sdk/blob/e5c1078423c0d2e7562cf86f12cc42404669f924/README.md
- Avantis org: https://github.com/Avantis-Labs (also `avantis-sdk`, `avantis_trader_sdk_docs` repos)
- Protocol docs host named in SDK README: https://docs.avantisfi.com/ (not opened in this pass — collector to verify)

## REST / WebSocket
- No public REST trading API found. Trading is on-chain smart-contract interaction on Base via SDK (`TraderClient`: read/write contract, sign-and-receipt, USDC balance/approve; trade RPC builds open/close/cancel/TP-SL/margin txs).
- Market data: Pyth Network price feeds (HTTP + `wss://hermes.pyth.network/ws` per SDK feed client) and an Avantis Socket API for pair metadata/open interest (exact official URL not captured — GAP, extract from SDK config, do not guess).
- Unofficial TS SDK notes explicitly: no public REST API for price feeds/volume/market stats; use Pyth + Socket API. That SDK is community/beta, not official.

## OpenAPI / AsyncAPI
- None found. Collection candidate = contract ABIs/addresses + SDK docs + Pyth/Socket API references, labelled non-OpenAPI. Do not fabricate a REST spec.

## Testnet
- GAP/conflicting: unofficial TS SDK supports `base-sepolia`; official Python SDK docs in this pass describe Base Mainnet contracts. Collector must verify whether official testnet contracts/SDK config exist before claiming testnet support.

## Auth
- EVM wallet signing: local private key signer or AWS KMS signer in official SDK. No API keys. Funded Base wallet (USDC + gas) required for mainnet exercise; zero-balance only for reads/simulation — verify.

## Gaps
- Socket API official endpoint/docs, contract address list (versioned), official testnet, Pyth feed ID catalogue, MCP/Veranta surface appearing in SDK repo docs (new, unverified — separate candidate, do not conflate with trading API).

## Collected 2026-12-23 (local only, no PR) — REBRAND: Avantis = Veranta
Stub premise superseded: Avantis rebranded to **Veranta** 2026-09-14 (same protocol/contracts/API keys; docs.avantisfi.com→docs.veranta.xyz, SDK avantis-trader-sdk→veranta-sdk). V2 protocol live 2026-08-12 is API-first with a real trading API, so no ABI/watchlist-only treatment — official spec vendored. Collector decision: rename venue id avantis→veranta (files kept under avantis/ stub name here).
- `asset/veranta_rest_openapi.yaml` — OFFICIAL vendor: https://tx-builder.veranta.xyz/openapi.json (linked from sdk.veranta.xyz llms.txt). OpenAPI 3.0.3, "Veranta v2 API" v2.0.0, 62 paths / 117 ops (tx calldata builders, EIP-712 intent builders, relay, reads). JSON→YAML + `x-source-*`; upstream servers listed testnet only, mainnet tx-builder.veranta.xyz added per sdk configuration docs (testnet = Base fork, same chain id 8453, fundTestnetWallet). Note: this is tx-builder surface only — core/data/history/feed/risk/twap/batched-market services (gateway prod-api.veranta.xyz / staging-api.veranta.xyz) are NOT in this spec; gap for collector.
- `asset/veranta_ws_asyncapi.yaml` — AUTHORED AsyncAPI 3.0 (no official AsyncAPI): Socket.IO pair-data `RES:DATA` only (data.veranta.xyz / testnet-data.veranta.xyz). Lazer SSE, Pyth Hermes WS, Pusher order events, batched-market SSE documented in info, not modelled. Deprecated ExecutionConfirmedInFlashblock excluded.
- Auth: delegate/API key = registered EIP-712 signer (can trade, cannot withdraw/approve/add delegates); relayer gasless or direct RPC. V1 TraderClient/ABIs superseded — excluded as deprecated.
- Validated: YAML parse, semver, $refs resolve (REST has no $refs, fully inline).
