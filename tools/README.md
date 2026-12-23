# tools

Language-neutral spec tooling. Specs live in `../asset/`; generators
(e.g. `../codegen/`, Rust) are consumers, not the product.

- `validate_specs.py` — validator gate: parse, filename convention,
  operationId, securitySchemes, typed-field metrics, skeleton detection.
  CI runs it against `baseline.json` (ratchet: regressions fail).
- `fix_auth.py` — evidence-based auth modelling: adds OpenAPI
  `securitySchemes` / AsyncAPI server security only where the spec
  itself evidences the transport; signing detail in `x-signing`.
- `fix_specs.py` — deterministic hygiene: missing/duplicate
  operationIds, invalid schema `type:` values.
