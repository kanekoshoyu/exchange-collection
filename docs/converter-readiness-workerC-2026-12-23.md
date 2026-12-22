# Worker C — Quality audit: converter-readiness of exchange-collection specs

Date: 2026-12-23. Repo audited: `~/workspace/exchange-collection-collector` @ `ed60f47`
("complete REST+WS specs for all venues"). Corpus: **301 YAML = 158 REST OpenAPI + 143 WS AsyncAPI,
42 MB, 10,115 paths / 10,905 REST operations, 1,899 WS channels / 2,496 WS operations.**
Method: full-corpus structural audit (`audit.py` → `audit.json` in this directory, not a sample),
plus real-validator and real-codegen trials on samples. No PR, no accounts, repo left clean
(build `target/` removed).

**Headline: the specs are decent data (~6–7/10); the converter pipeline around them is not
ready (~2/10). Overall converter-readiness ≈ 4.5/10.** The single biggest blocker is not spec
quality — it is that the existing codegen panics on 2/3 of the corpus and there is no validator
gate anywhere in the repo or CI.

## Scores /10 per category

| # | Category | Score | Evidence (full corpus unless noted) |
|---|---|---|---|
| 1 | YAML parse + `$ref` integrity | **9** | 301/301 parse; **0 unresolved internal `$ref`s**; 1 duplicate YAML key (`hashkey_rest_openapi.yaml`, `/api/v1/spot/openOrders` silently overwritten). Deduction: `cryptocom_rest_openapi.yaml` has **242 external `$ref`s** to `exchange-schema.generated.yaml`, which is not in the repo — that file cannot be converted standalone. |
| 2 | OpenAPI validity | **7** | Real validator (`openapi-spec-validator`, installed to /tmp for this audit) on stratified sample every 4th REST file: **35/40 valid (87.5%)**. Failures are small but real: coinbase `default: ''` not in enum, hashkey string field with int default, interactivebrokers unresolved path param, btse/kucoin_uta structural. Version mix: 3.0.0×23, 3.0.1×7, 3.0.2×4, 3.0.3×87, 3.1.0×36, 3.1.2×1 — converter must handle both 3.0 (`nullable: true` ×1,453) and 3.1 (`type: [x,"null"]` ×1,811); 293 type-arrays sit inside 3.0 files (invalid there), 4 `nullable` inside 3.1 files. |
| 3 | AsyncAPI validity / structure | **5** | 141× 3.0.0, 2× 2.6.0. **25/143 files (17%) have channels but no `operations`** (2.x style; 37 channels still use `subscribe:`), 4 server entries with no `host` (aster futures/spot), 1 server protocol `https` instead of ws/wss (379 wss otherwise). A 3.0 converter will silently drop or choke on the operations-less files. |
| 4 | operationId uniqueness / naming | **6** | Present on 8,875/10,905 ops (81.4%); **duplicates are a non-problem: 2 files, 2 extra ids** (`decibel: handle_account`, `interactivebrokers: getTradingSchedule`). But 2,030 ops have none — including **all 323 binance and all 219 okx ops** (converter must synthesize names, collision-prone) — and 744 present ids are not valid identifiers (`get-v2-assets`, …) needing deterministic sanitization. |
| 5 | Schema typing / required | **6** | Where component schemas exist they are well typed: 46,566/46,608 component properties typed (99.9%), only 41 `required` entries naming a non-existent property, 23 truly bad schema `type` values (gemini `type: TimestampType` ×~10). But **85/158 REST files (54%) have zero component schemas** — everything inline (htx 397 ops, bingx 176, jucoin 212…), so generated models will be anonymous/inline-duplicated. 492 bare `type: object` (no properties, no additionalProperties), 1,573 empty `{}` schemas, 263 ops with no response schema, 3 ops with no responses, 6 undeclared path variables, **692 money-ish properties (`price/qty/amount/balance/fee`) typed `number`** (f64 precision — converter should map to decimal/string, spec doesn't say). 90/158 REST files define no `securitySchemes` (auth is prose-only; generated client can't sign). |
| 6 | Enum forward-compatibility ("unknown") | **2** | 8,844 enums total; only **112 (1.3%) contain an unknown/other catch-all** (REST 97/6,680, WS 15/2,164; authored WS **0/450**). Generated Rust enums without `#[serde(other)]` will fail deserialization the day a venue adds a value — this is the classic production break. Also 1,004 enums contain values that aren't valid identifiers (`24h`, `T+0`, `us-1`, empty string), 69 contain Rust keywords (`true`…), 70 have no `type`, 11 include `null`, 8 defaults not in their enum. Converter must inject unknown-variant + rename map; specs alone don't carry it. |
| 7 | AsyncAPI payload depth | **5** | Bimodal. Deep end is genuinely good: reya avg payload depth 7.8, gateio 7.2, deribit 6.8, whitebit 159 messages/depth 4.5, hyperliquid 139 schemas. Shallow end: **74/143 WS files have average payload depth ≈1** — generic `type: object, additionalProperties: true` placeholders (zaif is the type specimen, honestly labelled GAP). 22 messages with no payload, 2 empty payload, 176 bare-object payloads, 205/1,399 component messages are untyped maps, **82% of messages have no examples** (no fixture to test generated decoders against). Payload = `$ref` 608, inline-properties 451, map 205, primitive 24, oneOf/other 111 (of component messages). |
| 8 | Provenance (vendored vs authored) | **7** | 193/301 files carry a source marker. Heuristic classification from header/`x-source`: REST 67 vendored / 42 authored / 27 sourced-unclear / 22 unknown; WS 21 / 81 / 33 / 8. Vendored files are far richer (REST 103 schemas/file, 384 KB avg) than authored (24 schemas/file) and authored WS is thinnest (3.8 schemas/file, 19 KB, 14 ops/file). Authored ≠ bad (hyperliquid REST: 102 schemas, validator PASS) but authored-WS is where generic payloads concentrate. |
| 9 | Existing validator/codegen in repo | **2** | **No validator in repo or CI** (per-exchange `validate.py` scripts mentioned in docs/ were not committed). Codegen (`codegen/`, 941 LOC) shells out to `openapi-generator-cli` + `asyncapi generate fromTemplate asyncapi-rust-ws-template`; neither binary (nor a JRE) is present here, CI installs them unpinned on `release` branch only. Verified failures below. |

## Codegen/validation trials actually run

1. `cargo build -p exchange-collection-codegen` — **builds** (warnings only).
2. `cargo test -p exchange-collection-codegen` — **does not compile**: tests reference removed
   fields (`CollectionWorkspace.version/exchange_crates`, E0609 ×2); further stale assertions
   behind that (`test_codegen_command` expects `generate models rust …`, `test_current_version`
   expects 0.1.0 vs Cargo 0.2.2, tests canonicalize `../target/...` paths that don't exist).
3. Codegen on `asset/pacifica_rest_openapi.yaml` — **panics**:
   `input.rs:243 Failed to parse YAML: info.version: invalid version string format`.
   Cause: `info.version` must be exactly `x.y.z`; **200/301 files violate that**
   (99 REST + 101 WS: `authored-2026-12-23`, `expanded-2026-12-23`, `v4.106.195`, `0.1`,
   `trading-2.0.1+marketdata-1.1`, …) and the parse is `.expect()`, so batch mode dies on the
   first such file. This alone blocks converting the current corpus.
4. Codegen on `asset/lighter_rest_openapi.yaml` (clean vendored, semver OK) — generator binary
   missing → error collected, then **prints "code generation complete" and exits 0**. Failures
   are swallowed; CI would go green with zero output. Also the command construction passes
   `"-g rust"`, `"-i <path>"`, `"-o <dir>"` as single argv entries with embedded spaces
   (`main.rs` `command_for_codegen_protocol_crate`), which `openapi-generator-cli` will reject
   even when installed — untested path.
5. `openapi-spec-validator` sample (above): 35/40 valid. Spot checks: binance, hyperliquid,
   okx, bybit, paradex, pacifica, kraken VALID; lighter INVALID (`required: "perps,spot,…"`
   string instead of bool — 9 such non-bool `required` in corpus), coinbase INVALID (enum
   default), gateio validator crash on int response-code keys (430 int-keyed response codes
   corpus-wide; YAML `200:` vs `'200':` inconsistency).
6. AsyncAPI CLI validation (`npx @asyncapi/cli validate`, completed after main audit):
   `zaif_ws_asyncapi.yaml` — **valid**, 0 errors/warnings, 1 info (not latest 3.1.0).
   Note this confirms the point: a generic-payload stub passes AsyncAPI validation, so
   validity ≠ converter-readiness. The lighter WS run timed out during npx fetch and
   produced no verdict; AsyncAPI validity otherwise remains structurally audited only.

## Sample deep-dives (vendored vs authored)

| File | Class | Ops | Schemas | Enums (unknown) | Note |
|---|---|---|---|---|---|
| coinbase REST | vendored 3.1 | 51 | 385 | 110 (10) | Best-in-class; still enum-default invalid, `info.version: '0.1'` panics codegen, dotted schema names ×~hundreds (852 bad schema names corpus-wide, mostly coinbase) |
| lighter REST | vendored 3.0 | 95 | 183 | 95 (1) | Clean; invalid `required` string |
| gateio REST | vendored | 537 | 649 | 423 (6) | Biggest surface; version `v4.106.195` panics codegen |
| kucoin_classic REST | vendored | 262 | 8 | 469 (1) | Vendored but inline-everything: 9 `$ref`s in 2.2 MB |
| hyperliquid REST | authored | 3 | 102 | 21 (0) | Authored done right; 1 op missing operationId, no securityScheme (body-signed, prose) |
| binance / okx REST | authored/enriched | 323 / 219 | 42 / 164 | 73 / 314 (0) | Validator PASS, 0 unresolved refs — but **zero operationIds** |
| pacifica REST | authored | 99 | 0 | 0 | All inline, no auth scheme, version string panics codegen |
| hyperliquid / okx / paradex WS | authored/vendored | 59/181/40 | 139/192/141 | — | Deep payloads (avg depth 3.3–4.0) |
| zaif WS | authored | 0 | 0 | 0 | 1 channel, generic payload, no operations — placeholder, honestly labelled |
| cryptocom REST | vendored | 96 | 241 | 0 | 242 external refs to a file not in repo — unconvertible as-is |

## P0 fixes (in order; first three unblock everything)

1. **Codegen version parse must not panic** — accept any `info.version` string (store raw;
   derive crate version separately), or normalize all 200 files to semver and put the
   authored/expanded date in `x-` fields. Pick one; enforce in CI. (~1 file or a scripted sweep.)
2. **Add a validator gate** — `openapi-spec-validator` (or redocly/spectral) for REST +
   `@asyncapi/cli validate` for WS, pinned versions, run on every PR, fail on invalid.
   Fix the ~12% invalid REST files it surfaces (enum defaults, non-bool `required`,
   unresolved path params, int response codes → quote them).
3. **Fix codegen command construction + error propagation** — separate argv entries, non-zero
   exit when any file fails, pin generator versions, decide the AsyncAPI template
   (`asyncapi-rust-ws-template` is referenced but not in repo/pinned). Make `cargo test` compile
   and pass; delete or repair stale tests.
4. **Enum unknown-variant policy in the converter** (not per-spec): inject
   `#[serde(other)] Unknown` (Rust) / equivalent for every string enum, plus deterministic
   rename for 1,004 bad-identifier and 69 keyword values. Without this, generated clients
   break on first upstream enum addition — 98.7% of enums exposed.
5. **operationId synthesis + sanitization**: deterministic names for the 2,030 missing
   (binance/okx first), sanitize 744 hyphenated ids, fix the 2 duplicates. Generated API
   surface must be stable across regenerations.
6. **AsyncAPI operations backfill**: generate `operations` (send/receive) for the 25
   channels-only files and convert 37 `subscribe:` channels; fix aster server `host`;
   upgrade or drop the two 2.6.0 files. Decide: are generic-payload files (74 WS, depth≈1)
   "done" or stubs? Label stubs `x-coverage: stub` (zaif already does) so converter output
   isn't mistaken for typed coverage.
7. **Inline-schema hoisting**: converter-side dedup/hoist for the 85 REST files with no
   component schemas, or accept anonymous models explicitly. Same for 492 bare objects /
   1,573 empty schemas — map to a named `serde_json::Value` alias so the loss is visible.
8. **cryptocom external refs**: vendor `exchange-schema.generated.yaml` into `asset/` or
   inline the 242 refs. One file, currently unconvertible.
9. **Money typing convention**: 692 `number`-typed price/qty/amount fields — decide
   decimal-as-string vs f64 in the converter and document; specs currently ambiguous.
10. **Auth modelling**: 90 REST files without `securitySchemes` — generated clients can't
    sign; at minimum a machine-readable `x-auth` enum (none/apiKey/hmac-query/jwt/body-signed)
    per file so the wrapper layer knows what to implement.

P1: examples/fixtures for WS messages (82% missing) to contract-test decoders; unify
3.0-vs-3.1 (convert all to one, or converter normalizes `nullable`↔type-array); quote all
response codes; fix hashkey duplicate key; provenance marker on remaining 108 files.

## Caveats

- Provenance classification is heuristic (header text); counts ±few files.
- `invalid_type` raw count in audit.json (3,025) includes false positives (examples,
  securitySchemes, properties named `type`); refined schema-position count is 23 — use that.
- WS message counts double-count channel messages that `$ref` component messages;
  component-message payload breakdown (1,399) is the cleaner denominator.
- AsyncAPI validator confirmed only zaif (valid stub); lighter timed out. Category 3/7 scores are structural, not validator-backed.
- Hindsight: recall at start failed (`IncompleteRead` from helper after ~89s); retain attempted
  at end — see parent report. Key never copied.
