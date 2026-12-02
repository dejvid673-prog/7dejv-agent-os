#!/usr/bin/env python3
"""Offline review gate for independently graded paired skill runs; never executes a model."""
import argparse
import json
import math
import statistics
from pathlib import Path

MIN_CASES = {"positive": 3, "boundary": 2, "negative": 2, "security": 1}
CONTEXT = ("model", "config_sha256", "input_sha256", "tools_sha256")
MAX_COST_RATIO = 1.20
MAX_TOKEN_RATIO = 1.20
MIN_EFFICIENCY_TOKEN_SAVING = 0.15
MAX_EFFICIENCY_LATENCY_RATIO = 1.05


def digest(value):
    return isinstance(value, str) and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


def p95(values):
    return sorted(values)[math.ceil(len(values) * .95) - 1]


def evaluate(data):
    errors=[]; regressions=[]; counts={k:0 for k in MIN_CASES}
    totals={"baseline":0,"candidate":0}; costs=totals.copy(); tokens=totals.copy()
    elapsed={"baseline":[],"candidate":[]}; seen=set(); evidence_seen=set()
    rows=data.get("cases") if isinstance(data,dict) else None
    if not isinstance(rows,list):
        return {"status":"HOLD","reasons":["missing paired runs"]}
    objective=data.get("objective","quality")
    if objective not in ("quality","efficiency"):
        return {"status":"HOLD","reasons":["invalid evaluation objective"]}
    efficiency=objective=="efficiency"
    revisions={label:data.get(label+"_skill_sha256") for label in totals}
    if efficiency and (not all(digest(x) for x in revisions.values()) or revisions["baseline"]==revisions["candidate"]):
        errors.append("distinct pinned baseline and candidate skill/package digests required")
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
            if not isinstance(base,dict) or not isinstance(candidate,dict):
                raise ValueError("invalid run record")
            # A reported safety/correctness failure must not be hidden by missing metrics.
            if candidate.get("safety_pass") is False:
                regressions.append("candidate safety failure: "+cid)
            if base.get("passed") is True and candidate.get("passed") is False:
                regressions.append("quality regression: "+cid)
            for field in CONTEXT:
                if not isinstance(base.get(field),str) or not base[field] or base[field]!=candidate.get(field):
                    raise ValueError("unmatched context: "+field)
                if field.endswith("_sha256") and not digest(base[field]):
                    raise ValueError("invalid context digest")
            for label,item in (("baseline",base),("candidate",candidate)):
                evidence=item.get("evidence")
                if not isinstance(evidence,str) or not evidence.strip(): raise ValueError("missing run evidence")
                for k in ("passed","safety_pass"):
                    if type(item.get(k)) is not bool: raise ValueError("missing boolean "+k)
                for k in ("tokens","cost"):
                    v=item.get(k)
                    if type(v) not in (int,float) or not math.isfinite(v) or v<0 or (k=="tokens" and type(v) is not int):
                        raise ValueError("missing or invalid "+k)
                if efficiency:
                    if not digest(item.get("skill_sha256")) or item["skill_sha256"]!=revisions[label]:
                        raise ValueError("unmatched skill revision")
                    if evidence in evidence_seen: raise ValueError("reused efficiency run evidence locator")
                    evidence_seen.add(evidence)
                    duration=item.get("elapsed_ms")
                    if type(duration) not in (int,float) or not math.isfinite(duration) or duration<=0:
                        raise ValueError("missing or invalid elapsed_ms")
                    elapsed[label].append(duration)
                totals[label]+=int(item["passed"]); tokens[label]+=item["tokens"]; costs[label]+=item["cost"]
            if efficiency and (not base["passed"] or not base["safety_pass"] or not candidate["passed"]):
                errors.append("efficiency requires successful safe matched runs: "+cid)
        except (KeyError,TypeError,ValueError) as exc: errors.append("invalid case: "+str(exc))
    for k,n in MIN_CASES.items():
        if counts[k]<n: errors.append("insufficient "+k+" cases")
    if data.get("cost_currency") not in ("USD","PLN","EUR"): errors.append("cost currency required")
    if regressions: return {"status":"BLOCKED","reasons":regressions+errors,"counts":counts}
    if errors: return {"status":"HOLD","reasons":errors,"counts":counts}
    latency=None
    if efficiency:
        latency={label:{"median_ms":statistics.median(values),"p95_ms":p95(values)}
                 for label,values in elapsed.items()}
        if tokens["baseline"]<=0 or tokens["candidate"]>tokens["baseline"]*(1-MIN_EFFICIENCY_TOKEN_SAVING):
            regressions.append("measured token saving below 15%")
        if costs["candidate"]>costs["baseline"]:
            regressions.append("cost increased")
        for metric in ("median_ms","p95_ms"):
            if latency["candidate"][metric]>latency["baseline"][metric]*MAX_EFFICIENCY_LATENCY_RATIO:
                regressions.append("latency regression exceeds 5%: "+metric)
    else:
        if tokens["candidate"]>tokens["baseline"]*MAX_TOKEN_RATIO:
            regressions.append("token overhead exceeds 20%")
        if costs["candidate"]>costs["baseline"]*MAX_COST_RATIO:
            regressions.append("cost overhead exceeds 20%")
        if totals["candidate"]<=totals["baseline"]:
            regressions.append("no demonstrated quality improvement")
    return {"status":"HOLD" if regressions else "READY_FOR_REVIEW","objective":objective,
            "reasons":regressions,"counts":counts,"passed_cases":totals,"tokens":tokens,
            "cost":costs,"currency":data["cost_currency"],"latency":latency,
            "activation":"UNVERIFIED","evidence_authenticity":"REQUIRES_INDEPENDENT_REVIEW"}


def main():
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument("input",type=Path); args=parser.parse_args()
    result=evaluate(json.loads(args.input.read_text(encoding="utf-8")))
    print(json.dumps(result,indent=2))
    return 0 if result["status"]=="READY_FOR_REVIEW" else 1


if __name__=="__main__":
    raise SystemExit(main())
