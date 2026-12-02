#!/usr/bin/env python3
"""Read-only Code-first diagnostics and routing recommendations. No external actions."""
import argparse
import collections
import hashlib
import json
import shutil
import statistics
import time
import tomllib
from pathlib import Path

ROUTES = ("procedure", "api", "cli", "http", "browser", "mcp", "vision")
TOOLS = ("git", "gh", "python", "node", "hermes", "codex", "playwright-cli",
         "agent-browser", "mcporter", "firecrawl", "ssh")
MAX_BYTES = 16 * 1024 * 1024

def load(path, fmt):
    with Path(path).open("rb") as f:
        raw = f.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("input too large")
    if fmt == "toml":
        return tomllib.loads(raw.decode("utf-8-sig"))
    if fmt == "json":
        return json.loads(raw)
    if fmt == "yaml":
        try:
            import yaml
        except ImportError:
            raise ValueError("YAML parser unavailable; use existing Hermes runtime with PyYAML") from None
        return yaml.safe_load(raw)
    raise ValueError("unsupported format")

def audit_config(data):
    if not isinstance(data, dict):
        raise ValueError("expected config object")
    keys = [k for k in ("mcp_servers", "mcpServers") if k in data]
    if len(keys) > 1:
        raise ValueError("ambiguous MCP config")
    servers = data[keys[0]] if keys else {}
    if not isinstance(servers, dict):
        raise ValueError("invalid server map")
    active = disabled = unknown = 0
    transports = collections.Counter()
    signatures = collections.Counter()
    filters = 0
    for v in servers.values():
        if not isinstance(v, dict):
            unknown += 1
            continue
        enabled = v.get("enabled", True)
        if enabled is False:
            disabled += 1
            continue
        if enabled is not True:
            unknown += 1
            continue
        active += 1
        transport = "url" if v.get("url") else "stdio" if v.get("command") else "other"
        transports[transport] += 1
        if any(k in v for k in ("include", "exclude", "enabled_tools", "disabled_tools", "tools")):
            filters += 1
        # Compare complete definitions locally; never output config values, names or hashes.
        signatures[hashlib.sha256(json.dumps(v, sort_keys=True, default=str).encode()).digest()] += 1
    return {"configured": len(servers), "enabled_or_default": active,
            "explicitly_disabled": disabled, "unknown": unknown,
            "active_transport_counts": dict(transports), "active_with_filter_keys": filters,
            "identical_active_definitions_extra": sum(n-1 for n in signatures.values()),
            "actual_loaded_tools": None, "actual_tokens": None,
            "note": "Configuration only; actual discovery, token usage and process state unverified."}

def route(available, *, write=False, authorized=False, visual=False):
    available = set(available)
    if not available <= set(ROUTES):
        raise ValueError("unknown route")
    if write and not authorized:
        return {"status": "BLOCKED", "route": None, "reason": "external write requires scoped authorization"}
    # A visual requirement cannot be satisfied by a text-only extraction route.
    ordered = ("procedure", "browser", "vision", "mcp") if visual else ROUTES
    for method in ordered:
        if method in available:
            return {"status": "CANDIDATE", "route": method,
                    "authorization": "NOT_GRANTED_BY_ROUTER",
                    "note": "Caller must verify capability, scope, correctness, budget and runtime enforcement."}
    return {"status": "HOLD", "route": None, "reason": "no compatible verified route"}

def extract_fields(rows, fields):
    if not isinstance(rows, list) or not fields or len(set(fields)) != len(fields):
        raise ValueError("expected rows and unique fields")
    if not all(isinstance(row, dict) for row in rows):
        raise ValueError("expected objects")
    if not all(isinstance(key, str) and key for key in fields):
        raise ValueError("invalid field")
    return [{key: row[key] for key in fields if key in row} for row in rows]

def size(value):
    return len(json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))

def schema_audit(data):
    tools = data.get("tools") if isinstance(data, dict) else data
    if not isinstance(tools, list) or not all(isinstance(x, dict) for x in tools):
        raise ValueError("expected tools/list export")
    return {"tool_count": len(tools), "compact_schema_bytes": size(tools),
            "actual_tokens": None, "note": "Bytes are not tokens; provider serialization may differ."}

def benchmark(repeats=30):
    if not 3 <= repeats <= 1000:
        raise ValueError("repeats must be 3..1000")
    rows = [{"id": i, "price": i+100, "description": "synthetic description "*80,
             "metadata": {"source": "fixture", "labels": ["a","b","c"]}} for i in range(250)]
    full, compact = [], []
    expected = [{"id": i, "price": i+100} for i in range(250)]
    for _ in range(repeats):
        start = time.perf_counter_ns()
        raw = json.dumps(rows)
        decoded = json.loads(raw)
        full_result = extract_fields(decoded, ["id","price"])
        full.append(time.perf_counter_ns()-start)
        start = time.perf_counter_ns()
        projected = extract_fields(rows, ["id","price"])
        compact_raw = json.dumps(projected)
        compact_result = json.loads(compact_raw)
        compact.append(time.perf_counter_ns()-start)
        if full_result != expected or compact_result != expected:
            raise AssertionError("incorrect extraction")
    return {"fixture_rows": len(rows), "repeats": repeats, "full_bytes": size(rows),
            "projected_bytes": size(expected),
            "reduction_percent": round(100*(1-size(expected)/size(rows)),2),
            "full_median_ms": round(statistics.median(full)/1e6,4),
            "projected_median_ms": round(statistics.median(compact)/1e6,4),
            "scope": "synthetic local serialization/extraction only; no browser, network or LLM benchmark"}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    a = sub.add_parser("audit-config")
    a.add_argument("path"); a.add_argument("--format", choices=("toml","json","yaml"), required=True)
    a = sub.add_parser("audit-schema"); a.add_argument("path")
    sub.add_parser("inventory")
    a = sub.add_parser("route"); a.add_argument("--available", nargs="+", choices=ROUTES, required=True)
    a.add_argument("--write", action="store_true"); a.add_argument("--authorized", action="store_true")
    a.add_argument("--visual", action="store_true")
    a = sub.add_parser("extract"); a.add_argument("path"); a.add_argument("--fields", nargs="+", required=True)
    a = sub.add_parser("benchmark"); a.add_argument("--repeats", type=int, default=30)
    args = p.parse_args()
    try:
        if args.command == "audit-config": result = audit_config(load(args.path,args.format))
        elif args.command == "audit-schema": result = schema_audit(load(args.path,"json"))
        elif args.command == "inventory": result = {"executable_on_path": {x: shutil.which(x) is not None for x in TOOLS}}
        elif args.command == "route": result = route(args.available,write=args.write,authorized=args.authorized,visual=args.visual)
        elif args.command == "extract": result = extract_fields(load(args.path,"json"), args.fields)
        else: result = benchmark(args.repeats)
        print(json.dumps(result,ensure_ascii=True))
        return 2 if isinstance(result,dict) and result.get("status") in ("BLOCKED","HOLD") else 0
    except (ValueError, TypeError, OSError, UnicodeError):
        # Parse errors can contain secret input lines. Never echo exceptions.
        print(json.dumps({"status":"HOLD","reason":"invalid, unreadable or unsupported input"}))
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
