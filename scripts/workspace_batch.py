#!/usr/bin/env python3
"""Compact, read-only batch JSON projection for explicitly selected workspace files."""
import argparse
import json
from pathlib import Path
import code_first

MAX_FILES = 32
MAX_TOTAL = 16 * 1024 * 1024
MAX_OUTPUT = 2 * 1024 * 1024

def encoded_size(value):
    return len(json.dumps(value,ensure_ascii=True,separators=(",",":")).encode("ascii"))

def project(root, names, fields, max_output=MAX_OUTPUT):
    root = Path(root).resolve(strict=True)
    if not root.is_dir() or not 1 <= len(names) <= MAX_FILES:
        raise ValueError("invalid root or file count")
    if len(set(names)) != len(names) or not fields or len(fields) > 32:
        raise ValueError("duplicate paths or invalid fields")
    if not 1024 <= max_output <= MAX_OUTPUT:
        raise ValueError("invalid output budget")
    remaining = MAX_TOTAL
    result = []
    seen = set()
    for name in names:
        rel = Path(name)
        if rel.is_absolute() or rel.drive or ":" in name or ".." in rel.parts:
            raise ValueError("only relative workspace files")
        target = (root / rel).resolve(strict=True)
        if not target.is_relative_to(root) or not target.is_file() or target.suffix.lower() != ".json":
            raise ValueError("invalid input file")
        if target in seen:
            raise ValueError("duplicate resolved path")
        seen.add(target)
        with target.open("rb") as f:
            raw = f.read(remaining + 1)
        if len(raw) > remaining:
            raise ValueError("input budget exceeded")
        remaining -= len(raw)
        rows = json.loads(raw)
        projected = code_first.extract_fields(rows, fields)
        result.append({"file": rel.as_posix(), "row_count": len(projected), "rows": projected})
        if encoded_size(result) > max_output:
            raise ValueError("output budget exceeded; narrow selection")
    output = {"status": "OK", "files": len(result), "rows": sum(x["row_count"] for x in result), "results": result}
    if encoded_size(output) > max_output:
        raise ValueError("output budget exceeded; narrow selection")
    return output

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", required=True)
    p.add_argument("--files", nargs="+", required=True)
    p.add_argument("--fields", nargs="+", required=True)
    p.add_argument("--max-output", type=int, default=MAX_OUTPUT)
    a = p.parse_args()
    try:
        result = project(a.root,a.files,a.fields,a.max_output)
        print(json.dumps(result,ensure_ascii=True,separators=(",",":")))
        return 0
    except (ValueError,TypeError,OSError,UnicodeError):
        print('{"status":"HOLD","reason":"invalid input, scope or size; inspect selected files locally"}')
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
