#!/usr/bin/env python3
"""Resolve explicit catalog identifiers. No agent or external tool is invoked."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KINDS = {"agent": "agents", "skill": "skills", "workflow": "workflows"}

def resolve(root, kind, name):
    key = KINDS[kind]
    data = json.loads((root / "registry" / (key + ".json")).read_text(encoding="utf-8"))
    matches = [e for e in data[key] if e.get("name") == name and e.get("status") == "canonical"]
    if len(matches) != 1:
        raise ValueError(f"HOLD: unresolved or ambiguous {kind} {name}")
    path = matches[0]["path"]
    target = (root / path).resolve()
    base = (root / key).resolve()
    if not target.is_relative_to(base) or not target.is_file():
        raise ValueError(f"HOLD: invalid registered path {path}")
    return {"kind":kind,"name":name,"path":path,"runtime_activation":"UNVERIFIED"}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind",choices=KINDS)
    parser.add_argument("name")
    args = parser.parse_args()
    try:
        print(json.dumps(resolve(ROOT,args.kind,args.name)))
    except (ValueError, KeyError, OSError) as exc:
        print(json.dumps({"status":"HOLD","reason":str(exc)}))
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
