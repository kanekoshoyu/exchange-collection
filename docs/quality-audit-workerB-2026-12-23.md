# Worker B — Exchange Collection spec quality audit

Scope: `~/workspace/exchange-collection-collector/asset/*.yaml`, parsed 2026-12-23.
Per-file data: `audit.csv` (301 rows, all metrics) · per-venue: `venues.csv` (159 rows) ·
reproduce: `python3 audit.py && python3 analyze.py` (in this directory). No PR, no spec edits.

## Verdict in one line

The claim **159 venues / 301 YAML is exact** and all 301 parse — but quality is **bimodal**:
~92 files are deep, near-fully-typed specs (median typed ≈99%), while **133/301 files (44%) are
breadth skeletons** whose schemas are majority generic free-form `object` (median authored file:
**13.3% typed / 86.0% generic**, 0 modelled fields in 137 files). Coverage counts paths/channels;
it does **not** yet mean codegen-ready typed clients for roughly half the collection.

## Inventory (verified)

| | count |
|---|---|
| YAML files | 301 (158 REST OpenAPI + 143 WS AsyncAPI), 43.2 MB, 1,207,932 lines |
| Venue bases (filename prefix) | 159 — 142 with REST+WS, 16 REST-only, 1 WS-only (`qfex_mds`) |
| Parse failures | **0/301** |
| REST operations | 10,905 (median 45.5/file; max gateio 537, htx 397, binance 323) |
| WS channels / messages / operations | 1,899 / 3,252 / 2,496 (median 10 channels/file; 25 WS files declare 0 operations) |
| Spec versions | REST: 3.0.3×87, 3.1.0×36, 3.0.0×23, 3.0.1×7, 3.0.2×4, 3.1.2×1 · WS: AsyncAPI 3.0.0×141, 2.6.0×2 |
| REST-only venues | aster_bapi, aster_chain, bit2c, bitexen, bitoasis, btcbox, carbon, coinhako, coinspot, orderly_sv, paradex_testnet, quidax, revolutx, stormtrade, synfutures, zebpay |

Note: "venue" = filename base, so product variants count separately (binance / binance_usdm /
binance_coinm / binanceus, bitget_classic_v2 / bitget_uta_v3, kucoin_classic / kucoin_uta, …).
Distinct companies < 159.

## Vendored vs authored (x-source provenance)

Classification from explicit markers only (`x-vendored`, `x-authored`, `x-official-spec`,
`x-coverage`, `x-provenance`, "(authored)" title / `authored-*` version, sha256 pins). A bare
docs URL is **not** counted as either.

| class | files | REST | median ops | median typed% | median generic% | median score | securitySchemes | examples |
|---|---|---|---|---|---|---|---|---|
| vendored | 19 | 18 | 85 | 99.0 | 1.0 | 88.6 | 15/19 (79%) | 18/19 (95%) |
| vendored+authored-annotated (+partial binance) | 6 | 4 | ~44–323 | 99.6 | 0.4 | 73.0 | 1/6 | 3/6 |
| authored | 193 | 84 | 16 | **13.3** | **86.0** | **22.5** | 22/193 (11%) | 19/193 (10%) |
| no-provenance (no x-* at all) | 54 | 35 | 48 | 99.2 | 0.8 | 86.4 | 29/54 (54%) | 38/54 (70%) |
| source-url-only / x-other (unclassified) | 29 | 17 | ~29–46 | ~98.5–99.3 | ~1 | ~80–90 | 12/29 | 22/29 |

- Only **25/301 files (8%) are provably vendored** from an official machine-readable spec.
  The deep tail is mostly *unlabelled*: 54 files have no provenance markers at all yet are
  median 99.2% typed / 208 KB — they look vendored or heavily curated, but nothing in-file proves
  origin, version, or freshness. Provenance, not depth, is their gap.
- Authored ≠ bad per se (binance/okx/bitget_classic_v2 authored files score ≥98.8), but the
  authored *bulk* is the 2026-12-23 expansion pattern (`x-coverage: expanded-*-generic-schemas`):
  endpoints/channels enumerated, payloads left as generic envelope. Spot-checked verbatim:
  htx responses are `schema: {type: object}` "vendor envelope; see provenance docs";
  orderly WS payloads are `type: object` "not fully typed here".

## Schema depth / typed vs generic

Schema node = every `schema:`/`payload:` value, `components/schemas/*`, property schema,
`items`/`additionalProperties` schema (deduped). **Generic** = free-form `type: object` with no
properties/typed additionalProperties, empty `{}`, or untyped description-only schema.
**Typed** = primitive/array/enum/$ref/composition/object-with-properties.

| | all | REST | WS |
|---|---|---|---|
| schema nodes | 170,849 | 144,186 | 26,663 |
| typed (aggregate) | 161,919 (94.8%) | 95.1% | 92.9% |
| generic (aggregate) | 8,930 (5.2%; 7,048 free-object + 387 empty) | 4.9% | 7.1% |
| **median file typed%** | 81.8 | 94.4 | **0.0** |
| files generic >50% | **133/301 (44%)** | — | 73 WS files at typed 0% |
| files typed <25% | 110/301 | 35/158 | 75/143 |
| modelled fields (properties) | 104,509 | 85,174 | 19,335 |
| files with 0 fields | 137/301 | 64/158 | 73/143 |
| files with 0 component schemas | 188/301 | 85/158 | 103/143 |
| typed fields / all fields | 99.0% | 99.0% | 98.9% |
| required fields / all fields | 42.5% | 43.1% | 40.0% |
| enums / formats / $refs | 8,541 / 17,554 / 24,320 | 6,503 / 15,608 / 21,665 | 2,038 / 1,946 / 2,655 |
| median max nesting depth | 1 | 2 | 0 |

The aggregate 94.8% typed is **concentration, not uniformity**: top-10 files hold 26% of all
schema nodes, 29% of fields, 45% of examples. Where fields exist they are almost always typed
(99%) — the failure mode is *absence* of fields, not mistyped fields. One file has no schemas at
all: `edgex_rest_openapi.yaml` (43 ops, responses with no content/schema, 0 params modelled).

## Security / auth modelled

| | all | REST | WS |
|---|---|---|---|
| ≥1 `securitySchemes` entry | 79/301 (26%) | 68/158 (43%) | 11/143 (8%) |
| global `security:` | 11/301 | 11/158 | 0 |
| auth in prose only, no scheme | **191/301 (63%)** | 81/158 | 110/143 |
| no auth mention anywhere | 31/301 | 9/158 | 22/143 |
| REST ops carrying a `security:` key | — | 3,968/10,905 (36%) | — |
| WS files with server-level security | — | — | 5/143 |

Auth is the second-largest gap after typing: for 63% of files a code generator learns signing
only from free-text description (HMAC header names, canonical string, EIP-712, JWT…) — present
for a human, invisible to a converter. Even vendored files miss schemes when signing is
query-string based (binance documents this honestly in prose; scheme = header only).

## Examples, errors, descriptions

| | REST (158) | WS (143) |
|---|---|---|
| files with ≥1 example node | 69 (44%); 37,308 nodes | 31 (22%); 6,524 nodes |
| files with zero examples | 89 | 112 |
| error responses (4xx/5xx/default) | 13,110 of 24,042 responses; median 0.6/op | n/a (no error-channel modelling counted) |
| files with zero error responses | **68/158 (43%)** — incl. htx, kucoin_classic/uta, binance_usdm/coinm, bingx, jucoin | — |
| ops with summary / description | 96.5% / 55.0% of 10,905 | info description 143/143 |
| params modelled / described-or-$ref | 21,224 / 75.0% | — |
| requestBodies / with schema | 3,527 / 93.9% | — |

## Composite score & rankings

Transparent /100 per file: typed% 30 + typed-fields% 15 + auth modelled 15 (prose-only 5) +
errors-per-op (REST) or messages-per-channel (WS) 15 + examples-per-op/channel 10 +
descriptions 10 + depth 5. It rewards codegen-readiness, not endpoint breadth — a 397-op
skeleton (htx) correctly ranks near the bottom. Bands: ≥80: 92 files · 60–79: 52 · 40–59: 18 ·
20–39: 86 · <20: 53.

### Best files
| score | file | source | ops/ch | typed% | generic% | fields | secSchemes | examples | err/op | depth |
|---|---|---|---|---|---|---|---|---|---|---|
| 100.0 | `aevo_rest_openapi.yaml` | no-provenance | 117 | 99.9 | 0.1 | 2087 | 2 | 447 | 3.46 | 8 |
| 100.0 | `bitvavo_rest_openapi.yaml` | no-provenance | 31 | 100.0 | 0.0 | 355 | 4 | 388 | 1.0 | 4 |
| 100.0 | `bullish_rest_openapi.yaml` | x-other(unclassified) | 80 | 99.9 | 0.1 | 756 | 1 | 450 | 3.54 | 4 |
| 100.0 | `upbit_rest_openapi.yaml` | x-other(unclassified) | 40 | 100.0 | 0.0 | 359 | 1 | 555 | 1.57 | 4 |
| 99.9 | `binance_rest_openapi.yaml` | vendored+authored-annotated+partial | 323 | 99.8 | 0.2 | 2789 | 1 | 2565 | 1.9 | 6 |
| 99.7 | `bitget_classic_v2_rest_openapi.yaml` | authored | 102 | 100.0 | 0.0 | 779 | 4 | 511 | 1.0 | 5 |
| 99.7 | `btse_rest_openapi.yaml` | source-url-only(unclassified) | 67 | 99.4 | 0.6 | 670 | 16 | 109 | 2.09 | 4 |
| 99.6 | `sxbet_rest_openapi.yaml` | vendored | 60 | 98.9 | 1.1 | 678 | 2 | 275 | 2.5 | 5 |
| 99.1 | `interactivebrokers_rest_openapi.yaml` | x-other(unclassified) | 193 | 97.2 | 2.8 | 4010 | 2 | 865 | 3.43 | 7 |
| 99.0 | `bitkub_rest_openapi.yaml` | authored | 29 | 97.9 | 2.1 | 382 | 3 | 28 | 1.0 | 4 |
| 99.0 | `whitebit_rest_openapi.yaml` | no-provenance | 147 | 97.2 | 2.8 | 1786 | 6 | 1840 | 2.06 | 6 |
| 98.9 | `okx_rest_openapi.yaml` | authored | 219 | 99.9 | 0.1 | 1633 | 4 | 299 | 1.0 | 5 |
| 98.8 | `ripio_rest_openapi.yaml` | vendored | 89 | 97.6 | 2.4 | 1606 | 1 | 1117 | 1.73 | 7 |
| 98.7 | `gemini_rest_openapi.yaml` | no-provenance | 76 | 99.9 | 0.1 | 905 | 3 | 415 | 5.32 | 3 |
| 98.6 | `ondoperps_rest_openapi.yaml` | no-provenance | 102 | 99.5 | 0.5 | 939 | 2 | 712 | 3.82 | 3 |

### Worst files
| score | file | source | ops/ch | typed% | generic% | fields | secSchemes | examples | err/op | depth |
|---|---|---|---|---|---|---|---|---|---|---|
| 5.0 | `biconomy_rest_openapi.yaml` | authored | 18 | 0.0 | 100.0 | 0 | 0 | 0 | 0.0 | 0 |
| 5.0 | `btcbox_rest_openapi.yaml` | authored | 11 | 0.0 | 100.0 | 0 | 0 | 0 | 0.0 | 0 |
| 5.0 | `coinmate_rest_openapi.yaml` | authored | 17 | 0.0 | 100.0 | 0 | 0 | 0 | 0.0 | 0 |
| 5.0 | `gmocoin_rest_openapi.yaml` | authored | 39 | 0.0 | 100.0 | 0 | 0 | 0 | 0.0 | 0 |
| 5.0 | `independentreserve_rest_openapi.yaml` | authored | 42 | 0.0 | 100.0 | 0 | 0 | 0 | 0.0 | 0 |
| 5.0 | `katana_rest_openapi.yaml` | authored | 35 | 0.0 | 100.0 | 0 | 0 | 0 | 0.0 | 0 |
| 5.0 | `osl_rest_openapi.yaml` | authored | 3 | 0.0 | 100.0 | 0 | 0 | 0 | 0.0 | 0 |
| 5.0 | `txflow_rest_openapi.yaml` | authored | 5 | 0.0 | 100.0 | 0 | 0 | 0 | 0.0 | 0 |
| 5.3 | `binanceus_rest_openapi.yaml` | authored | 94 | 0.9 | 99.1 | 0 | 0 | 0 | 0.0 | 0 |
| 5.5 | `htx_rest_openapi.yaml` | authored | 397 | 1.6 | 98.4 | 0 | 0 | 0 | 0.0 | 0 |
| 6.3 | `ndax_rest_openapi.yaml` | no-provenance | 38 | 4.4 | 95.6 | 0 | 0 | 0 | 0.0 | 0 |
| 6.5 | `archprime_rest_openapi.yaml` | authored | 28 | 5.0 | 95.0 | 0 | 0 | 0 | 0.0 | 0 |
| 6.7 | `arcus_rest_openapi.yaml` | authored | 77 | 5.7 | 94.3 | 0 | 0 | 0 | 0.0 | 0 |
| 7.0 | `weex_rest_openapi.yaml` | authored | 118 | 6.7 | 93.3 | 0 | 0 | 0 | 0.0 | 0 |
| 8.5 | `woo_rest_openapi.yaml` | authored | 75 | 11.8 | 88.2 | 0 | 0 | 0 | 0.0 | 0 |
| 8.9 | `bit2c_rest_openapi.yaml` | authored | 30 | 13.1 | 86.9 | 0 | 0 | 0 | 0.0 | 0 |
| 9.0 | `bit2me_rest_openapi.yaml` | authored | 18 | 13.3 | 86.7 | 0 | 0 | 0 | 0.0 | 0 |
| 9.2 | `valr_rest_openapi.yaml` | authored | 88 | 14.0 | 86.0 | 0 | 0 | 0 | 0.0 | 0 |
| 10.3 | `synfutures_rest_openapi.yaml` | authored | 43 | 17.7 | 82.3 | 0 | 0 | 0 | 0.0 | 0 |
| 10.8 | `toobit_rest_openapi.yaml` | authored | 38 | 19.5 | 80.5 | 0 | 0 | 0 | 0.0 | 0 |

### Best venues (ops/channels-weighted mean of file scores)
| score | venue | files | restOps | wsChan | typed%~ | fields | sec | ex | source |
|---|---|---|---|---|---|---|---|---|---|
| 99.2 | binance | rest+ws | 323 | 18 | 98.8 | 2980 | 1 | 2728 | authored;vendored+authored-annotated+partial |
| 98.3 | qfex | rest+ws | 53 | 1 | 98.6 | 835 | 6 | 142 | no-provenance;vendored |
| 98.2 | okx | rest+ws | 219 | 52 | 99.8 | 2734 | 5 | 541 | authored |
| 97.8 | gemini | rest+ws | 76 | 21 | 93.0 | 1041 | 5 | 448 | no-provenance;x-other(unclassified) |
| 97.3 | quidax | rest | 68 | 0 | 94.7 | 3245 | 1 | 2806 | vendored |
| 97.2 | bitget_classic_v2 | rest+ws | 102 | 9 | 100.0 | 962 | 4 | 517 | authored |
| 96.9 | aevo | rest+ws | 117 | 8 | 83.3 | 2103 | 2 | 447 | authored;no-provenance |
| 95.9 | bitkub | rest+ws | 29 | 4 | 96.2 | 528 | 3 | 36 | authored |
| 95.7 | bitvavo | rest+ws | 31 | 68 | 100.0 | 923 | 5 | 834 | no-provenance |
| 95.3 | btse | rest+ws | 67 | 20 | 99.3 | 849 | 16 | 141 | source-url-only(unclassified) |
| 95.3 | interactivebrokers | rest+ws | 193 | 10 | 48.6 | 4010 | 2 | 865 | authored;x-other(unclassified) |
| 95.2 | risex | rest+ws | 113 | 10 | 99.8 | 1272 | 1 | 104 | authored;vendored |

### Worst venues
| score | venue | files | restOps | wsChan | typed%~ | fields | sec | ex | source |
|---|---|---|---|---|---|---|---|---|---|
| 5.0 | btcbox | rest | 11 | 0 | 0.0 | 0 | 0 | 0 | authored |
| 6.5 | independentreserve | rest+ws | 42 | 4 | 0.0 | 0 | 0 | 0 | authored |
| 7.4 | binanceus | rest+ws | 94 | 13 | 0.5 | 0 | 0 | 0 | authored |
| 7.7 | gmocoin | rest+ws | 39 | 7 | 0.0 | 0 | 0 | 0 | authored |
| 8.3 | weex | rest+ws | 118 | 17 | 3.4 | 0 | 0 | 0 | authored |
| 8.5 | biconomy | rest+ws | 18 | 7 | 0.0 | 0 | 0 | 0 | authored |
| 8.9 | bit2c | rest | 30 | 0 | 13.1 | 0 | 0 | 0 | authored |
| 9.2 | ndax | rest+ws | 38 | 13 | 2.2 | 0 | 0 | 0 | no-provenance |
| 9.5 | woo | rest+ws | 75 | 9 | 5.9 | 0 | 0 | 0 | authored |
| 10.1 | coinmate | rest+ws | 17 | 7 | 0.0 | 0 | 0 | 0 | authored |
| 10.2 | arcus | rest+ws | 77 | 22 | 2.9 | 0 | 0 | 0 | authored |
| 10.3 | synfutures | rest | 43 | 0 | 17.7 | 0 | 0 | 0 | authored |
| 10.7 | archprime | rest+ws | 28 | 10 | 2.5 | 0 | 0 | 0 | authored |
| 11.1 | valr | rest+ws | 88 | 15 | 7.0 | 0 | 0 | 0 | authored |
| 12.3 | toobit | rest+ws | 38 | 11 | 9.8 | 0 | 0 | 0 | authored |

## Gaps, in priority order

1. **Typed payloads for the 133 generic-majority files** (110 under 25% typed; 137 with zero
   modelled fields). Until then these are endpoint *inventories*, and any generated client
   returns `Value`/`object` — the exact failure the converter programme exists to kill.
   Biggest skeleton leverage: htx (397 ops, 1.6% typed), weex (118, 6.7%), binanceus (94, 0.9%),
   valr (88, 14%), arcus (77, 5.7%), woo (75, 11.8%), orderly WS (35 ch, 0%), txflow WS (31 ch, 0%).
2. **Auth as data, not prose** — 191 files prose-only, 31 silent. Minimum viable: securityScheme
   per signing family + `x-signing` canonical-string recipe; WS private-channel auth modelled
   per channel (only 11/143 WS files have any scheme).
3. **Error modelling** — 68 REST files define no 4xx/5xx/default response at all; median
   0.6 error responses/op. Generated clients cannot distinguish rate-limit/auth/validation.
4. **Examples** — 201/301 files have none; examples are also the cheapest source for
   inferring/validating field types in gap 1 and for converter golden tests.
5. **Provenance hygiene** — 54 deep files with zero x-* markers and 29 unclassifiable:
   add `x-source`/`x-vendored|x-authored`/`x-retrieved` (+sha256 where vendored) so freshness
   and licence/origin are auditable. Currently only 25 files prove vendoring.
6. **WS structure** — 25 files declare channels but 0 operations; median 1 message/channel
   (subscribe+data pairs mostly unmodelled); 9 files have a single channel (some legitimately
   multiplexed, e.g. whitebit 159 messages on 1 channel — check per venue, don't assume).
7. **REST-only venues (16)** — confirm each truly has no WS API vs not-yet-collected;
   `qfex_mds` is the lone WS-only base.

## Caveats

- Static structural audit only: it does not verify endpoints/fields against live venues,
  auth correctness, or that typed schemas match wire reality. A 100-score file can still be wrong.
- Typed% counts schema *nodes*; inline repetition inflates deep vendored files vs $ref-heavy
  ones. Rankings within ±5 points should be read as ties.
- Source classification is marker-based; unlabelled deep files may be vendored in fact.
- `required%` median per file is 0 because skeleton files have no fields; aggregate is 42.5%.
