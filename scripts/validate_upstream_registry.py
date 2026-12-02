#!/usr/bin/env python3
"""Static check of reference-only upstream inventory; no network or activation."""
import json
import re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
HEX=re.compile(r"^[0-9a-f]{40}$")
def validate(data):
    errors=[]; sources={}; ids=set()
    if data.get("status")!="REFERENCE_ONLY": errors.append("upstream registry must be reference-only")
    for s in data.get("sources",[]):
        sid=s.get("id")
        if not sid or sid in sources: errors.append("invalid or duplicate source")
        sources[sid]=s
        if not HEX.fullmatch(s.get("commit","")) or not HEX.fullmatch(s.get("blob","")): errors.append("unpinned source")
        if s.get("review_status")!="REFERENCE_ONLY": errors.append("source promoted without review")
        expected="https://github.com/"+s["repo"]+"/blob/"+s["commit"]+"/"+s["file"]
        if s.get("url")!=expected: errors.append("source URL mismatch")
    for c in data.get("candidates",[]):
        cid=c.get("id")
        if not cid or cid in ids: errors.append("invalid or duplicate candidate")
        ids.add(cid)
        s=sources.get(c.get("source_id"))
        if not s: errors.append("unknown source"); continue
        if c.get("commit")!=s["commit"] or not HEX.fullmatch(c.get("blob_sha","")): errors.append("candidate pin mismatch")
        if c.get("url")!="https://github.com/"+s["repo"]+"/blob/"+s["commit"]+"/"+c["path"]: errors.append("candidate URL mismatch")
        if c.get("status") not in ("HOLD","BLOCKED"): errors.append("candidate cannot be active")
        if c.get("upstream_security")=="CRITICAL" and c.get("status")!="BLOCKED": errors.append("critical upstream finding not blocked")
    if not sources or not ids: errors.append("empty registry")
    return errors
if __name__=="__main__":
    errors=validate(json.loads((ROOT/"candidates/upstream/registry.json").read_text(encoding="utf-8")))
    print(json.dumps({"status":"BLOCKED" if errors else "PASS","errors":errors}))
    raise SystemExit(bool(errors))
