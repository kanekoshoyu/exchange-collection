#!/usr/bin/env python3
"""Deterministic, evidence-free spec hygiene fixes (format-preserving):
- add missing operationId (method + path slug, unique per file)
- drop invalid `type: TimestampType|AnyType` lines that sit beside a $ref
- rename duplicate operationIds with numeric suffix
Never invents fields, endpoints, or auth. Idempotent.
"""
import glob, re, sys, collections
import yaml

METHODS = {"get","put","post","delete","patch","head","options","trace"}

def slug(method, path):
    parts = [p.strip("{}") for p in path.split("/") if p]
    s = method + "_" + "_".join(re.sub(r"[^A-Za-z0-9]+","_",p).strip("_") for p in parts)
    return re.sub(r"_+","_",s).strip("_") or method

def fix(path):
    text = open(path).read()
    orig = text
    text = re.sub(r"(?m)^[ \t]*type:[ \t]*(TimestampType|AnyType)[ \t]*\n", "", text)
    try:
        doc = yaml.safe_load(text) or {}
    except Exception:
        return 0
    if "openapi" not in doc:
        if text != orig: open(path,"w").write(text)
        return int(text != orig)
    paths = doc.get("paths") or {}
    existing = collections.Counter()
    missing = []  # (path, method)
    for p, item in paths.items():
        if not isinstance(item, dict): continue
        for m, op in item.items():
            if m.lower() in METHODS and isinstance(op, dict):
                if op.get("operationId"): existing[str(op["operationId"])] += 1
                else: missing.append((p, m.lower()))
    if not missing and text == orig:
        # still handle duplicates below via text scan
        pass
    lines = text.splitlines(True)
    # locate method lines under paths: track current path key at indent 2 (or generic)
    inserts = {}  # line index -> operationId
    want = {(p,m) for p,m in missing}
    used = set(existing)
    cur_path = None; in_paths = False; path_indent = None
    for i, line in enumerate(lines):
        if re.match(r"^paths:\s*$", line): in_paths = True; continue
        if in_paths and re.match(r"^[A-Za-z]", line): in_paths = False
        if not in_paths: continue
        pm = re.match(r"^(\s+)(/[^\s:]*|'[^']+'|\"[^\"]+\"):\s*$", line)
        if pm:
            cur_path = pm.group(2).strip("'\""); path_indent = len(pm.group(1)); continue
        mm = re.match(r"^(\s+)(get|put|post|delete|patch|head|options|trace):\s*$", line)
        if mm and cur_path and len(mm.group(1)) > (path_indent or 0):
            key = (cur_path, mm.group(2))
            if key in want:
                oid = slug(mm.group(2), cur_path); base = oid; n = 2
                while oid in used: oid = f"{base}_{n}"; n += 1
                used.add(oid)
                indent = len(mm.group(1)) + 2
                for nxt in lines[i+1:i+6]:
                    nm = re.match(r"^(\s+)\S", nxt)
                    if nm and len(nm.group(1)) > len(mm.group(1)):
                        indent = len(nm.group(1)); break
                inserts[i] = (indent, oid)
                want.discard(key)
    for i in sorted(inserts, reverse=True):
        indent, oid = inserts[i]
        lines.insert(i+1, " "*indent + f"operationId: {oid}\n")
    text = "".join(lines)
    # duplicate operationIds: suffix 2nd+ occurrences
    seen = collections.Counter()
    def repl(m):
        oid = m.group(2); seen[oid] += 1
        return m.group(1) + (oid if seen[oid] == 1 else f"{oid}_{seen[oid]}") + m.group(3)
    text = re.sub(r"(?m)^([ \t]*operationId:[ \t]*)([^\s#]+)([ \t]*)$", repl, text)
    if text != orig:
        yaml.safe_load(text)  # must still parse
        open(path, "w").write(text)
        return 1
    return 0

if __name__ == "__main__":
    root = sys.argv[1] if len(sys.argv) > 1 else "asset"
    changed = sum(fix(f) for f in sorted(glob.glob(root + "/*.yaml")))
    print(f"files changed: {changed}")
