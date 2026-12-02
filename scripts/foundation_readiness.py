#!/usr/bin/env python3
"""Read-only profile coverage report and private record structural checks."""
import argparse
import json
from datetime import date
import re
from pathlib import Path
from foundation_contracts import ROOT,load,catalogs,check_profile,need,exact_fields,strings,identifier,text,ContractError

def profile_coverage(profile,root=ROOT):
    check_profile(profile,root)
    _,caps,_,_=catalogs(root)
    rows=[]
    for cid in profile["capability_ids"]:
        c=caps[cid]
        required=set(c["canonical_skills"])
        selected=required.intersection(profile["skill_ids"])
        rows.append({"id":cid,"catalog_status":c["status"],"selected_skills":sorted(selected),
                     "missing_canonical_skills":sorted(required-selected),
                     "source_coverage":"DECLARED" if required and selected==required else "HOLD",
                     "runtime":"UNVERIFIED"})
    return {"profile_id":profile["profile_id"],"capabilities":rows,
            "source_coverage":"DECLARED" if all(x["source_coverage"]=="DECLARED" for x in rows) else "HOLD",
            "runtime":"UNVERIFIED","deployment":"HOLD"}

def day(v):
    need(isinstance(v,str) and bool(re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}",v)),"date must be YYYY-MM-DD")
    try:return date.fromisoformat(v)
    except ValueError as exc:raise ContractError("invalid date") from exc

def knowledge(record,as_of,root=ROOT):
    exact_fields(record,("schema_version","id","domain","classification","record_type","statement","status","source_refs","owner_role","reviewed_by","review_due","supersedes","limitations"))
    now=day(as_of); roles,_,_,_=catalogs(root)
    need(type(record["schema_version"]) is int and record["schema_version"]==1 and identifier(record["id"]),"invalid record identity")
    need(record["domain"] in {x["id"] for x in load(root,"registry/capabilities.json")["domains"]},"unknown domain")
    need(record["owner_role"] in roles and text(record["statement"]),"missing owner or statement")
    need(record["classification"] in ("public","internal","confidential","restricted"),"invalid classification")
    need(record["record_type"] in ("fact","calculation","interpretation","hypothesis","decision","lesson"),"invalid record type")
    need(record["status"] in ("UNREVIEWED","VERIFIED","SUPERSEDED","RETRACTED"),"invalid status")
    need(strings(record["supersedes"],ids=True) and record["id"] not in record["supersedes"] and strings(record["limitations"]),"invalid relations or limitations")
    need(isinstance(record["source_refs"],list) and record["source_refs"],"missing source references")
    for s in record["source_refs"]:
        exact_fields(s,("locator","version","observed_at","sha256"))
        need(text(s["locator"]) and text(s["version"]) and day(s["observed_at"])<=now,"invalid or future source observation")
        need(s["sha256"] is None or isinstance(s["sha256"],str) and bool(re.fullmatch(r"[0-9a-f]{64}",s["sha256"])),"invalid source digest")
    need(record["reviewed_by"] is None or text(record["reviewed_by"]),"invalid reviewer")
    due=day(record["review_due"]) if record["review_due"] is not None else None
    if record["status"]=="VERIFIED":need(text(record["reviewed_by"]) and due is not None,"verified record requires reviewer and review date")
    state="INACTIVE" if record["status"] in ("SUPERSEDED","RETRACTED") else "HOLD" if record["status"]!="VERIFIED" or due<now else "REVIEW_RECORD_CURRENT"
    return {"status":state,"classification":record["classification"],"source_authenticity":"NOT_VERIFIED","publication_authorized":False}

def decision(record,as_of):
    exact_fields(record,("schema_version","id","scope","status","title","decision","rationale","alternatives","evidence_refs","approved_by","effective_at","supersedes","review_trigger"))
    now=day(as_of)
    need(type(record["schema_version"]) is int and record["schema_version"]==1 and identifier(record["id"]),"invalid decision identity")
    need(record["scope"] in ("global","project","exception"),"invalid scope")
    need(record["status"] in ("PROPOSED","APPROVED","SUPERSEDED","REJECTED"),"invalid decision status")
    need(all(text(record[k]) for k in ("title","decision","rationale","review_trigger")),"missing rationale or review trigger")
    need(strings(record["alternatives"]) and strings(record["evidence_refs"],1),"missing alternatives/evidence")
    need(strings(record["supersedes"],ids=True) and record["id"] not in record["supersedes"],"invalid supersedes relation")
    need(record["approved_by"] is None or text(record["approved_by"]),"invalid approver")
    effective=day(record["effective_at"]) if record["effective_at"] is not None else None
    if record["status"]=="APPROVED":need(text(record["approved_by"]) and effective is not None,"approved decision requires approver and date")
    state="INACTIVE" if record["status"] in ("SUPERSEDED","REJECTED") else "REVIEW_RECORD_CURRENT" if record["status"]=="APPROVED" and effective<=now else "HOLD"
    return {"status":state,"approval_authenticity":"NOT_VERIFIED","policy_change_authorized":False}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind",choices=("coverage","knowledge","decision"))
    parser.add_argument("input",type=Path);parser.add_argument("--as-of")
    a=parser.parse_args()
    try:
        d=json.loads(a.input.read_text(encoding="utf-8"))
        r=profile_coverage(d) if a.kind=="coverage" else knowledge(d,a.as_of) if a.kind=="knowledge" else decision(d,a.as_of)
        print(json.dumps(r,ensure_ascii=False,indent=2))
        return 1 if (r.get("status") in ("HOLD","INACTIVE") or r.get("source_coverage")=="HOLD") else 0
    except (ContractError,ValueError,TypeError,KeyError,OSError) as exc:
        print(json.dumps({"status":"BLOCKED","reason":str(exc)}));return 1
if __name__=="__main__":raise SystemExit(main())
