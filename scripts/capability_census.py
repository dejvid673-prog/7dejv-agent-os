#!/usr/bin/env python3
"""Read-only comparison of API inventory and full MCP discovery exports."""
import argparse
import collections
import json
import re
from pathlib import Path

MAX_INPUT=16*1024*1024
METHODS={"GET","POST","PUT","PATCH","DELETE","HEAD","OPTIONS","TRACE"}

def load(path):
    with Path(path).open("rb") as f:
        data=f.read(MAX_INPUT+1)
    if len(data)>MAX_INPUT:
        raise ValueError("input budget")
    return data.decode("utf-8-sig")

def inventory(text):
    rows=[]
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        cols=[x.strip() for x in re.split(r"(?<!\\)\|",line)[1:-1]]
        if len(cols)<2 or cols[1] not in METHODS:
            continue
        if len(cols)!=14:
            raise ValueError("inventory columns")
        rows.append({"operation":cols[0],"method":cols[1],"path":cols[2],
                     "tools":[n.strip() for n in cols[9].replace(r"\|","|").split("|") if n.strip()],
                     "implementation":cols[10],"test":cols[11],"live":cols[12]})
    if not rows or len({(r["method"],r["path"]) for r in rows})!=len(rows):
        raise ValueError("empty or duplicate inventory")
    return rows

def discovery(value):
    pages=value if isinstance(value,list) else [value]
    if not pages or len(pages)>100:
        raise ValueError("page count")
    tools=[]; cursors=set()
    for i,page in enumerate(pages):
        if not isinstance(page,dict) or not isinstance(page.get("tools"),list):
            raise ValueError("invalid page")
        cursor=page.get("nextCursor")
        if cursor is not None and not isinstance(cursor,str):
            raise ValueError("invalid cursor")
        if cursor:
            if cursor in cursors or i==len(pages)-1:
                raise ValueError("incomplete or cyclic discovery")
            cursors.add(cursor)
        elif i!=len(pages)-1:
            raise ValueError("unexpected extra page")
        for t in page["tools"]:
            if not isinstance(t,dict) or not isinstance(t.get("name"),str) or not t["name"]:
                raise ValueError("invalid tool")
            tools.append(t)
    names=[t["name"] for t in tools]
    if len(names)!=len(set(names)):
        raise ValueError("duplicate tool")
    return tools

def summarize(text,pages,prefix="allegro.",baseline=None):
    rows=inventory(text)
    tools=discovery(pages)
    names={t["name"] for t in tools}
    scoped={n for n in names if n.startswith(prefix)}
    mapped={n for row in rows for n in row["tools"] if n in names}
    out={"api_operations":len(rows),
         "inventory_claims":dict(collections.Counter(r["implementation"] for r in rows)),
         "contract_test_claims":dict(collections.Counter(r["test"] for r in rows)),
         "live_claims":dict(collections.Counter(r["live"] for r in rows)),
         "mcp_total":len(names),"mcp_prefix_count":len(scoped),
         "mcp_prefix_preview_count":sum(n.endswith(".preview") or n.endswith("_preview") for n in scoped),
         "exact_discovered_mappings":len(mapped),
         "api_rows_with_exact_mapping":sum(any(n in names for n in row["tools"]) for row in rows),
         "discovery_json_bytes":len(json.dumps(tools,ensure_ascii=False,separators=(",",":")).encode("utf-8")),
         "actual_model_tokens":None,"live_verification":"NOT_PERFORMED",
         "note":"Inventory claims are not independently validated; exact mappings do not prove execution or permission."}
    if baseline is not None:
        before={t["name"] for t in discovery(baseline)}
        out["discovery_delta"]={"added":sorted(names-before),"removed":sorted(before-names),"unchanged":len(before&names)}
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--inventory",required=True)
    p.add_argument("--discovery",required=True)
    p.add_argument("--baseline")
    p.add_argument("--prefix",default="allegro.")
    a=p.parse_args()
    try:
        result=summarize(load(a.inventory),json.loads(load(a.discovery)),a.prefix,
              json.loads(load(a.baseline)) if a.baseline else None)
        print(json.dumps(result,ensure_ascii=True,indent=2))
    except (ValueError,TypeError,OSError,UnicodeError):
        print('{"status":"HOLD","reason":"invalid, incomplete or unreadable input"}')
        return 2
    return 0
if __name__=="__main__":
    raise SystemExit(main())
