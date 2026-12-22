#!/usr/bin/env python3
"""Evidence-based auth fixer for exchange-collection asset YAML (391 files).

Design rules (Mister Sho approved "fix all", 2026-12-23):
  * NEVER invent a credential, header name, URL or scheme.  A scheme is only
    created from evidence inside the same spec file:
      tier 1  structured parameters (header/query params on operations)
      tier 2  explicit header names / Bearer / Basic / JWT in info prose
              (incl. slash shorthand such as ACCESS-KEY/SIGN/TIMESTAMP,
              expanded to ACCESS-SIGN / ACCESS-TIMESTAMP and flagged)
      tier 3  mechanism-only prose (HMAC / wallet / session / body signing
              with no transport name) -> NO scheme is faked; the mechanism
              is recorded as info.x-signing and listed as unresolved.
  * OpenAPI schemes are apiKey/http only (spec-legal).  Signing detail lives
    in the scheme description + x-signing extension on the primary scheme.
  * AsyncAPI schemes use AsyncAPI types: httpApiKey (handshake header/query),
    http bearer, or userPassword for in-band login/auth messages, subscribe
    tokens and listenKey-in-path (the convention already used by the okx /
    bybit / htx assets in this collection).
  * Public operations get `security: []` ONLY on clear evidence (explicit
    public/unauthenticated wording, /public/ path, Public tag, or file prose
    "public ... unauthenticated" + a market-data GET with no auth evidence).
  * Private operations get the file's scheme set (AND) only on clear evidence
    (auth params, /private/ path, Private/Account/... tag, explicit
    signed/authenticated wording, or account/order/wallet semantics in a
    file that has an auth scheme).  Existing non-empty security is never
    touched; existing `security: []` is flipped only on tier-1/2 private
    evidence (auth params or /private/ + private tag) and reported.
  * AsyncAPI server security is assigned only to clearly private/trade/user
    servers (or every server when prose says auth is required on connect
    for all).  Mixed public+private servers are left unassigned: assigning
    would falsely imply handshake auth for public channels.
  * Idempotent: existing schemes / operation security / server security /
    x-signing are detected and skipped; a second --apply run is a no-op.
  * Format-preserving: edits are targeted text insertions (no YAML
    re-dump), so comments, ordering and formatting survive.  After a text
    edit the file is re-parsed and semantically compared with the simulated
    document; on any mismatch the file is NOT written.

Usage:
  fix_auth.py [--root DIR] [--dry-run] [--json OUT] [--only SUBSTR]
  fix_auth.py --apply [--root DIR] [--json OUT] [--only SUBSTR]

Default root: ~/workspace/exchange-collection-collector/asset
Default mode: dry-run (writes nothing).
Requires PyYAML (CSafeLoader used when available; safe loading only).
"""
from __future__ import annotations

import argparse
import collections
import copy
import json
import pathlib
import re
import sys

import yaml

Loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
HTTP_METHODS = ("get", "put", "post", "delete", "patch", "head", "options", "trace")

# --------------------------------------------------------------------------
# small helpers
# --------------------------------------------------------------------------

def load_doc(text: str):
    return yaml.load(text, Loader=Loader)


def info_desc(doc) -> str:
    info = doc.get("info") or {}
    return info.get("description") or "" if isinstance(info, dict) else ""


def schemes_of(doc) -> dict:
    comp = doc.get("components") or {}
    if not isinstance(comp, dict):
        return {}
    sch = comp.get("securitySchemes") or {}
    return sch if isinstance(sch, dict) else {}


URL_RE = re.compile(r"https?://\S+|wss?://\S+")
MD_LINK_RE = re.compile(r"\[([^\]]*)\]\([^)]*\)")


def clean_prose(text: str) -> str:
    """Strip URLs / markdown link targets so slugs are not read as headers."""
    text = MD_LINK_RE.sub(r"\1", text or "")
    text = URL_RE.sub(" ", text)
    return text


def auth_sentences(text: str) -> list[str]:
    text = clean_prose(text)
    parts = re.split(r"(?<=[.;])\s+|\n+", text)
    out = []
    for s in parts:
        s = s.strip(" -*|`")
        if s and re.search(
            r"\b(auth|api[-_ ]?key|hmac|sign|bearer|jwt|oauth|private|public|"
            r"unauthenticated|passphrase|secret|session|token|listenkey|wallet|"
            r"eip[- ]?712|basic)\b", s, re.I):
            out.append(s)
    return out


NEGATED_RE = re.compile(
    r"\b(no|not|never|without|none|keyless|anonymous|unauthenticated|"
    r"retired|deprecated|excluded|not modelled|not modeled|separate protocol|"
    r"does not|do not|need no|needs no|no auth)\b", re.I)


def is_negated(sentence: str) -> bool:
    return bool(NEGATED_RE.search(sentence))


ALGO_PATTERNS = [
    (r"HMAC[-_ ]?SHA[-_ ]?512", "HMAC-SHA512"),
    (r"HMAC[-_ ]?SHA[-_ ]?384", "HMAC-SHA384"),
    (r"HMAC[-_ ]?SHA[-_ ]?256", "HMAC-SHA256"),
    (r"HMAC[-_ ]?SHA[-_ ]?1\b", "HMAC-SHA1"),
    (r"\bHMAC\b", "HMAC"),
    (r"Ed25519", "Ed25519"),
    (r"ECDSA|secp256k1", "ECDSA"),
    (r"EIP[- ]?712", "EIP-712"),
    (r"EIP[- ]?191", "EIP-191"),
    (r"\bRSA\b", "RSA"),
    (r"SHA[-_ ]?512", "SHA512"),
    (r"SHA[-_ ]?384", "SHA384"),
    (r"SHA[-_ ]?256", "SHA256"),
    (r"double SHA256", "double-SHA256"),
    (r"\bMD5\b", "MD5"),
    (r"SLH-DSA", "SLH-DSA"),
    (r"\bJWT\b", "JWT"),
    (r"SIWE", "SIWE"),
]


def algorithms_in(text: str) -> list[str]:
    found = []
    for pat, name in ALGO_PATTERNS:
        if re.search(pat, text, re.I) and name not in found:
            # suppress bare SHA256 when HMAC-SHA256 already captured, etc.
            if name.startswith("SHA") and any(a.endswith(name) for a in found):
                continue
            if name == "HMAC" and any(a.startswith("HMAC-") for a in found):
                continue
            found.append(name)
    return found


# --------------------------------------------------------------------------
# header-name evidence extraction
# --------------------------------------------------------------------------

AUTH_SUFFIX = (
    r"(?:APIKEY|API-KEY|ACCESSKEY|ACCESS-KEY|KEY|SIGN|SIGNATURE|TIMESTAMP|"
    r"PASSPHRASE|NONCE|TOKEN|SECRET|AUTH|PAYLOAD|USER|CLIENTID|CLIENT-ID|"
    r"ACCOUNT|ACCOUNT-ID|ALGORITHM|WINDOW|EXPIRES|RECV-WINDOW|KEY-VERSION|"
    r"CONTENT-SHA256|APPKEY|PUBLIC-KEY|PRIVATE-KEY)")
HEADER_TOKEN_RE = re.compile(
    r"\b(?:[A-Za-z0-9][A-Za-z0-9]*-){1,6}" + AUTH_SUFFIX + r"\b", re.I)
# single / known header names mentioned as headers
KNOWN_HEADERS = [
    "Authorization", "ApiKey", "APIKey", "x-apikey", "0x-api-key",
    "validate-appkey", "xt-validate-appkey", "api_key", "appkey",
]
EXCLUDE_HEADER_RE = re.compile(
    r"(idempotency|request-id|trace|content-type|content-length|locale|"
    r"prefer|if-none-match|last-event|user-agent|sub-account|on-behalf|"
    r"listen-key|profile-id|broker|tenant|region|applang|service-id|"
    r"authentication-and-signature|public-key$)", re.I)
OPTIONAL_RE = re.compile(r"\boptional\b|\(\+|\+optional", re.I)


def _expand_slash_list(seq: str) -> list[tuple[str, bool]]:
    """Expand 'ACCESS-KEY/SIGN/TIMESTAMP' -> ACCESS-KEY, ACCESS-SIGN, ...

    Returns (name, was_expanded).  Expansion only when the first token is
    upper-case style and ends in KEY/APIKEY/API-KEY, or every following
    token is a bare auth word and the first token has a clear prefix.
    Lower-case lists such as 'api-key/nonce/timestamp/sign' are literal.
    """
    parts = [p.strip("`'\"()[]{}<>.,;:") for p in seq.split("/")]
    parts = [p for p in parts if p]
    if not parts:
        return []
    first = parts[0]
    out: list[tuple[str, bool]] = [(first, False)]
    upper_style = first.upper() == first and "-" in first
    segs = first.split("-")
    prefix = None
    if upper_style and len(segs) >= 2 and segs[-1].upper() in (
            "KEY", "APIKEY", "SIGN", "SIGNATURE", "TIMESTAMP", "NONCE",
            "PASSPHRASE", "TOKEN", "SECRET", "AUTH", "PAYLOAD", "ID"):
        # ACCESS-KEY -> ACCESS ; CB-ACCESS-KEY -> CB-ACCESS ;
        # X-BITOPRO-APIKEY -> X-BITOPRO ; X-AGGR-KEY -> X-AGGR
        prefix = "-".join(segs[:-1])  # KC-API-KEY/SIGN -> KC-API-SIGN
    for p in parts[1:]:
        if "-" in p or "_" in p:
            out.append((p, False))
        elif prefix and re.fullmatch(AUTH_SUFFIX, p, re.I):
            out.append((f"{prefix}-{p}", True))
        elif re.fullmatch(AUTH_SUFFIX, p, re.I) or p.lower() in (
                "sign", "signature", "timestamp", "nonce", "passphrase",
                "token", "key", "secret", "payload", "validity", "expires",
                "window", "recvwindow", "clientid", "user", "account"):
            out.append((p, False))
        # else: not an auth word (path segment etc.) -> ignore
    return out


def _is_optional(sent: str, name: str) -> bool:
    idx = sent.lower().find(name.lower())
    if idx < 0:
        # expanded name may not appear literally; check its last segment
        idx = sent.lower().find(name.rsplit("-", 1)[-1].lower())
    if idx < 0:
        return False
    before = sent[:idx]
    return bool(re.search(r"\(\+[^)]*$|\boptional\b[^.;]*$", before, re.I))


def headers_from_prose(text: str) -> list[dict]:
    """Explicit auth header names in prose. Each: {name, expanded, optional}"""
    found: dict[str, dict] = {}
    for sent in auth_sentences(text):
        if is_negated(sent):
            continue
        # slash lists first (they contain the shorthand)
        for m in re.finditer(r"[A-Za-z0-9][A-Za-z0-9\-_]*(?:/[A-Za-z0-9][A-Za-z0-9\-_]*)+", sent):
            seq = m.group(0)
            first = seq.split("/")[0]
            # first token must itself be an auth header name; this rejects
            # 'api key/secret', 'client-credentials/authorization-code',
            # 'public/private', path fragments, etc.
            if not re.search(r"(key|sign|auth|token|passphrase|nonce|timestamp|payload|appkey)", first, re.I):
                continue
            if "-" not in first and "_" not in first:
                continue  # bare key/secret/sign lists are not header names
            for name, expanded in _expand_slash_list(seq):
                if name.lower() in ("key", "secret", "sign", "signature",
                                    "timestamp", "nonce", "token", "validity"):
                    # bare words only when the list head is a real header
                    # name (api-key/nonce/timestamp/sign); still record
                    # sign/signature/timestamp/nonce, never key/secret
                    if name.lower() in ("key", "secret", "validity"):
                        continue
                _add_header(found, name, expanded, _is_optional(sent, name))
        # plus lists: 'api-key+signature', 'X-API-KEY+SIGNATURE' (delta style)
        for m in re.finditer(r"([A-Za-z0-9][A-Za-z0-9\-_]*)(?:\+([A-Za-z][A-Za-z0-9\-_]*))+", sent):
            head = m.group(1)
            if "-" in head and re.search(r"(key|auth)", head, re.I):
                for word in m.group(0).split("+")[1:]:
                    if word.lower() in ("signature", "sign", "timestamp", "nonce"):
                        _add_header(found, word, False, _is_optional(sent, word))
        for m in HEADER_TOKEN_RE.finditer(sent):
            name = m.group(0)
            # extend truncated matches: APCA-API-KEY-ID, Novig-Key-Id
            tail = sent[m.end():m.end() + 24]
            ext = re.match(r"-([A-Za-z0-9]+)", tail)
            if ext and ext.group(1).upper() in ("ID", "VERSION"):
                name = name + "-" + ext.group(1)
            elif ext:
                continue  # match is a prefix of a longer non-auth token
            if re.match(r"(rest|ws|virtual|quote|bare|client|third|content)-", name, re.I):
                continue
            # bare api-key/x-api-key only in explicit auth/header context
            if name.lower() in ("api-key", "x-api-key", "api_key") and not re.search(
                    r"auth|header", sent, re.I):
                continue
            if name.lower() in ("x-client-id", "client-id"):
                continue  # client identifier, not a credential
            # alternative header after 'or' is not an AND requirement
            if re.search(r"\bor\s+$", sent[:m.start()], re.I):
                continue
            _add_header(found, name, False, _is_optional(sent, name))
        for known in KNOWN_HEADERS:
            if re.search(r"(?<![A-Za-z0-9\-])" + re.escape(known) + r"(?![A-Za-z0-9\-])", sent):
                if known in ("api_key", "appkey") and not re.search(
                        re.escape(known) + r"\s+header|header\s+" + re.escape(known), sent, re.I):
                    continue
                _add_header(found, known, False, _is_optional(sent, known))
        # "Key/Sign headers" style
        if re.search(r"\bKey/Sign headers\b", sent):
            _add_header(found, "Key", False, False)
            _add_header(found, "Sign", False, False)
        if re.search(r"\bheaders?\s+Date\b.*\bApiKey\b", sent, re.I):
            _add_header(found, "Date", False, False)
    # optional headers are not AND requirements; drop them
    return [h for h in found.values() if not h["optional"]]


def _add_header(found: dict, name: str, expanded: bool, optional: bool):
    name = name.strip("`'\"()[]{}<>.,;:")
    if not name or len(name) > 64:
        return
    if EXCLUDE_HEADER_RE.search(name):
        return
    if name.lower() in ("api-key",) and expanded:
        return
    key = name.lower()
    if key in found:
        found[key]["expanded"] = found[key]["expanded"] and expanded
        found[key]["optional"] = found[key]["optional"] and optional
    else:
        found[key] = {"name": name, "expanded": expanded, "optional": optional}


AUTH_PARAM_RE = re.compile(
    r"(api[-_]?key|apikey|signature|sign|auth|token|passphrase|secret|"
    r"access[-_]?key|public[-_]?key|private[-_]?key|appkey|[-_]key$|"
    r"account[-_]?id$|signedat|sender$|intent$)", re.I)
NON_AUTH_PARAM_RE = re.compile(
    r"(idempotency|if-none-match|locale|content-|request-id|trace|prefer|"
    r"tenant|region|applang|service-id|last-event|user-agent|broker|"
    r"page|token_id|tokenid|tokenaddress|fromtoken|totoken|exposuretoken|"
    r"countertoken|proof_token|refresh_token|invalidate_token|"
    r"start|end|since|until|funding|between)", re.I)


def structured_auth_params(doc) -> tuple[dict, dict]:
    """Return (header_params, query_params): name -> {count, required, ops}"""
    headers: dict[str, dict] = {}
    queries: dict[str, dict] = {}
    paths = doc.get("paths") or {}
    if not isinstance(paths, dict):
        return headers, queries
    for path, item in paths.items():
        if not isinstance(item, dict):
            continue
        item_params = item.get("parameters") or []
        for method, op in item.items():
            if method.lower() not in HTTP_METHODS or not isinstance(op, dict):
                continue
            for p in list(op.get("parameters") or []) + list(item_params):
                if not isinstance(p, dict):
                    continue
                name, where = p.get("name"), p.get("in")
                if not name or where not in ("header", "query"):
                    continue
                if NON_AUTH_PARAM_RE.search(str(name)):
                    continue
                is_auth = bool(AUTH_PARAM_RE.search(str(name))) or str(name).lower() in (
                    "authorization", "timestamp", "nonce", "x-timestamp",
                    "x-signature", "signature", "sign")
                if not is_auth:
                    continue
                bucket = headers if where == "header" else queries
                e = bucket.setdefault(str(name), {"count": 0, "required": 0, "ops": []})
                e["count"] += 1
                if p.get("required"):
                    e["required"] += 1
                e["ops"].append((path, method.lower()))
    return headers, queries


# --------------------------------------------------------------------------
# operation classification
# --------------------------------------------------------------------------

PUBLIC_PATH_RE = re.compile(r"(^|/)(public|pubapi|market|md)(/|$)", re.I)
PRIVATE_PATH_RE = re.compile(r"(^|/)(private|user|account|wallet|trade|order|auth)(/|$)", re.I)
MARKET_WORDS_RE = re.compile(
    r"\b(ticker|order ?book|depth|klines?|candles?|trades?|symbols?|"
    r"instruments?|exchange ?info|ping|server ?time|status|markets?|"
    r"funding ?rate|open ?interest|liquidations?|aggtrades?|book ?ticker|"
    r"price|prices|stats|pairs|assets|chains?|announcements?)\b", re.I)
PRIVATE_WORDS_RE = re.compile(
    r"\b(accounts?|balances?|wallets?|positions?|orders?|withdraw\w*|"
    r"deposits?|transfers?|sub[- ]?accounts?|users?|private|authenticated|"
    r"signed|margin|leverage|api[- ]?key|session|login|logout|profile|"
    r"funds?|equity|pnl|fills?|executions?|convert|loans?|earn|staking|"
    r"rewards?|contacts?|holdings?|portfolio|ledgers?|invoices?)\b", re.I)
EXPLICIT_PUBLIC_RE = re.compile(
    r"\b(public|unauthenticated|no auth|without auth|unsigned|"
    r"does not require auth|no api key|keyless|anonymous)\b", re.I)
EXPLICIT_PRIVATE_RE = re.compile(
    r"\b(private|authenticated|requires? auth|auth required|signed|"
    r"signature required|login required)\b", re.I)


def file_public_prose(desc: str) -> bool:
    return bool(re.search(
        r"public[^.]{0,60}(unauthenticated|no auth|need none|needs no|"
        r"without auth|no api key)|unauthenticated|public endpoints? need none|"
        r"public reads|public market|keyless|anonymous reads|reads public|"
        r"no auth documented|public,? no api key", desc, re.I))


def file_all_auth_prose(desc: str) -> bool:
    return bool(re.search(
        r"auth on ALL requests|all requests require|every request|"
        r"all endpoints require|auth(?:entication)? required for all", desc, re.I))


def classify_op(path: str, method: str, op: dict, item: dict,
                has_auth_param: bool, file_public: bool) -> tuple[str, str]:
    """Return (public|private|unknown, reason). Conservative."""
    tags = " ".join(str(t) for t in (op.get("tags") or []))
    summary = str(op.get("summary") or "")
    desc = str(op.get("description") or "")[:1500]
    blob = f"{path} {tags} {summary}"
    if has_auth_param:
        return "private", "auth-param"
    if re.search(r"/private(/|$)", path, re.I) or re.search(
            r"\bprivate\b", tags, re.I):
        return "private", "private-path-or-tag"
    if re.search(r"rest-public", path, re.I):
        return "public", "public-path-or-tag"
    if re.search(r"^/rest(/|$)", path, re.I):
        return "private", "private-path-or-tag"
    if EXPLICIT_PRIVATE_RE.search(desc) and not EXPLICIT_PUBLIC_RE.search(desc):
        return "private", "explicit-private-prose"
    if re.search(r"/public(/|$)", path, re.I) or re.search(
            r"^\s*public\b", tags, re.I) or re.search(r"\bpublic (data|endpoints?)\b", tags, re.I):
        return "public", "public-path-or-tag"
    if EXPLICIT_PUBLIC_RE.search(desc) and not EXPLICIT_PRIVATE_RE.search(desc):
        return "public", "explicit-public-prose"
    if re.search(r"\bpublic\b", summary, re.I) and not PRIVATE_WORDS_RE.search(summary):
        return "public", "public-summary"
    if method == "get" and re.search(
            r"(order ?book|depth|ticker|klines?|candles?|aggtrades?|"
            r"exchange ?info|book ?ticker|avg ?price|/ping\b|/time\b|"
            r"server ?time|markets? list|symbols? list)", blob, re.I) \
            and not re.search(r"\b(private|account|user|wallet|balance)\b", blob, re.I):
        return "public", "market-data-get"
    private_semantics = bool(PRIVATE_WORDS_RE.search(blob)) and not re.search(
        r"\b(public|market)\b", tags, re.I)
    if private_semantics and method != "get":
        return "private", "private-semantics-mutating"
    if private_semantics and re.search(
            r"\b(accounts?|balances?|wallets?|positions?|users?|private|"
            r"sub[- ]?accounts?|funds?|equity|profile|session|holdings?|"
            r"portfolio|contacts?|orders?|ledgers?)\b", blob, re.I):
        return "private", "private-semantics-read"
    if file_public and method == "get" and MARKET_WORDS_RE.search(blob) \
            and not PRIVATE_WORDS_RE.search(blob):
        return "public", "file-public-prose+market-get"
    if method == "get" and re.search(
            r"\b(market|public)\b", tags, re.I) and MARKET_WORDS_RE.search(blob) \
            and not PRIVATE_WORDS_RE.search(blob):
        return "public", "market-tag+market-get"
    return "unknown", "insufficient-evidence"


# --------------------------------------------------------------------------
# scheme construction
# --------------------------------------------------------------------------

def scheme_key_for_header(name: str) -> str:
    if name.lower() == "authorization":
        return "AuthorizationAuth"
    key = re.sub(r"[^A-Za-z0-9.\-_]", "-", name)
    return key


def signing_extension(desc: str, transport: str, headers: list[str],
                      extra: dict | None = None) -> dict:
    ext = {"transport": transport}
    algos = algorithms_in(desc)
    if algos:
        ext["algorithms"] = algos
    if headers:
        ext["headers"] = headers
    if extra:
        ext.update(extra)
    ext["evidence"] = "info.description / operation parameters in this spec"
    ext["note"] = ("Signing is not expressible in OpenAPI/AsyncAPI security "
                   "schemes; implement per venue docs. Verify before trading.")
    return ext


def bearer_evidence(desc: str) -> bool:
    for s in auth_sentences(desc):
        if re.search(r"\bbearer\b", s, re.I) and not is_negated(s):
            return True
    return False


def basic_evidence(desc: str) -> bool:
    return bool(re.search(r"\bbasic auth\b", desc, re.I))


def jwt_evidence(desc: str) -> bool:
    return bool(re.search(r"\bjwt\b", desc, re.I))


def mechanism_only(desc: str) -> str | None:
    """Auth mechanism with no transport name -> x-signing only, no scheme."""
    low = desc.lower()
    if re.search(r"no api key, no signature, no auth|no auth header", low):
        return None
    if re.search(r"no api keys?|no api key/hmac|keyless|no key\b|anonymous|"
                 r"public reads|reads public|no auth", low) and re.search(
            r"eip[- ]?712|wallet|signed in body|signatures? in body|"
            r"hl api wallet|api wallet signing", low):
        return "wallet-body-signing"
    if re.search(r"eip[- ]?712|wallet sign|api wallet|signed actions|"
                 r"signed in body|signature field", low):
        return "wallet-body-signing"
    if re.search(r"\b(hmac|signature|signing|signed|api[-_ ]?key|secret)\b", low):
        return "signed-no-transport-name"
    if re.search(r"\b(session token|ssoid|username/password|session auth)\b", low):
        return "session"
    if re.search(r"\boauth", low):
        return "oauth-no-urls"
    if re.search(r"x402", low):
        return "x402-payment"
    return None


def resolve_dangling(name: str, existing: dict, path: str, tags: str):
    """Map a dangling security name to an existing scheme, or None.

    Evidence: scheme key suffix (spot_api for 'api', mainV4_ApiKeyAuth for
    'ApiKeyAuth'), scheme header name equality (cookie/limitless_session),
    product prefix appearing in the path, or identical header transport
    across candidates (whitebit X-TXC-APIKEY variants -> mainV4 default).
    """
    if name in existing:
        return name
    cands = []
    for key, sch in existing.items():
        if key.lower().endswith(("_" + name.lower(), "-" + name.lower())):
            cands.append(key)
        elif isinstance(sch, dict) and str(sch.get("name", "")).lower() == name.lower():
            cands.append(key)
    if not cands:
        return None
    if len(cands) == 1:
        return cands[0]
    blob = f"{path} {tags}".lower()
    prefixed = [c for c in cands
                if c.rsplit("_", 1)[0].lower().replace("v4", "") in blob
                or c.split("_")[0].lower() in blob]
    if len(prefixed) == 1:
        return prefixed[0]
    transports = {(existing[c].get("type"), existing[c].get("in"),
                   existing[c].get("name")) for c in cands
                  if isinstance(existing[c], dict)}
    if len(transports) == 1:
        for pref in ("main", "spot", "trade"):
            for c in cands:
                if c.lower().startswith(pref):
                    return c
        return sorted(cands)[0]
    return None


def resolve_requirement(req, existing: dict, path: str, tags: str):
    if not req:
        return req
    out = []
    for entry in req:
        if not isinstance(entry, dict):
            out.append(entry)
            continue
        new_entry = {}
        for k, v in entry.items():
            resolved = resolve_dangling(k, existing, path, tags)
            if resolved is None:
                return None
            new_entry[resolved] = v
        out.append(new_entry)
    return out


def plan_openapi(fname: str, doc: dict) -> dict:
    desc = info_desc(doc)
    existing = schemes_of(doc)
    plan = {"file": fname, "kind": "openapi", "add_schemes": {},
            "op_security": {}, "flip_empty": [], "global_security": None,
            "info_x_signing": None, "unresolved": [], "notes": []}
    headers_param, queries_param = structured_auth_params(doc)

    # --- collect header evidence -------------------------------------------
    prose_headers = headers_from_prose(desc)
    # op descriptions may name headers the info prose omits (bounded scan)
    op_prose = []
    for item in (doc.get("paths") or {}).values():
        if isinstance(item, dict):
            for m, op in item.items():
                if m.lower() in HTTP_METHODS and isinstance(op, dict) and op.get("description"):
                    op_prose.append(str(op["description"])[:800])
    if op_prose and not existing:
        seen = {h["name"].lower() for h in prose_headers}
        for h in headers_from_prose("\n".join(op_prose)):
            if h["name"].lower() not in seen:
                h["from_op_prose"] = True
                prose_headers.append(h)

    covered_names = set()
    for s in existing.values():
        if isinstance(s, dict) and s.get("name"):
            covered_names.add(str(s["name"]).lower())
    has_bearer_scheme = any(isinstance(s, dict) and s.get("type") == "http"
                            and str(s.get("scheme", "")).lower() == "bearer"
                            for s in existing.values())
    has_basic_scheme = any(isinstance(s, dict) and s.get("type") == "http"
                           and str(s.get("scheme", "")).lower() == "basic"
                           for s in existing.values())

    new_header_schemes: list[str] = []
    header_names_for_signing: list[str] = []

    def add_header_scheme(name: str, where: str, expanded=False, optional=False):
        if name.lower() in covered_names:
            return None
        key = scheme_key_for_header(name) if where == "header" else \
            re.sub(r"[^A-Za-z0-9.\-_]", "-", name) + "Query"
        if key in existing or key in plan["add_schemes"]:
            return key
        plan["add_schemes"][key] = {
            "type": "apiKey", "in": where, "name": name,
            "description": (
                f"{'Optional ' if optional else ''}Auth {where} evidenced in "
                f"this spec{' (slash-shorthand expansion, verify exact name)' if expanded else ''}. "
                "Signing detail: see x-signing on the primary scheme / info."),
        }
        covered_names.add(name.lower())
        new_header_schemes.append(key)
        header_names_for_signing.append(name)
        return key

    want_bearer = bearer_evidence(desc) or (
        jwt_evidence(desc) and re.search(r"authorization", desc, re.I))
    # structured params first (tier 1).  In files that already model schemes,
    # only a widely-used uncovered header (>=10 ops) is added, and it is
    # assigned only to ops carrying it (see op loop) -- never ANDed into
    # the modal requirement for every private op.
    structured_new: dict[str, str] = {}  # header name -> scheme key
    for name, e in sorted(headers_param.items()):
        if name.lower() in ("timestamp", "nonce"):
            continue  # not credentials; recorded in x-signing only
        if name.lower() == "authorization" and (want_bearer or existing):
            continue
        if e["count"] < 2:
            continue  # one-off login-endpoint header, not a scheme
        if existing and e["count"] < 10:
            continue
        if name.lower() == "signature" and queries_param.get("signature", {}).get("count", 0) > e["count"]:
            continue  # signing transport is query params, not this header
        key = add_header_scheme(name, "header")
        if key:
            structured_new[name.lower()] = key
    plan["_structured_new"] = structured_new
    # query schemes only when no scheme exists yet and the param is the
    # signing transport on many ops (ourbit/coinsph), not a login one-off
    if not existing:
        for name, e in sorted(queries_param.items()):
            if name.lower() in ("signature", "apikey", "api_key", "api-key", "auth") \
                    and e["count"] >= 5:
                add_header_scheme(name, "query")
    # prose headers (tier 2) only when no scheme exists yet: in scheme
    # files prose mentions are too often alternatives / other products.
    if not existing:
        for h in prose_headers:
            if h["name"].lower() == "authorization" and want_bearer:
                continue
            add_header_scheme(h["name"], "header", h["expanded"], h["optional"])
        # explicit query signing params in prose (htx/hotcoin style):
        # 'AccessKeyId/SignatureMethod=.../Timestamp/Signature query params'
        for sent in auth_sentences(desc):
            if "query" not in sent.lower() or is_negated(sent):
                continue
            for m in re.finditer(r"[A-Za-z][A-Za-z0-9]*(?:/[A-Za-z][A-Za-z0-9]*)+", sent):
                for name in m.group(0).split("/"):
                    if re.fullmatch(r"(AccessKeyId|ApiKey|APIKey|Signature|Sign|Token|Auth)", name):
                        add_header_scheme(name, "query")

    bearer_key = basic_key = None
    if want_bearer and not has_bearer_scheme and not existing:
        bearer_key = "BearerAuth"
        if bearer_key not in existing and bearer_key not in plan["add_schemes"]:
            sch = {"type": "http", "scheme": "bearer",
                   "description": "Bearer token evidenced in this spec's auth prose."}
            if jwt_evidence(desc):
                sch["bearerFormat"] = "JWT"
            plan["add_schemes"][bearer_key] = sch
    if basic_evidence(desc) and not has_basic_scheme and not existing:
        basic_key = "BasicAuth"
        plan["add_schemes"][basic_key] = {
            "type": "http", "scheme": "basic",
            "description": "HTTP Basic auth (API key/secret) evidenced in this spec's auth prose."}

    # x-signing on primary new scheme
    if plan["add_schemes"]:
        primary = next(iter(plan["add_schemes"]))
        transport = "header"
        if bearer_key and primary == bearer_key:
            transport = "authorization-bearer"
        plan["add_schemes"][primary]["x-signing"] = signing_extension(
            desc, transport, header_names_for_signing)

    # mechanism-only -> info x-signing, no faked scheme
    mech = mechanism_only(desc)
    all_scheme_keys = list(existing.keys()) + list(plan["add_schemes"].keys())
    if not all_scheme_keys:
        if mech and "x-signing" not in (doc.get("info") or {}):
            plan["info_x_signing"] = signing_extension(
                desc, mech, [], {"mechanism": mech,
                                 "scheme": None,
                                 "reason": "no transport name evidenced; scheme not invented"})
            plan["unresolved"].append(f"mechanism-only:{mech}")
        elif re.search(r"\b(auth|api[-_ ]?key|private|signed)\b", desc, re.I):
            plan["unresolved"].append("auth-mentioned-no-evidence")
        else:
            plan["unresolved"].append("no-auth-evidence-in-spec")

    # --- requirement set for private ops -----------------------------------
    # Modal requirement among already-marked ops wins; else AND of all
    # schemes (existing + new header set); bearer is an OR alternative when
    # header schemes also exist and prose says "or Bearer".
    modal = None
    counter = collections.Counter()
    for item in (doc.get("paths") or {}).values():
        if not isinstance(item, dict):
            continue
        for m, op in item.items():
            if m.lower() in HTTP_METHODS and isinstance(op, dict) and op.get("security"):
                counter[json.dumps(op["security"], sort_keys=True)] += 1
    if counter:
        modal = json.loads(counter.most_common(1)[0][0])
    if modal:
        requirement = modal
        # extend modal with newly added header schemes only in files that
        # had no schemes (same AND group); in scheme files new structured
        # headers are assigned per-op instead.
        if new_header_schemes and len(modal) == 1 and not existing:
            req = dict(modal[0])
            for k in new_header_schemes:
                req.setdefault(k, [])
            requirement = [req]
    elif all_scheme_keys:
        header_keys = [k for k in all_scheme_keys
                       if k not in (bearer_key, basic_key)
                       and k not in (plan.get("_structured_new") or {}).values()]
        # existing alternative schemes (cookie/bearer/oauth) should not be
        # ANDed blindly: if existing schemes include http/cookie types and
        # no op is marked, prefer the apiKey-header subset.
        if existing and not new_header_schemes:
            apikey_keys = [k for k, s in existing.items()
                           if isinstance(s, dict) and s.get("type") == "apiKey"
                           and s.get("in") == "header"]
            if apikey_keys and len(apikey_keys) < len(all_scheme_keys):
                header_keys = apikey_keys
                plan["notes"].append("requirement=apiKey-header subset; other schemes are alternatives")
        if header_keys and bearer_key:
            requirement = [{k: [] for k in header_keys}, {bearer_key: []}]
        elif header_keys:
            requirement = [{k: [] for k in header_keys}]
        elif bearer_key:
            requirement = [{bearer_key: []}]
        elif basic_key:
            requirement = [{basic_key: []}]
        else:
            requirement = [{k: [] for k in all_scheme_keys}]
    else:
        requirement = None

    # global security only on explicit all-requests prose
    if requirement and doc.get("security") is None and file_all_auth_prose(desc):
        plan["global_security"] = requirement

    # --- per-operation assignment ------------------------------------------
    file_public = file_public_prose(desc)
    no_public_surface = bool(re.search(
        r"no public surface|no public endpoints|all endpoints? (are )?private|"
        r"private only", desc, re.I))
    global_sec = doc.get("security")
    for path, item in (doc.get("paths") or {}).items():
        if not isinstance(item, dict):
            continue
        for method, op in item.items():
            method = method.lower()
            if method not in HTTP_METHODS or not isinstance(op, dict):
                continue
            op_params = list(op.get("parameters") or []) + list(item.get("parameters") or [])
            def _is_auth_param(p):
                return (isinstance(p, dict) and p.get("in") in ("header", "query")
                        and not NON_AUTH_PARAM_RE.search(str(p.get("name", "")))
                        and (AUTH_PARAM_RE.search(str(p.get("name", "")))
                             or str(p.get("name", "")).lower() in ("authorization", "signature")))
            # optional auth params (rate-limit api keys) do not make an op private
            has_auth_param = any(_is_auth_param(p) and p.get("required")
                                 for p in op_params)
            cls, reason = classify_op(path, method, op, item, has_auth_param, file_public)
            if no_public_surface and cls != "public":
                cls, reason = "private", "no-public-surface"
            # per-op requirement: modal/existing set plus any newly added
            # structured header schemes this op actually carries; dangling
            # names in the modal set are resolved per product path, and an
            # unresolvable requirement is never propagated.
            tags_str = " ".join(str(t) for t in (op.get("tags") or []))
            op_requirement = resolve_requirement(requirement, {**existing, **plan["add_schemes"]}, path, tags_str) if requirement else None
            if requirement and op_requirement is None:
                plan["notes"].append(f"unresolvable dangling requirement: {method.upper()} {path}")
            extra = [plan["_structured_new"][str(p.get("name", "")).lower()]
                     for p in op_params if isinstance(p, dict)
                     and str(p.get("name", "")).lower() in (plan.get("_structured_new") or {})]
            if extra and requirement and len(requirement) == 1:
                req = dict(requirement[0])
                for k in extra:
                    req.setdefault(k, [])
                op_requirement = [req]
            elif extra and not requirement:
                op_requirement = [{k: [] for k in extra}]
            current = op.get("security", None)
            if current:  # non-empty: only repair dangling scheme references
                resolved = resolve_requirement(current, {**existing, **plan["add_schemes"]}, path, tags_str)
                if resolved is not None and resolved != current:
                    plan["op_security"][(path, method)] = {
                        "security": resolved, "reason": "fix-dangling"}
                    plan["flip_empty"].append(f"{method.upper()} {path} (fix-dangling)")
                continue
            if current == []:
                # flip only on strong private evidence: auth params, private
                # path/tag, or private semantics in a file whose prose says
                # public endpoints need no auth (implying the rest do)
                flip_ok = reason in ("auth-param", "private-path-or-tag",
                                     "no-public-surface") or (
                    reason.startswith("private-semantics") and re.search(
                        r"public (api|endpoints?|reads?)[^.]{0,40}"
                        r"(need none|needs no|no key|no auth|unauthenticated)",
                        desc, re.I))
                if op_requirement and flip_ok:
                    plan["op_security"][(path, method)] = {
                        "security": op_requirement, "reason": f"flip-empty:{reason}"}
                    plan["flip_empty"].append(f"{method.upper()} {path} ({reason})")
                continue
            # unmarked
            if global_sec:
                # covered by global; only mark clear public ops as []
                if cls == "public":
                    plan["op_security"][(path, method)] = {
                        "security": [], "reason": f"public-over-global:{reason}"}
                continue
            if cls == "public":
                plan["op_security"][(path, method)] = {
                    "security": [], "reason": f"public:{reason}"}
            elif cls == "private" and op_requirement:
                plan["op_security"][(path, method)] = {
                    "security": op_requirement, "reason": f"private:{reason}"}
            elif cls == "private" and not op_requirement:
                plan["notes"].append(f"private op without scheme: {method.upper()} {path}")
    return plan


# --------------------------------------------------------------------------
# AsyncAPI planning
# --------------------------------------------------------------------------

PRIVATE_SERVER_RE = re.compile(
    r"(private|trade|trading|user|authenticated|business|account|"
    r"registered|direct|wallet|order)", re.I)
PUBLIC_SERVER_RE = re.compile(r"(public|market|mds|price|status)", re.I)


def server_is_private(name: str, srv: dict) -> bool:
    pathname = str(srv.get("pathname") or "")
    desc = str(srv.get("description") or "")
    # a public-named server is public even if its path/description mentions
    # trade/private streams elsewhere (deepcoin/bitbank/coinone/mexc cases)
    if re.search(r"public", name, re.I) and not re.search(
            r"private|user|authenticated", name, re.I):
        return False
    if re.search(r"^\s*public\b", desc, re.I):
        return False
    if PRIVATE_SERVER_RE.search(name):
        return True
    if re.search(r"/(private|user|authenticated|wallet|account)(/|$)", pathname, re.I):
        return True
    if re.search(r"ws-?api", name, re.I):
        return True  # WS API order-entry surface (binance-style)
    return bool(re.search(
        r"\b(private|authenticated) (ws|websocket|server|endpoint|host|stream)",
        desc, re.I))


def plan_asyncapi(fname: str, doc: dict) -> dict:
    desc = info_desc(doc)
    existing = schemes_of(doc)
    servers = doc.get("servers") or {}
    if not isinstance(servers, dict):
        servers = {}
    plan = {"file": fname, "kind": "asyncapi", "add_schemes": {},
            "server_security": {}, "info_x_signing": None,
            "unresolved": [], "notes": []}
    version = str(doc.get("asyncapi") or "")
    plan["asyncapi_version"] = version

    server_desc = " ".join(str(s.get("description") or "")
                           for s in servers.values() if isinstance(s, dict))
    prose = desc + "\n" + server_desc
    private_servers = [n for n, s in servers.items()
                       if isinstance(s, dict) and server_is_private(n, s)]
    public_only = bool(re.search(
        r"public[^.]{0,50}(only|no auth|unauthenticated)|no auth documented|"
        r"no api key|no auth to subscribe|public,? no api key|"
        r"no auth,|anonymous", prose, re.I)) and not private_servers \
        and not re.search(r"private|login|listenkey|auth message",
                          prose, re.I)

    new_keys: list[str] = []
    if not existing and not public_only:
        prose_headers = [h for h in headers_from_prose(prose)
                         if h["name"].lower() != "authorization"]
        handshake = bool(re.search(
            r"handshake|headers? on connect|connect headers?|upgrade|"
            r"header \(|headers?\b[^.]{0,40}\bconnect", prose, re.I))
        # header schemes only when prose ties them to the WS connection or
        # they are the stated auth (Auth: X-... headers)
        auth_header_context = handshake or bool(re.search(
            r"auth[^.]{0,80}header|header[^.]{0,40}auth|signed headers|"
            r"auth:\s*[A-Za-z0-9\-]+(?:/|\s*\+|,)|"
            r"signed private:\s*[A-Za-z0-9\-]+,|"
            r"auth headers?\b|headers? on handshake|"
            r"[A-Za-z0-9\-]+ header\b|hmac [a-z0-9\-]+\+", prose, re.I))
        if prose_headers and auth_header_context:
            for h in prose_headers:
                key = scheme_key_for_header(h["name"])
                if key not in plan["add_schemes"]:
                    plan["add_schemes"][key] = {
                        "type": "httpApiKey", "in": "header", "name": h["name"],
                        "description": (
                            "Handshake auth header evidenced in this spec"
                            f"{' (slash-shorthand expansion, verify exact name)' if h['expanded'] else ''}. "
                            "Signing detail: see x-signing on the primary scheme.")}
                    new_keys.append(key)
        # query token / listenKey explicit in URL
        for qname in ("listenKey", "token", "key", "apiKey", "api_key", "jwt"):
            if re.search(r"[?&]" + re.escape(qname) + r"=", prose) or re.search(
                    r"listenkey in (url|path|query)|query \?" + qname, prose, re.I):
                key = {"listenKey": "ListenKeyAuth", "token": "TokenAuth",
                       "key": "ListenKeyAuth"}.get(qname, scheme_key_for_header(qname) + "Query")
                if key not in plan["add_schemes"]:
                    plan["add_schemes"][key] = {
                        "type": "httpApiKey", "in": "query", "name": qname,
                        "description": f"Query auth parameter '{qname}' evidenced in this spec."}
                    new_keys.append(key)
                break
        if bearer_evidence(prose) or (jwt_evidence(prose) and re.search(
                r"authorization|handshake|header|bearer", prose, re.I)):
            if "BearerAuth" not in plan["add_schemes"]:
                sch = {"type": "http", "scheme": "bearer",
                       "description": "Bearer/JWT auth evidenced in this spec's auth prose."}
                if jwt_evidence(prose):
                    sch["bearerFormat"] = "JWT"
                plan["add_schemes"]["BearerAuth"] = sch
                new_keys.append("BearerAuth")
        inband_text = re.sub(r"[^.;]*not captured[^.;]*", " ", prose, flags=re.I)
        inband = bool(re.search(
            r"login op|auth op|auth message|login message|authenticate|"
            r"public/auth|auth first|login first|signed login|login with|"
            r"token in subscribe|auth.{0,20}subscribe message|"
            r"listenkey in (url )?path|ticket|session token|"
            r"private[^;]{0,80}(auth|login|token|signed|signature)|"
            r"(auth|login)[^;]{0,80}private|key-auth|token-authenticated|"
            r"signed (params|requests|ws-api)|signature=\[|"
            r"signed[^;]{0,60}private|private account|"
            r"api[-_ ]?key connection|auth_key|ws[- ]?token|"
            r"websockets?_token|bullet-(public|private)|connect token|"
            r"authenticated (ws|websocket)|signed requests|listenkey|"
            r"private (channels?|streams?|topics?|data|tables?)|"
            r"token (via|from) (rest|post)|jwt|"
            r"auth[^.]{0,40}(required|first|message|op\b)",
            inband_text, re.I))
        if inband and not new_keys:
            plan["add_schemes"]["WsAuth"] = {
                "type": "userPassword",
                "description": (
                    "WebSocket auth evidenced in this spec (login/auth "
                    "message, subscribe token, listenKey or signed request; "
                    "see x-signing). Not modelled as a handshake header "
                    "because no header name is evidenced.")}
            new_keys.append("WsAuth")
        if plan["add_schemes"]:
            primary = next(iter(plan["add_schemes"]))
            transport = ("handshake-header" if plan["add_schemes"][primary].get("type") == "httpApiKey"
                         else "in-band" if primary == "WsAuth" else "authorization-bearer")
            plan["add_schemes"][primary]["x-signing"] = signing_extension(
                prose, transport,
                [s["name"] for s in plan["add_schemes"].values()
                 if isinstance(s, dict) and s.get("name")])

    all_keys = list(existing.keys()) + list(plan["add_schemes"].keys())
    if not all_keys:
        if public_only:
            plan["unresolved"].append("public-only-no-auth")
        elif private_servers:
            plan["unresolved"].append("private-server-no-auth-mechanism-evidence")
        elif re.search(r"\b(auth|private|login|token|api[-_ ]?key|signed)\b", prose, re.I):
            mech = mechanism_only(prose)
            if mech and "x-signing" not in (doc.get("info") or {}):
                plan["info_x_signing"] = signing_extension(
                    prose, mech, [], {"mechanism": mech, "scheme": None,
                                      "reason": "no transport name evidenced; scheme not invented"})
            plan["unresolved"].append(f"mechanism-only:{mech}" if mech
                                      else "auth-mentioned-no-evidence")
        else:
            plan["unresolved"].append("no-auth-evidence-in-spec")
        return plan

    # server assignment
    # requirement: AND for header sets, OR list for alternatives.
    # Existing multi-scheme files (gemini/qfex/predictfun) are alternatives;
    # newly created header sets are AND (all headers sent together).
    if new_keys and len(new_keys) > 1 and all(
            plan["add_schemes"][k].get("type") == "httpApiKey" for k in new_keys):
        refs = [{"$ref": f"#/components/securitySchemes/{k}"} for k in new_keys]
        # AsyncAPI server security list is OR of requirements; an AND set is
        # expressed as one requirement object in 3.x via a single entry only
        # for $ref form limitation -> use list and note AND in x-signing.
        plan["notes"].append("header set is AND; server security list refs must all be sent")
        requirement = refs
    elif new_keys:
        requirement = [{"$ref": f"#/components/securitySchemes/{k}"} for k in new_keys]
    else:
        requirement = [{"$ref": f"#/components/securitySchemes/{k}"} for k in existing]

    all_auth = (file_all_auth_prose(prose) or bool(re.search(
        r"auth[^.]{0,40}(on connect|handshake)|"
        r"(x-api-key|x-apikey|api-key) header|authentication required",
        prose, re.I))) and not private_servers \
        and not re.search(r"public[^.]{0,40}(no auth|unauthenticated|reads|market)",
                          prose, re.I)
    for name, srv in servers.items():
        if not isinstance(srv, dict) or srv.get("security"):
            continue
        if name in private_servers:
            plan["server_security"][name] = {
                "security": requirement, "reason": "private-server"}
        elif all_auth:
            plan["server_security"][name] = {
                "security": requirement, "reason": "auth-required-on-connect"}
    if not plan["server_security"] and all_keys:
        plan["notes"].append(
            "scheme(s) defined but no server assigned (mixed public/private "
            "server or channel-level auth); assigning would overstate auth")
    return plan


def plan_file(fname: str, doc) -> dict:
    if not isinstance(doc, dict):
        return {"file": fname, "kind": "unknown", "unresolved": ["non-dict-doc"]}
    if "openapi" in doc:
        return plan_openapi(fname, doc)
    if "asyncapi" in doc:
        return plan_asyncapi(fname, doc)
    return {"file": fname, "kind": "unknown", "unresolved": ["neither-openapi-nor-asyncapi"]}


# --------------------------------------------------------------------------
# simulated application (for after-stats + text verification)
# --------------------------------------------------------------------------

def apply_plan_to_doc(doc: dict, plan: dict) -> dict:
    doc = copy.deepcopy(doc)
    if plan.get("add_schemes"):
        comp = doc.setdefault("components", {})
        if not isinstance(comp, dict):
            comp = doc["components"] = {}
        sch = comp.setdefault("securitySchemes", {})
        for k, v in plan["add_schemes"].items():
            sch.setdefault(k, copy.deepcopy(v))
    if plan.get("info_x_signing") and isinstance(doc.get("info"), dict) \
            and "x-signing" not in doc["info"]:
        doc["info"]["x-signing"] = copy.deepcopy(plan["info_x_signing"])
    if plan.get("global_security") and doc.get("security") is None:
        doc["security"] = copy.deepcopy(plan["global_security"])
    for (path, method), entry in (plan.get("op_security") or {}).items():
        try:
            doc["paths"][path][method]["security"] = copy.deepcopy(entry["security"])
        except Exception:
            pass
    for name, entry in (plan.get("server_security") or {}).items():
        try:
            if str(doc.get("asyncapi", "")).startswith("2."):
                doc["servers"][name]["security"] = [
                    {r["$ref"].rsplit("/", 1)[-1]: []} for r in entry["security"]]
            else:
                doc["servers"][name]["security"] = copy.deepcopy(entry["security"])
        except Exception:
            pass
    return doc


def stats_for(docs: dict) -> dict:
    s = collections.Counter()
    for fname, doc in docs.items():
        if not isinstance(doc, dict):
            s["files"] += 1
            continue
        s["files"] += 1
        sch = schemes_of(doc)
        if "openapi" in doc:
            s["openapi_files"] += 1
            s["openapi_with_schemes"] += bool(sch)
            s["openapi_schemes_total"] += len(sch)
            glob = doc.get("security")
            s["openapi_with_global_security"] += glob is not None
            for item in (doc.get("paths") or {}).values():
                if not isinstance(item, dict):
                    continue
                for m, op in item.items():
                    if m.lower() not in HTTP_METHODS or not isinstance(op, dict):
                        continue
                    s["ops_total"] += 1
                    if op.get("security"):
                        s["ops_security"] += 1
                    elif op.get("security") == []:
                        s["ops_security_empty"] += 1
                    elif glob:
                        s["ops_covered_by_global"] += 1
                    else:
                        s["ops_unmarked"] += 1
        elif "asyncapi" in doc:
            s["asyncapi_files"] += 1
            s["asyncapi_with_schemes"] += bool(sch)
            s["asyncapi_schemes_total"] += len(sch)
            servers = doc.get("servers") or {}
            file_srv_sec = False
            if isinstance(servers, dict):
                for srv in servers.values():
                    if not isinstance(srv, dict):
                        continue
                    s["async_servers_total"] += 1
                    if srv.get("security"):
                        s["async_servers_security"] += 1
                        file_srv_sec = True
            s["async_files_server_security"] += file_srv_sec
        if isinstance(doc.get("info"), dict) and "x-signing" in doc["info"]:
            s["files_info_x_signing"] += 1
    return dict(s)


# --------------------------------------------------------------------------
# format-preserving text insertion
# --------------------------------------------------------------------------

def _indent_of(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def _key_of(line: str):
    """YAML mapping key on this line (plain or quoted), or None."""
    s = line.strip()
    if not s or s.startswith("#") or s.startswith("- "):
        return None
    if s.startswith("? "):  # YAML explicit key, e.g. long jucoin path
        return s[2:].strip().strip("'\"")
    if s.startswith(": "):  # explicit-key value line, e.g. ': get:'
        s = s[2:]
    if s.startswith("/"):  # path key may contain ':' or '?' (coinbaseexchange)
        if s.endswith(":"):
            return s[:-1]
        m = re.match(r"^(.+?):\s", s)
        return m.group(1) if m else None
    m = re.match(r"""^(?:'([^']+)'|"([^"]+)"|([^:\s][^:]*?))\s*:(?:\s|$)""", s)
    if not m:
        return None
    return next(g for g in m.groups() if g is not None).strip()


def _block_end(lines: list[str], start: int, indent: int) -> int:
    """Index one past the block whose key line is `start` at `indent`."""
    i = start + 1
    while i < len(lines):
        line = lines[i]
        if line.strip() and _indent_of(line) <= indent \
                and not line.lstrip().startswith(("- ", ": ")):
            break
        if line.strip() and _indent_of(line) < indent:
            break
        i += 1
    # trim trailing blank lines from the block
    while i > start + 1 and not lines[i - 1].strip():
        i -= 1
    return i


def _find_top(lines: list[str], key: str):
    for i, line in enumerate(lines):
        if _indent_of(line) == 0 and _key_of(line) == key:
            return i
    return None


def _find_child(lines: list[str], start: int, end: int, key: str, indent: int):
    for i in range(start + 1, end):
        if _indent_of(lines[i]) == indent and _key_of(lines[i]) == key:
            return i
    return None


def _child_indent(lines: list[str], start: int, end: int):
    for i in range(start + 1, end):
        if lines[i].strip() and not lines[i].lstrip().startswith("#"):
            return _indent_of(lines[i])
    return None


def _dump_block(obj, indent: int) -> list[str]:
    text = yaml.safe_dump(obj, sort_keys=False, allow_unicode=True,
                          default_flow_style=False, width=100)
    pad = " " * indent
    return [pad + ln if ln.strip() else ln for ln in text.rstrip("\n").split("\n")]


def _insert_schemes(lines: list[str], add_schemes: dict, warnings: list) -> list[str]:
    if not add_schemes:
        return lines
    comp_i = _find_top(lines, "components")
    if comp_i is None:
        block = ["components:", "  securitySchemes:"] + _dump_block(add_schemes, 4)
        if lines and lines[-1].strip():
            lines = lines + [""]
        return lines + block
    if re.match(r"^components:\s*\{\}\s*$", lines[comp_i]):
        lines[comp_i] = "components:"
        return lines[:comp_i + 1] + ["  securitySchemes:"] + \
            _dump_block(add_schemes, 4) + lines[comp_i + 1:]
    comp_end = _block_end(lines, comp_i, 0)
    child_ind = _child_indent(lines, comp_i, comp_end)
    if child_ind is None:
        return lines[:comp_i + 1] + ["  securitySchemes:"] + \
            _dump_block(add_schemes, 4) + lines[comp_i + 1:]
    sch_i = _find_child(lines, comp_i, comp_end, "securitySchemes", child_ind)
    if sch_i is None:
        block = [" " * child_ind + "securitySchemes:"] + \
            _dump_block(add_schemes, child_ind + 2)
        return lines[:comp_i + 1] + block + lines[comp_i + 1:]
    if re.match(r"^\s*securitySchemes:\s*\{\}\s*$", lines[sch_i]):
        lines[sch_i] = " " * child_ind + "securitySchemes:"
        return lines[:sch_i + 1] + _dump_block(add_schemes, child_ind + 2) + lines[sch_i + 1:]
    sch_end = _block_end(lines, sch_i, child_ind)
    return lines[:sch_end] + _dump_block(add_schemes, child_ind + 2) + lines[sch_end:]


def _insert_info_x_signing(lines: list[str], ext, warnings: list) -> list[str]:
    if not ext:
        return lines
    info_i = _find_top(lines, "info")
    if info_i is None:
        warnings.append("info-x-signing: no info block located")
        return lines
    info_end = _block_end(lines, info_i, 0)
    child_ind = _child_indent(lines, info_i, info_end) or 2
    if _find_child(lines, info_i, info_end, "x-signing", child_ind) is not None:
        return lines
    block = _dump_block({"x-signing": ext}, child_ind)
    return lines[:info_end] + block + lines[info_end:]


def _insert_global_security(lines: list[str], requirement, warnings: list) -> list[str]:
    if not requirement or _find_top(lines, "security") is not None:
        return lines
    paths_i = _find_top(lines, "paths")
    block = _dump_block({"security": requirement}, 0)
    if paths_i is None:
        return lines + block
    return lines[:paths_i] + block + lines[paths_i:]


def _security_lines(requirement, indent: int) -> list[str]:
    if requirement == []:
        return [" " * indent + "security: []"]
    return _dump_block({"security": requirement}, indent)


def _insert_op_security(lines: list[str], op_security: dict, warnings: list) -> list[str]:
    if not op_security:
        return lines
    # process in reverse document order so line indices stay valid:
    # locate every target first, then apply from bottom up.
    paths_i = _find_top(lines, "paths")
    if paths_i is None:
        warnings.append("op-security: no paths block")
        return lines
    paths_end = _block_end(lines, paths_i, 0)
    path_ind = _child_indent(lines, paths_i, paths_end)
    if path_ind is None:
        return lines
    targets = []  # (insert_index, replace_index_or_None, block_lines, label)
    # index path blocks
    path_blocks = {}
    i = paths_i + 1
    while i < paths_end:
        if _indent_of(lines[i]) == path_ind and _key_of(lines[i]) is not None:
            end = _block_end(lines, i, path_ind)
            path_blocks[_key_of(lines[i])] = (i, end)
            i = end
        else:
            i += 1
    for (path, method), entry in op_security.items():
        if path not in path_blocks:
            warnings.append(f"op-security: path not located {method} {path}")
            continue
        p_start, p_end = path_blocks[path]
        meth_ind = _child_indent(lines, p_start, p_end)
        if meth_ind is None:
            warnings.append(f"op-security: empty path {path}")
            continue
        m_i = _find_child(lines, p_start, p_end, method, meth_ind)
        if m_i is None:
            warnings.append(f"op-security: method not located {method} {path}")
            continue
        if re.search(r":\s*\{", lines[m_i]):
            warnings.append(f"op-security: flow-style op skipped {method} {path}")
            continue
        m_end = _block_end(lines, m_i, meth_ind)
        op_ind = _child_indent(lines, m_i, m_end)
        if op_ind is None:
            op_ind = meth_ind + 2
        sec_i = _find_child(lines, m_i, m_end, "security", op_ind)
        block = _security_lines(entry["security"], op_ind)
        if sec_i is not None:
            if re.match(r"^\s*security:\s*\[\]\s*$", lines[sec_i]):
                targets.append((sec_i, sec_i + 1, block, f"{method} {path}"))
            elif entry.get("reason") == "fix-dangling":
                sec_end = _block_end(lines, sec_i, op_ind)
                targets.append((sec_i, sec_end, block, f"{method} {path}"))
            else:
                warnings.append(f"op-security: existing security kept {method} {path}")
            continue
        targets.append((m_end, None, block, f"{method} {path}"))
    for insert_at, replace_end, block, _label in sorted(targets, key=lambda t: -t[0]):
        if replace_end is not None:
            lines = lines[:insert_at] + block + lines[replace_end:]
        else:
            lines = lines[:insert_at] + block + lines[insert_at:]
    return lines


def _insert_server_security(lines: list[str], server_security: dict,
                            asyncapi_version: str, warnings: list) -> list[str]:
    if not server_security:
        return lines
    srv_i = _find_top(lines, "servers")
    if srv_i is None:
        warnings.append("server-security: no servers block")
        return lines
    srv_end = _block_end(lines, srv_i, 0)
    srv_ind = _child_indent(lines, srv_i, srv_end)
    if srv_ind is None:
        return lines
    targets = []
    i = srv_i + 1
    blocks = {}
    while i < srv_end:
        if _indent_of(lines[i]) == srv_ind and _key_of(lines[i]) is not None:
            end = _block_end(lines, i, srv_ind)
            blocks[_key_of(lines[i])] = (i, end)
            i = end
        else:
            i += 1
    for name, entry in server_security.items():
        if name not in blocks:
            warnings.append(f"server-security: server not located {name}")
            continue
        s_start, s_end = blocks[name]
        if re.search(r":\s*\{", lines[s_start]):
            warnings.append(f"server-security: flow-style server skipped {name}")
            continue
        field_ind = _child_indent(lines, s_start, s_end) or (srv_ind + 2)
        if _find_child(lines, s_start, s_end, "security", field_ind) is not None:
            continue
        req = entry["security"]
        if asyncapi_version.startswith("2."):
            req = [{r["$ref"].rsplit("/", 1)[-1]: []} for r in req]
        block = _dump_block({"security": req}, field_ind)
        targets.append((s_end, block))
    for insert_at, block in sorted(targets, key=lambda t: -t[0]):
        lines = lines[:insert_at] + block + lines[insert_at:]
    return lines


def apply_plan_to_text(text: str, plan: dict) -> tuple[str, list[str]]:
    warnings: list[str] = []
    crlf = "\r\n" in text
    if crlf:
        text = text.replace("\r\n", "\n")
    lines = text.split("\n")
    # order matters only for index stability within each helper (each
    # re-locates its anchors), so sequential application is safe.
    lines = _insert_op_security(lines, plan.get("op_security") or {}, warnings)
    lines = _insert_server_security(lines, plan.get("server_security") or {},
                                    plan.get("asyncapi_version", ""), warnings)
    lines = _insert_global_security(lines, plan.get("global_security"), warnings)
    lines = _insert_info_x_signing(lines, plan.get("info_x_signing"), warnings)
    lines = _insert_schemes(lines, plan.get("add_schemes") or {}, warnings)
    out = "\n".join(lines)
    if not out.endswith("\n"):
        out += "\n"
    if crlf:
        out = out.replace("\n", "\r\n")
    return out, warnings


def plan_is_empty(plan: dict) -> bool:
    return not (plan.get("add_schemes") or plan.get("op_security")
                or plan.get("server_security") or plan.get("global_security")
                or plan.get("info_x_signing"))


def plan_summary(plan: dict) -> dict:
    reasons = collections.Counter()
    for e in (plan.get("op_security") or {}).values():
        reasons[e["reason"].split(":")[0]] += 1
    for e in (plan.get("server_security") or {}).values():
        reasons["server:" + e["reason"]] += 1
    return {
        "file": plan["file"], "kind": plan["kind"],
        "add_schemes": sorted((plan.get("add_schemes") or {}).keys()),
        "op_security_added": len(plan.get("op_security") or {}),
        "op_security_reasons": dict(reasons),
        "flip_empty": plan.get("flip_empty") or [],
        "server_security_added": sorted((plan.get("server_security") or {}).keys()),
        "global_security": bool(plan.get("global_security")),
        "info_x_signing": bool(plan.get("info_x_signing")),
        "unresolved": plan.get("unresolved") or [],
        "notes": plan.get("notes") or [],
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=str(
        pathlib.Path.home() / "workspace/exchange-collection-collector/asset"))
    ap.add_argument("--apply", action="store_true",
                    help="write changes (default: dry-run, write nothing)")
    ap.add_argument("--dry-run", action="store_true", help="explicit dry-run")
    ap.add_argument("--json", dest="json_out", default=None)
    ap.add_argument("--only", default=None, help="substring filter on filename")
    args = ap.parse_args(argv)
    root = pathlib.Path(args.root).expanduser()
    files = sorted(root.glob("*.yaml")) + sorted(root.glob("*.yml"))
    if args.only:
        files = [f for f in files if args.only in f.name]
    if not files:
        print(f"no YAML files under {root}", file=sys.stderr)
        return 2

    before, after, summaries = {}, {}, []
    totals = collections.Counter()
    for f in files:
        # bytes read: preserve CRLF (krakenfutures) exactly
        text = f.read_bytes().decode("utf-8", errors="replace")
        doc = load_doc(text)
        before[f.name] = doc
        plan = plan_file(f.name, doc)
        simulated = apply_plan_to_doc(doc, plan) if isinstance(doc, dict) else doc
        summary = plan_summary(plan)
        if args.apply and not plan_is_empty(plan):
            new_text, warnings = apply_plan_to_text(text, plan)
            summary["text_warnings"] = warnings
            try:
                reparsed = load_doc(new_text)
            except Exception as exc:  # never write unparseable YAML
                summary["apply_error"] = f"reparse failed: {exc}"
                after[f.name] = doc
                summaries.append(summary)
                totals["apply_errors"] += 1
                continue
            if reparsed != simulated:
                summary["apply_error"] = "semantic mismatch after text edit; not written"
                after[f.name] = doc
                totals["apply_errors"] += 1
            else:
                f.write_bytes(new_text.encode("utf-8"))
                after[f.name] = reparsed
                totals["files_written"] += 1
        else:
            after[f.name] = simulated
            if not plan_is_empty(plan):
                totals["files_would_change"] += 1
        totals["schemes_added"] += len(plan.get("add_schemes") or {})
        totals["op_security_added"] += len(plan.get("op_security") or {})
        totals["server_security_added"] += len(plan.get("server_security") or {})
        totals["flip_empty"] += sum(1 for e in (plan.get("op_security") or {}).values()
                                    if e["reason"].startswith("flip-empty"))
        totals["fix_dangling"] += sum(1 for e in (plan.get("op_security") or {}).values()
                                      if e["reason"] == "fix-dangling")
        summaries.append(summary)

    result = {
        "root": str(root), "mode": "apply" if args.apply else "dry-run",
        "files": len(files),
        "before": stats_for(before), "after": stats_for(after),
        "totals": dict(totals), "plans": summaries,
    }
    print(json.dumps({k: result[k] for k in
                      ("root", "mode", "files", "before", "after", "totals")},
                     indent=1, sort_keys=True))
    if args.json_out:
        pathlib.Path(args.json_out).expanduser().write_text(
            json.dumps(result, indent=1, sort_keys=True, default=str))
        print(f"wrote {args.json_out}", file=sys.stderr)
    return 1 if totals.get("apply_errors") else 0


if __name__ == "__main__":
    raise SystemExit(main())
