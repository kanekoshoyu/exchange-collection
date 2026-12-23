# Contributing to exchange-collection

Thank you for helping keep this collection accurate. The most valuable
contribution is a spec: a new venue, or a correction to an existing one.
This project is language-neutral — you do not need Rust (or any particular
language) to contribute a spec. Generated clients are a downstream product
of the specs, not a prerequisite for changing them.

## What belongs here

- REST APIs described as [OpenAPI](https://www.openapis.org/) documents
  (v3.x): `asset/{exchange}_rest_openapi.yaml`
- WebSocket APIs described as [AsyncAPI](https://www.asyncapi.com/)
  documents (v3.0.x): `asset/{exchange}_ws_asyncapi.yaml`
- A provenance note in `docs/{exchange}.md`: where the spec came from,
  what is missing, and anything a user must know before trading on it.

One venue may have several rows when it runs several distinct APIs
(different products, account modes, chains or environments). Name each
file for the API it describes (e.g. `kucoin_classic`, `kucoin_uta`) and
explain the split in the README table and the provenance note. Do not
merge distinct APIs into one file, and do not duplicate a file under a
second name.

## Adding or updating a spec

1. **One venue per pull request**, so each change can be reviewed and
   reverted on its own.
2. **Prefer the official spec.** If the venue publishes an OpenAPI or
   AsyncAPI document, vendor it and record the source URL and retrieval
   date in `docs/{exchange}.md`. If it only publishes prose docs, author
   the spec from those docs and link the exact pages you used.
3. **Never invent endpoints, fields or enum values to fill a gap.**
   A labelled gap is useful; a guessed endpoint is a bug that looks
   like a feature. Note known gaps in the provenance note instead.
4. **Keep the `asset/` path and filename convention.** Downstream links
   (the spec viewer, mock servers, generated clients) address specs by
   these paths; renaming a file breaks them.
5. **Validate before submitting.** The YAML must parse, and the document
   must validate as OpenAPI v3.x / AsyncAPI v3.0.x with any standard
   validator for the format. `done` in the README table means exactly
   this: spec present in `asset/` and parse-validated.
6. **Update the README table** in the same PR: one alphabetical row per
   API, venue name hyperlinked to the venue's official API documentation
   (or to its provenance note/spec in this repo when no official docs
   URL is recorded), REST/WS cells linking the spec files, the
   Beeceptor mock-server link for the REST spec, and a Notes link when
   a provenance note exists. Preserve existing hyperlinks and mock
   links when editing a row.
7. **Do not commit editor or tool state** (`.vscode/`, `.idea/`,
   generated clients, build output). These are gitignored; keep it
   that way.

## Provenance note checklist (`docs/{exchange}.md`)

- Source: official spec URL, or the prose-doc pages the spec was
  authored from, with retrieval date.
- Scope: which products/markets the spec covers, and which it does not.
- Environments: mainnet vs testnet/sandbox hosts, and whether trading
  can be exercised with a zero-balance or unfunded account.
- Auth: scheme, key type, and any account activation or gating needed
  before orders can be placed.
- Gaps and quirks: missing endpoints, undocumented behaviour, binary
  encodings, rate limits — labelled, never silently smoothed over.

## Deprecated and dead venues

Specs for venues you cannot trade on are not collected, and venues that
die are removed: a spec for a dead exchange is worse than no spec,
because downstream code will happily generate a client for it. The
README's deprecated/excluded table records notable exclusions and why
(ceased trading, shut down, distressed, mainnet unproven, too thin to
enumerate, stub-only spec). If you propose removing or re-adding a
venue, cite the evidence (announcement, status page, live endpoint)
in the PR. Deprecated API versions on live venues are dropped in
favour of the current version.

## Other protocols (FIX, SBE, protobuf, …)

FIX and friends are optional extras, not part of the core collection:
for almost every venue, REST + WebSocket is sufficient to trade, and
the binary/institutional protocols are usually gated. They are
registered in `docs/` notes where known (see the README section
"Other protocols") rather than collected as `asset/` specs, until
there is an agreed format for a FIX dictionary / SBE schema / `.proto`
registry alongside the OpenAPI/AsyncAPI assets. If a venue's main
product genuinely cannot be traded over REST + WebSocket, say so in
its provenance note with evidence — that is the exception that would
change this policy. Open an issue to discuss before adding a new
protocol format.

## Codegen

`codegen/` turns the specs in `asset/` into clients. It is one
consumer of the collection, written in Rust as an implementation
detail; the specs themselves are language-neutral and any generator
that reads OpenAPI/AsyncAPI can be used with them. Changes to codegen
should not change spec paths, filenames or formats, and generated
output is published to per-language repositories, never committed here.

## Questions

Open an issue. This project is maintained by
[Daometric](https://daometric.com).
