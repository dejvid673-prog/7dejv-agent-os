#!/usr/bin/env python3
import json
from foundation_contracts import ROOT,load,catalogs,check_tool_registry,check_task,check_profile,create_profile,plan_action,ContractError
from foundation_readiness import profile_coverage,knowledge,decision

def main():
    try:
        roles,_,_,reg=catalogs()
        lookup=check_tool_registry(reg,roles)
        check_task(load(ROOT,"templates/foundation/task.example.json"))
        check_profile(load(ROOT,"templates/foundation/profile.example.json"))
        create_profile(**load(ROOT,"templates/foundation/factory-input.example.json"))
        p=profile_coverage(load(ROOT,"templates/foundation/profile.example.json"))
        if p["deployment"]!="HOLD":raise ContractError("fixture profile deployment must remain HOLD")
        if knowledge(load(ROOT,"templates/foundation/knowledge.example.json"),"2026-12-02")["status"]!="REVIEW_RECORD_CURRENT":raise ContractError("knowledge fixture mismatch")
        if decision(load(ROOT,"templates/foundation/decision.example.json"),"2026-12-02")["status"]!="REVIEW_RECORD_CURRENT":raise ContractError("decision fixture mismatch")
        d=plan_action(**load(ROOT,"templates/foundation/action.example.json"))
        if d["decision"]!="ELIGIBLE_FOR_RUNTIME_CHECK" or d["runtime_authorized"]:raise ContractError("fixture action gate mismatch")
        print(json.dumps({"status":"PASS","logical_tools":len(lookup),"operations":sum(len(x) for x in lookup.values()),"runtime":"UNVERIFIED"}))
        return 0
    except (ContractError,KeyError,TypeError,ValueError,OSError) as exc:
        print(json.dumps({"status":"BLOCKED","reason":str(exc)}));return 1
if __name__=="__main__":raise SystemExit(main())
