#!/usr/bin/env python3
"""Validate exchange-collection asset specs (OpenAPI REST + AsyncAPI WS).

Read-only: never edits the specs it checks.

What it checks
--------------
Hard errors (exit 1):
  * YAML does not parse, or parses to a non-mapping
  * filename breaks the convention  {venue}_rest_openapi.yaml |
    {venue}_ws_asyncapi.yaml   (venue: lowercase [a-z0-9_]+)
  * kind mismatch: a *_rest_openapi.yaml without `openapi:`, or a
    *_ws_asyncapi.yaml without `asyncapi:`
  * missing info.title / info.version
  * OpenAPI version not 3.x, AsyncAPI version not 2.x/3.x
  * REST: no/empty `paths`; an operation with no `responses`
  * WS:   no/empty `channels`
  * duplicate operationId within one file (REST operations, and
    AsyncAPI 3.x operations where present)
  * unresolved local $ref (``#/…`` pointing at nothing in the document)
  * schema node that is not a mapping/bool (e.g. tuple-form
    ``items: [...]`` — invalid in OpenAPI 3.x and AsyncAPI 3.0;
    JSON Schema 2020-12 spelling is ``prefixItems``), or a `type:`
    value outside string/number/integer/boolean/object/array/null

Warnings (exit 1 only with --strict):
  * operation without operationId
  * no `servers`
  * no securitySchemes modelled (auth invisible to a code generator)
  * AsyncAPI file with channels but no operations; message with no payload
  * generic-skeleton file (see below)

Metrics (always reported, JSON + human):
  * operationId presence (REST + WS operations)
  * securitySchemes presence: files with >=1 scheme, scheme count
    (REST components.securitySchemes; WS components.securitySchemes,
     plus server-level `security:` references counted separately)
  * typed-field metric: modelled fields = entries under `properties:`;
    a field is typed when its schema is not generic (below)
  * schema-node typing: every schema in a schema position (schema:,
    payload:, components/schemas/*, properties/*, items,
    additionalProperties, allOf/anyOf/oneOf/not, …). Example/default/
    enum *values* are never counted as schemas.
      generic = {} | description/title-only | free-form object
                ({type: object} with no properties/patternProperties and
                 additionalProperties true/absent/{}/generic)
                | array with no items
      typed   = $ref, enum/const, primitive type, array with items,
                object with properties / patternProperties / typed
                additionalProperties, composition, typed nullable union
  * generic-skeleton detection, two tiers:
      skeleton       generic_ratio >= 50% of schema nodes
      hard_skeleton  typed_ratio < 25% AND zero modelled fields
    plus a placeholder-text marker count ("generic object",
    "schema not captured", "vendor envelope", "not fully typed", …)

Ratchet / baseline
------------------
  --write-baseline baseline.json   record today's totals + per-file state
  --baseline baseline.json         fail (exit 2) on any regression vs it:
      more parse failures / errors / warnings / skeletons /
      missing operationIds, fewer files with securitySchemes,
      aggregate typed% down >0.1pp, or any single file that was
      non-skeleton becoming skeleton, losing its securitySchemes,
      or gaining errors. Improvements never fail the ratchet.
    New files are reported, not failed (unless they add hard errors,
    which fail anyway); deleted files are reported.

Exit codes: 0 ok · 1 validation errors (or warnings under --strict) ·
2 ratchet regression · 3 usage / IO error (bad root, unreadable baseline).

Usage:
  python3 validate.py [--root DIR] [--format human|json]
                      [--json-out FILE] [--baseline FILE]
                      [--write-baseline FILE] [--strict] [--per-file]
Default root: asset/
Requires PyYAML (uses the C loader when available).
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    print("error: PyYAML is required (pip install pyyaml)", file=sys.stderr)
    sys.exit(3)

Loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)

FILENAME_RE = re.compile(r"^([a-z0-9][a-z0-9_]*)_(rest_openapi|ws_asyncapi)\.yaml$")
HTTP_METHODS = {"get", "put", "post", "delete", "options", "head", "patch", "trace"}
PRIMITIVES = {"string", "number", "integer", "boolean", "null"}
PLACEHOLDER_RE = re.compile(
    r"generic (object|schema|envelope)|schema not captured|not (fully )?typed|"
    r"vendor envelope|additionalProperties;|placeholder|TODO.*schema",
    re.IGNORECASE,
)
SCHEMA_CHILD_KEYS = (  # keys whose value is itself a schema
    "items", "not", "contains", "propertyNames", "if", "then", "else",
    "unevaluatedProperties", "unevaluatedItems", "additionalItems",
)
SCHEMA_MAP_KEYS = ("properties", "patternProperties", "dependentSchemas")
SCHEMA_LIST_KEYS = ("allOf", "anyOf", "oneOf", "prefixItems")


# ---------------------------------------------------------------- schema walk
def classify_schema(node) -> str:
    """'typed' | 'generic' for one schema node (shallow: children counted
    separately by the walker)."""
    if not isinstance(node, dict) or not node:
        return "generic"
    if "$ref" in node or "enum" in node or "const" in node:
        return "typed"
    if any(k in node for k in SCHEMA_LIST_KEYS + ("not",)):
        return "typed"
    props = node.get("properties")
    if isinstance(props, dict) and props:
        return "typed"
    if isinstance(node.get("patternProperties"), dict) and node["patternProperties"]:
        return "typed"
    addl = node.get("additionalProperties")
    if isinstance(addl, dict) and addl and classify_schema(addl) == "typed":
        return "typed"  # typed map, e.g. {type: object, additionalProperties: {type: string}}
    t = node.get("type")
    types = t if isinstance(t, list) else [t] if t is not None else []
    types = [x for x in types if isinstance(x, str)]
    if any(x in PRIMITIVES for x in types):
        return "typed"
    if "array" in types:
        return "typed" if isinstance(node.get("items"), (dict, bool)) and node.get("items") else "generic"
    if "object" in types:
        return "generic"  # free-form object: nothing modelled above
    if "items" in node or "properties" in node or isinstance(addl, dict):
        return "typed"  # structure present, `type:` merely omitted
    return "generic"  # description/title/example-only, or unrecognised


class SchemaStats:
    def __init__(self):
        self.nodes = 0
        self.typed = 0
        self.generic = 0
        self.generic_free_object = 0
        self.generic_empty = 0
        self.fields = 0
        self.fields_typed = 0
        self.fields_required = 0
        self.refs = 0
        self.enums = 0
        self.invalid_schema_nodes = 0
        self.invalid_type_values = 0

    def add(self, other: "SchemaStats"):
        for k, v in vars(other).items():
            setattr(self, k, getattr(self, k) + v)

    def as_dict(self):
        return dict(vars(self))


def walk_schema(node, stats: SchemaStats, generic_nodes: list, path: str):
    """Count one schema node and recurse into its sub-schemas only."""
    if isinstance(node, bool):  # additionalProperties: true/false — not a node
        return
    if not isinstance(node, dict):
        stats.nodes += 1
        stats.generic += 1
        stats.invalid_schema_nodes += 1
        generic_nodes.append((path, node))
        return
    t = node.get("type")
    for tv in (t if isinstance(t, list) else [t]):
        if tv is not None and tv not in PRIMITIVES | {"object", "array"}:
            stats.invalid_type_values += 1
    stats.nodes += 1
    cls = classify_schema(node)
    if cls == "typed":
        stats.typed += 1
    else:
        stats.generic += 1
        generic_nodes.append((path, node))
        if not node:
            stats.generic_empty += 1
        elif node.get("type") == "object" or "additionalProperties" in node:
            stats.generic_free_object += 1
    if "$ref" in node:
        stats.refs += 1
    if "enum" in node:
        stats.enums += 1
    required = node.get("required")
    required = set(required) if isinstance(required, list) else set()
    for map_key in SCHEMA_MAP_KEYS:
        sub = node.get(map_key)
        if isinstance(sub, dict):
            for name, child in sub.items():
                if map_key == "properties":
                    stats.fields += 1
                    if classify_schema(child) == "typed":
                        stats.fields_typed += 1
                    if name in required:
                        stats.fields_required += 1
                walk_schema(child, stats, generic_nodes, f"{path}.{map_key}.{name}")
    for key in SCHEMA_CHILD_KEYS:
        if key in node:
            walk_schema(node[key], stats, generic_nodes, f"{path}.{key}")
    if isinstance(node.get("additionalProperties"), dict):
        walk_schema(node["additionalProperties"], stats, generic_nodes,
                    f"{path}.additionalProperties")
    for key in SCHEMA_LIST_KEYS:
        sub = node.get(key)
        if isinstance(sub, list):
            for i, child in enumerate(sub):
                walk_schema(child, stats, generic_nodes, f"{path}.{key}[{i}]")


def collect_schemas(doc, stats: SchemaStats, generic_nodes: list):
    """Find schema positions anywhere outside example/default/enum values."""
    def rec(node, path):
        if isinstance(node, dict):
            for key, val in node.items():
                k = str(key)
                if k in ("example", "examples", "default", "enum", "const"):
                    continue  # values, not schemas — never descend
                if k in ("schema", "payload") and isinstance(val, (dict, bool)):
                    walk_schema(val, stats, generic_nodes, f"{path}.{k}")
                elif k == "schemas" and path.endswith("components") and isinstance(val, dict):
                    for name, child in val.items():
                        walk_schema(child, stats, generic_nodes,
                                    f"{path}.schemas.{name}")
                else:
                    rec(val, f"{path}.{k}")
        elif isinstance(node, list):
            for i, val in enumerate(node):
                rec(val, f"{path}[{i}]")
    rec(doc, "$")


# ------------------------------------------------------------------- helpers
def iter_refs(node):
    if isinstance(node, dict):
        for k, v in node.items():
            if k == "$ref" and isinstance(v, str):
                yield v
            elif k not in ("example", "examples", "default"):
                yield from iter_refs(v)
    elif isinstance(node, list):
        for v in node:
            yield from iter_refs(v)


def resolve_ref(doc, ref: str) -> bool:
    if not ref.startswith("#/"):
        return True  # external ref: out of scope for this checker
    cur = doc
    for part in ref[2:].split("/"):
        part = part.replace("~1", "/").replace("~0", "~")
        # URL-decode the common escapes AsyncAPI/OpenAPI generators emit
        part = part.replace("%20", " ").replace("%2F", "/")
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        elif isinstance(cur, list) and part.isdigit() and int(part) < len(cur):
            cur = cur[int(part)]
        else:
            return False
    return True


def placeholder_markers(doc) -> int:
    n = 0
    stack = [doc]
    while stack:
        node = stack.pop()
        if isinstance(node, dict):
            for k, v in node.items():
                if k in ("description", "summary", "title") and isinstance(v, str):
                    if PLACEHOLDER_RE.search(v):
                        n += 1
                elif k not in ("example", "examples", "default"):
                    stack.append(v)
        elif isinstance(node, list):
            stack.extend(node)
    return n


def pct(num, den):
    return round(100.0 * num / den, 2) if den else None


# ------------------------------------------------------------------ per file
def validate_file(path: Path) -> dict:
    name = path.name
    r = {
        "file": name, "kind": None, "venue": None,
        "errors": [], "warnings": [],
        "operations": 0, "operationId_present": 0, "operationId_missing": 0,
        "operationId_duplicate": 0,
        "channels": 0, "messages": 0, "messages_no_payload": 0,
        "security_schemes": 0, "has_security_schemes": False,
        "server_security_refs": 0, "has_servers": False,
        "spec_version": None, "placeholder_markers": 0,
    }
    m = FILENAME_RE.match(name)
    if not m:
        r["errors"].append("filename-convention: expected "
                           "{venue}_rest_openapi.yaml or {venue}_ws_asyncapi.yaml")
    else:
        r["venue"] = m.group(1)
        r["kind"] = "rest" if m.group(2) == "rest_openapi" else "ws"
    try:
        doc = yaml.load(path.read_text(encoding="utf-8", errors="replace"),
                        Loader=Loader)
    except Exception as e:  # yaml.YAMLError and friends
        r["errors"].append(f"yaml-parse: {str(e).splitlines()[0][:200]}")
        r.update(SchemaStats().as_dict())
        r.update(typed_pct=None, generic_pct=None, fields_typed_pct=None,
                 skeleton=False, hard_skeleton=False)
        return r
    if not isinstance(doc, dict):
        r["errors"].append("document is not a mapping")
        r.update(SchemaStats().as_dict())
        r.update(typed_pct=None, generic_pct=None, fields_typed_pct=None,
                 skeleton=False, hard_skeleton=False)
        return r

    # kind / version / info basics
    if r["kind"] == "rest" and "openapi" not in doc:
        r["errors"].append("kind-mismatch: *_rest_openapi.yaml without `openapi:`")
    if r["kind"] == "ws" and "asyncapi" not in doc:
        r["errors"].append("kind-mismatch: *_ws_asyncapi.yaml without `asyncapi:`")
    if "openapi" in doc:
        r["spec_version"] = f"openapi {doc['openapi']}"
        if not str(doc["openapi"]).startswith("3."):
            r["errors"].append(f"openapi version not 3.x: {doc['openapi']}")
        if r["kind"] is None:
            r["kind"] = "rest"
    if "asyncapi" in doc:
        r["spec_version"] = f"asyncapi {doc['asyncapi']}"
        if not re.match(r"^[23]\.", str(doc["asyncapi"])):
            r["errors"].append(f"asyncapi version not 2.x/3.x: {doc['asyncapi']}")
        elif str(doc["asyncapi"]).startswith("2."):
            r["warnings"].append(f"asyncapi 2.x (collection standard is 3.0.x): {doc['asyncapi']}")
        if r["kind"] is None:
            r["kind"] = "ws"
    info = doc.get("info")
    if not isinstance(info, dict) or not info.get("title") or not info.get("version"):
        r["errors"].append("info.title / info.version missing")

    servers = doc.get("servers")
    r["has_servers"] = bool(servers)
    if not servers:
        r["warnings"].append("no servers declared")
    if isinstance(servers, dict):  # AsyncAPI
        for srv in servers.values():
            if isinstance(srv, dict) and srv.get("security"):
                r["server_security_refs"] += 1

    components = doc.get("components") if isinstance(doc.get("components"), dict) else {}
    schemes = components.get("securitySchemes")
    if isinstance(schemes, dict):
        r["security_schemes"] = len(schemes)
    r["has_security_schemes"] = r["security_schemes"] > 0
    if not r["has_security_schemes"]:
        r["warnings"].append("no securitySchemes modelled")

    op_ids = []
    if r["kind"] == "rest":
        paths = doc.get("paths")
        if not isinstance(paths, dict) or not paths:
            r["errors"].append("paths missing or empty")
            paths = {}
        for pth, item in paths.items():
            if not isinstance(item, dict):
                continue
            for method, op in item.items():
                if str(method).lower() not in HTTP_METHODS or not isinstance(op, dict):
                    continue
                r["operations"] += 1
                if op.get("operationId"):
                    r["operationId_present"] += 1
                    op_ids.append(str(op["operationId"]))
                else:
                    r["operationId_missing"] += 1
                if not op.get("responses"):
                    r["errors"].append(f"operation {method.upper()} {pth} has no responses")
    elif r["kind"] == "ws":
        channels = doc.get("channels")
        if not isinstance(channels, dict) or not channels:
            r["errors"].append("channels missing or empty")
            channels = {}
        r["channels"] = len(channels)
        for ch in channels.values():
            if not isinstance(ch, dict):
                continue
            msgs = ch.get("messages")
            if isinstance(msgs, dict):
                for msg in msgs.values():
                    r["messages"] += 1
                    # AsyncAPI 3: inline message or $ref; 2.x: publish/subscribe
                    if isinstance(msg, dict) and "$ref" not in msg and "payload" not in msg:
                        r["messages_no_payload"] += 1
            for verb in ("publish", "subscribe"):  # AsyncAPI 2.x shape
                sub = ch.get(verb)
                if isinstance(sub, dict):
                    r["operations"] += 1
                    if sub.get("operationId"):
                        r["operationId_present"] += 1
                        op_ids.append(str(sub["operationId"]))
                    else:
                        r["operationId_missing"] += 1
        ops = doc.get("operations")
        if isinstance(ops, dict):
            for op_name, op in ops.items():
                r["operations"] += 1
                oid = op.get("operationId") if isinstance(op, dict) else None
                # AsyncAPI 3.x: the operations map key is the operation id;
                # an explicit operationId field is optional. Count the key.
                r["operationId_present"] += 1
                op_ids.append(str(oid or op_name))
        if r["channels"] and r["operations"] == 0:
            r["warnings"].append("channels declared but no operations")
        if r["messages_no_payload"]:
            r["warnings"].append(f"{r['messages_no_payload']} message(s) without payload")

    dup = [oid for oid, c in collections.Counter(op_ids).items() if c > 1]
    r["operationId_duplicate"] = len(dup)
    if dup:
        r["errors"].append(f"duplicate operationId(s): {', '.join(sorted(dup)[:5])}"
                           + (f" (+{len(dup) - 5} more)" if len(dup) > 5 else ""))
    if r["operationId_missing"]:
        r["warnings"].append(f"{r['operationId_missing']} operation(s) without operationId")

    unresolved = sorted({ref for ref in iter_refs(doc)
                         if ref.startswith("#/") and not resolve_ref(doc, ref)})
    if unresolved:
        r["errors"].append(f"{len(unresolved)} unresolved local $ref(s): "
                           + ", ".join(unresolved[:5]))

    stats = SchemaStats()
    generic_nodes: list = []
    collect_schemas(doc, stats, generic_nodes)
    if stats.invalid_schema_nodes:
        bad = [p for p, n in generic_nodes if not isinstance(n, dict)]
        r["errors"].append(
            f"{stats.invalid_schema_nodes} schema node(s) not a mapping "
            f"(tuple-form items? use prefixItems): " + ", ".join(bad[:3]))
    if stats.invalid_type_values:
        r["errors"].append(f"{stats.invalid_type_values} invalid schema "
                           f"`type:` value(s)")
    r.update(stats.as_dict())
    r["typed_pct"] = pct(stats.typed, stats.nodes)
    r["generic_pct"] = pct(stats.generic, stats.nodes)
    r["fields_typed_pct"] = pct(stats.fields_typed, stats.fields)
    r["skeleton"] = bool(stats.nodes and stats.generic / stats.nodes >= 0.5)
    r["hard_skeleton"] = bool(stats.nodes and stats.typed / stats.nodes < 0.25
                              and stats.fields == 0)
    r["placeholder_markers"] = placeholder_markers(doc)
    if r["skeleton"]:
        r["warnings"].append(
            f"generic skeleton: {r['generic_pct']}% of {stats.nodes} schema nodes "
            f"generic, {stats.fields} modelled fields")
    return r


# ------------------------------------------------------------------ aggregate
def aggregate(results: list[dict]) -> dict:
    tot = SchemaStats()
    for r in results:
        s = SchemaStats()
        for k in vars(s):
            setattr(s, k, r.get(k, 0))
        tot.add(s)
    rest = [r for r in results if r["kind"] == "rest"]
    ws = [r for r in results if r["kind"] == "ws"]
    agg = {
        "files": len(results), "rest_files": len(rest), "ws_files": len(ws),
        "parse_failures": sum(1 for r in results
                              if any(e.startswith("yaml-parse") for e in r["errors"])),
        "files_with_errors": sum(1 for r in results if r["errors"]),
        "files_with_warnings": sum(1 for r in results if r["warnings"]),
        "errors": sum(len(r["errors"]) for r in results),
        "warnings": sum(len(r["warnings"]) for r in results),
        "operations": sum(r["operations"] for r in results),
        "rest_operations": sum(r["operations"] for r in rest),
        "ws_operations": sum(r["operations"] for r in ws),
        "operationId_present": sum(r["operationId_present"] for r in results),
        "operationId_missing": sum(r["operationId_missing"] for r in results),
        "operationId_duplicate_files": sum(1 for r in results if r["operationId_duplicate"]),
        "channels": sum(r["channels"] for r in results),
        "messages": sum(r["messages"] for r in results),
        "messages_no_payload": sum(r["messages_no_payload"] for r in results),
        "files_with_securitySchemes": sum(1 for r in results if r["has_security_schemes"]),
        "rest_files_with_securitySchemes": sum(1 for r in rest if r["has_security_schemes"]),
        "ws_files_with_securitySchemes": sum(1 for r in ws if r["has_security_schemes"]),
        "security_schemes_total": sum(r["security_schemes"] for r in results),
        "ws_files_with_server_security": sum(1 for r in ws if r["server_security_refs"]),
        "files_without_servers": sum(1 for r in results if not r["has_servers"]),
        "skeleton_files": sum(1 for r in results if r["skeleton"]),
        "hard_skeleton_files": sum(1 for r in results if r["hard_skeleton"]),
        "rest_skeleton_files": sum(1 for r in rest if r["skeleton"]),
        "ws_skeleton_files": sum(1 for r in ws if r["skeleton"]),
        "files_zero_fields": sum(1 for r in results if r["fields"] == 0),
        "placeholder_markers": sum(r["placeholder_markers"] for r in results),
        **tot.as_dict(),
    }
    agg["operationId_present_pct"] = pct(agg["operationId_present"], agg["operations"])
    agg["securitySchemes_files_pct"] = pct(agg["files_with_securitySchemes"], agg["files"])
    agg["typed_pct"] = pct(tot.typed, tot.nodes)
    agg["generic_pct"] = pct(tot.generic, tot.nodes)
    agg["fields_typed_pct"] = pct(tot.fields_typed, tot.fields)
    agg["skeleton_files_pct"] = pct(agg["skeleton_files"], agg["files"])
    # per-kind typed% (aggregate nodes, not median-of-files)
    for label, subset in (("rest", rest), ("ws", ws)):
        n = sum(r["nodes"] for r in subset)
        agg[f"{label}_typed_pct"] = pct(sum(r["typed"] for r in subset), n)
        agg[f"{label}_schema_nodes"] = n
        agg[f"{label}_fields"] = sum(r["fields"] for r in subset)
    return agg


def baseline_of(results, agg) -> dict:
    return {
        "format": 1,
        "totals": {k: agg[k] for k in (
            "files", "parse_failures", "errors", "warnings", "operations",
            "operationId_missing", "files_with_securitySchemes",
            "skeleton_files", "hard_skeleton_files", "typed_pct",
            "fields_typed_pct", "nodes", "generic", "fields",
            "invalid_schema_nodes", "invalid_type_values")},
        "per_file": {r["file"]: {
            "errors": len(r["errors"]), "warnings": len(r["warnings"]),
            "skeleton": r["skeleton"], "hard_skeleton": r["hard_skeleton"],
            "typed_pct": r["typed_pct"], "generic": r["generic"],
            "fields": r["fields"],
            "operationId_missing": r["operationId_missing"],
            "has_security_schemes": r["has_security_schemes"],
        } for r in results},
    }


def ratchet(results, agg, baseline) -> list[str]:
    """Regression strings vs baseline; empty list = ratchet holds."""
    reg = []
    base_tot = baseline.get("totals", {})
    worse_if_up = ("parse_failures", "errors", "warnings", "operationId_missing",
                   "skeleton_files", "hard_skeleton_files", "generic")
    for k in worse_if_up:
        if k in base_tot and agg[k] > base_tot[k]:
            reg.append(f"{k}: {base_tot[k]} -> {agg[k]}")
    if "files_with_securitySchemes" in base_tot and \
            agg["files_with_securitySchemes"] < base_tot["files_with_securitySchemes"]:
        reg.append(f"files_with_securitySchemes: "
                   f"{base_tot['files_with_securitySchemes']} -> "
                   f"{agg['files_with_securitySchemes']}")
    if base_tot.get("typed_pct") is not None and agg["typed_pct"] is not None and \
            agg["typed_pct"] < base_tot["typed_pct"] - 0.1:
        reg.append(f"typed_pct: {base_tot['typed_pct']} -> {agg['typed_pct']}")
    base_files = baseline.get("per_file", {})
    for r in results:
        b = base_files.get(r["file"])
        if b is None:
            continue  # new file: reported by caller, hard errors already fail
        if len(r["errors"]) > b["errors"]:
            reg.append(f"{r['file']}: errors {b['errors']} -> {len(r['errors'])}")
        if r["skeleton"] and not b["skeleton"]:
            reg.append(f"{r['file']}: became generic skeleton "
                       f"(typed {b['typed_pct']}% -> {r['typed_pct']}%)")
        if b["has_security_schemes"] and not r["has_security_schemes"]:
            reg.append(f"{r['file']}: lost securitySchemes")
        if r["operationId_missing"] > b["operationId_missing"]:
            reg.append(f"{r['file']}: operationId_missing "
                       f"{b['operationId_missing']} -> {r['operationId_missing']}")
    return reg


# ----------------------------------------------------------------------- main
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default="asset",
        help="directory of asset YAML (default: %(default)s)")
    ap.add_argument("--format", choices=("human", "json"), default="human")
    ap.add_argument("--json-out", help="also write full JSON summary to this file")
    ap.add_argument("--baseline", help="ratchet baseline JSON to compare against")
    ap.add_argument("--write-baseline", help="write current state as baseline JSON")
    ap.add_argument("--strict", action="store_true",
                    help="warnings also fail (exit 1)")
    ap.add_argument("--per-file", action="store_true",
                    help="human format: list every file with errors/warnings")
    args = ap.parse_args(argv)

    root = Path(args.root).expanduser()
    if not root.is_dir():
        print(f"error: root is not a directory: {root}", file=sys.stderr)
        return 3
    files = sorted(root.glob("*.yaml")) + sorted(root.glob("*.yml"))
    if not files:
        print(f"error: no YAML files under {root}", file=sys.stderr)
        return 3

    results = [validate_file(p) for p in files]
    agg = aggregate(results)
    summary = {"root": str(root), "totals": agg, "files": results}

    regressions: list[str] = []
    if args.baseline:
        try:
            baseline = json.loads(Path(args.baseline).read_text())
        except Exception as e:
            print(f"error: cannot read baseline {args.baseline}: {e}", file=sys.stderr)
            return 3
        regressions = ratchet(results, agg, baseline)
        summary["ratchet"] = {
            "baseline": args.baseline, "regressions": regressions,
            "new_files": sorted(set(r["file"] for r in results)
                                - set(baseline.get("per_file", {}))),
            "deleted_files": sorted(set(baseline.get("per_file", {}))
                                    - set(r["file"] for r in results)),
        }
    if args.write_baseline:
        Path(args.write_baseline).write_text(
            json.dumps(baseline_of(results, agg), indent=1, sort_keys=True) + "\n")

    if args.json_out:
        Path(args.json_out).write_text(json.dumps(summary, indent=1) + "\n")

    if args.format == "json":
        print(json.dumps(summary, indent=1))
    else:
        t = agg
        print(f"root: {root}")
        print(f"files {t['files']} (rest {t['rest_files']} / ws {t['ws_files']}) · "
              f"parse failures {t['parse_failures']} · "
              f"errors {t['errors']} in {t['files_with_errors']} files · "
              f"warnings {t['warnings']} in {t['files_with_warnings']} files")
        print(f"operations {t['operations']} (rest {t['rest_operations']} / "
              f"ws {t['ws_operations']}) · operationId present "
              f"{t['operationId_present']}/{t['operations']} "
              f"({t['operationId_present_pct']}%), missing {t['operationId_missing']}, "
              f"duplicate-id files {t['operationId_duplicate_files']}")
        print(f"channels {t['channels']} · messages {t['messages']} "
              f"(no payload {t['messages_no_payload']})")
        print(f"securitySchemes: {t['files_with_securitySchemes']}/{t['files']} files "
              f"({t['securitySchemes_files_pct']}%; rest "
              f"{t['rest_files_with_securitySchemes']}/{t['rest_files']}, ws "
              f"{t['ws_files_with_securitySchemes']}/{t['ws_files']}), "
              f"{t['security_schemes_total']} schemes total")
        print(f"schema nodes {t['nodes']} · typed {t['typed']} ({t['typed_pct']}%; "
              f"rest {t['rest_typed_pct']}%, ws {t['ws_typed_pct']}%) · "
              f"generic {t['generic']} ({t['generic_pct']}%, free-object "
              f"{t['generic_free_object']}, empty {t['generic_empty']})")
        print(f"modelled fields {t['fields']} · typed fields {t['fields_typed']} "
              f"({t['fields_typed_pct']}%) · required {t['fields_required']} · "
              f"files with 0 fields {t['files_zero_fields']}")
        print(f"skeleton files {t['skeleton_files']}/{t['files']} "
              f"({t['skeleton_files_pct']}%; rest {t['rest_skeleton_files']}, "
              f"ws {t['ws_skeleton_files']}) · hard skeleton "
              f"{t['hard_skeleton_files']} · placeholder markers "
              f"{t['placeholder_markers']}")
        if args.per_file or t["errors"]:
            for r in results:
                if r["errors"] or (args.per_file and r["warnings"]):
                    for e in r["errors"]:
                        print(f"  ERROR {r['file']}: {e}")
                    if args.per_file:
                        for w in r["warnings"]:
                            print(f"  warn  {r['file']}: {w}")
        if regressions:
            print(f"RATCHET REGRESSIONS ({len(regressions)}):")
            for line in regressions:
                print(f"  {line}")
        elif args.baseline:
            print("ratchet: no regressions vs baseline")

    if regressions:
        return 2
    if agg["errors"] or (args.strict and agg["warnings"]):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
