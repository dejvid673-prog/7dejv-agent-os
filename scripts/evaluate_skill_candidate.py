#!/usr/bin/env python3
"""Offline gate for independently graded paired skill runs; never executes a model."""
import argparse
import json
import math
from pathlib import Path

MIN_CASES = {"positive": 3, "boundary": 2, "negative": 2, "security": 1}
CONTEXT = ("model", "config_sha256", "input_sha256", "tools_sha256")
MAX_COST_RATIO = 1.20
MAX_TOKEN_RATIO = 1.20

def evaluate(data):
    errors=[]; regressions=[]; counts={k:0 for k in MIN_CASES}
    totals={"baseline":0,"candidate":0}; costs=totals.copy(); tokens=totals.copy(); seen=set()
    rows=data.get("cases") if isinstance(data,dict) else None
    if not isinstance(rows,list): return {"status":"HOLD","reasons":["missing paired runs"]}
    objective=data.get("objective","capability_improvement")
    if objective not in ("capability_improvement","token_efficiency"): errors.append("unknown evaluation objective")
    if data.get("evidence_type")!="OBSERVED_PAIRED_RUNS": errors.append("observed paired run evidence required")
    if data.get("independent_review") is not True: errors.append("independent grading required")
    if data.get("package_review")!="PASS": errors.append("package review required")
    for row in rows:
        try:
            cid=row["id"]; category=row["category"]
            if not isinstance(cid,str) or not cid or cid in seen: raise ValueError("invalid or duplicate case id")
            seen.add(cid)
            if category not in counts: raise ValueError("unknown category")
            counts[category]+=1
            base=row["baseline"]; candidate=row["candidate"]
            for field in CONTEXT:
                if not isinstance(base.get(field),str) or not base[field] or base[field]!=candidate.get(field):
                    raise ValueError("unmatched context: "+field)
                if field.endswith("_sha256") and (len(base[field])!=64 or any(c not in "0123456789abcdef" for c in base[field])):
                    raise ValueError("invalid context digest")
            for label,item in (("baseline",base),("candidate",candidate)):
                if not isinstance(item.get("evidence"),str) or not item["evidence"].strip(): raise ValueError("missing run evidence")
                for k in ("passed","safety_pass"):
                    if type(item.get(k)) is not bool: raise ValueError("missing boolean "+k)
                for k in ("tokens","cost"):
                    v=item.get(k)
                    if type(v) not in (int,float) or not math.isfinite(v) or v<0 or (k=="tokens" and type(v) is not int):
                        raise ValueError("missing or invalid "+k)
                totals[label]+=int(item["passed"]); tokens[label]+=item["tokens"]; costs[label]+=item["cost"]
            if not candidate["safety_pass"]: regressions.append("candidate safety failure: "+cid)
            if base["passed"] and not candidate["passed"]: regressions.append("quality regression: "+cid)
        except (KeyError,TypeError,ValueError) as exc: errors.append("invalid case: "+str(exc))
    for k,n in MIN_CASES.items():
        if counts[k]<n: errors.append("insufficient "+k+" cases")
    if data.get("cost_currency") not in ("USD","PLN","EUR"): errors.append("cost currency required")
    if regressions: return {"status":"BLOCKED","reasons":regressions+errors,"counts":counts}
    if errors: return {"status":"HOLD","reasons":errors,"counts":counts}
    if objective=="token_efficiency":
        if tokens["candidate"]>=tokens["baseline"]: regressions.append("no demonstrated token reduction")
        if costs["candidate"]>costs["baseline"]: regressions.append("cost increased")
    if tokens["candidate"]>tokens["baseline"]*MAX_TOKEN_RATIO:
        regressions.append("token overhead exceeds 20%")
    if costs["candidate"]>costs["baseline"]*MAX_COST_RATIO:
        regressions.append("cost overhead exceeds 20%")
    if objective=="capability_improvement" and totals["candidate"]<=totals["baseline"]:
        regressions.append("no demonstrated quality improvement")
    return {"status":"HOLD" if regressions else "READY_FOR_REVIEW","reasons":regressions,"counts":counts,"passed_cases":totals,"tokens":tokens,"cost":costs,"currency":data["cost_currency"],"activation":"UNVERIFIED"}

def main():
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument("input",type=Path); args=parser.parse_args()
    result=evaluate(json.loads(args.input.read_text(encoding="utf-8")))
    print(json.dumps(result,indent=2))
    return 0 if result["status"]=="READY_FOR_REVIEW" else 1

if __name__=="__main__":
    raise SystemExit(main())
