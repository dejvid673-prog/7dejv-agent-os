#!/usr/bin/env python3
"""Offline contract checks. Never invokes a tool, model, board or external system."""
import argparse
import hashlib
import json
import re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ID=re.compile(r"^[a-z0-9][a-z0-9-]*$")
STATES={"BACKLOG","CLAIMED","IN_PROGRESS","VERIFY","PASSED","DONE","BLOCKED"}
ACTIVE={"CLAIMED","IN_PROGRESS","VERIFY","PASSED","DONE"}
EFFECTS={"read","draft","external-write","spend","destructive"}
TRANSITIONS={
 "BACKLOG":{"CLAIMED","BLOCKED"},
 "CLAIMED":{"IN_PROGRESS","BACKLOG","BLOCKED"},
 "IN_PROGRESS":{"VERIFY","BLOCKED"},
 "VERIFY":{"PASSED","IN_PROGRESS","BLOCKED"},
 "PASSED":{"DONE","VERIFY","BLOCKED"},
 "BLOCKED":{"BACKLOG"},
 "DONE":set()}
class ContractError(ValueError):pass

def need(ok,message):
    if not ok: raise ContractError(message)
def load(root,p):
    return json.loads((root/p).read_text(encoding="utf-8"))
def text(v):return isinstance(v,str) and bool(v.strip())
def identifier(v):return isinstance(v,str) and bool(ID.fullmatch(v))
def uint(v,minimum=0):return type(v) is int and v>=minimum
def strings(v,minimum=0,ids=False):
    return isinstance(v,list) and len(v)>=minimum and all(identifier(x) if ids else text(x) for x in v) and len(set(v))==len(v)
def exact_fields(data,required,optional=()):
    need(isinstance(data,dict),"record must be an object")
    need(set(required)<=set(data)<=set(required)|set(optional),"missing or unknown record fields")
def hash_record(record):
    return hashlib.sha256(json.dumps(record,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode("utf-8")).hexdigest()
def check_budget(b):
    exact_fields(b,("currency","max_cost_minor","max_tokens","max_runtime_seconds","max_attempts"))
    need(b["currency"] in ("PLN","USD","EUR"),"unsupported currency")
    for k in ("max_cost_minor","max_tokens"):need(uint(b[k]),"invalid budget "+k)
    for k in ("max_runtime_seconds","max_attempts"):need(uint(b[k],1),"invalid budget "+k)
def catalogs(root=ROOT):
    c=load(root,"registry/capabilities.json")
    s=load(root,"registry/skills.json")["skills"]
    t=load(root,"registry/tool-contracts.json")
    return ({x["id"]:x for x in c["roles"]},{x["id"]:x for x in c["requirements"]},{x["name"]:x for x in s},t)
def check_tool_registry(reg,roles):
    exact_fields(reg,("schema_version","status","default","tools"))
    need(reg["schema_version"]==1 and reg["status"]=="DESIGN_ONLY" and reg["default"]=="DENY","tool registry is not deny-default design")
    need(isinstance(reg["tools"],list) and reg["tools"],"empty tool registry")
    found={}
    for t in reg["tools"]:
        exact_fields(t,("id","title","binding_state","operations"))
        need(identifier(t["id"]) and t["id"] not in found,"invalid/duplicate tool")
        need(text(t["title"]) and t["binding_state"] in ("UNVERIFIED","CLI_HELP_OBSERVED"),"unsupported tool binding")
        need(isinstance(t["operations"],list) and t["operations"],"empty operations")
        found[t["id"]]={}
        for o in t["operations"]:
            exact_fields(o,("id","effect","eligible_roles","approval_required"))
            need(identifier(o["id"]) and o["id"] not in found[t["id"]],"invalid/duplicate operation")
            need(o["effect"] in EFFECTS,"unknown effect")
            need(strings(o["eligible_roles"],1,True) and set(o["eligible_roles"])<=set(roles),"unknown/invalid role")
            need(type(o["approval_required"]) is bool and o["approval_required"]==(o["effect"] not in ("read","draft")),"external/destructive action without approval")
            found[t["id"]][o["id"]]=o
    return found
def check_task(task,root=ROOT):
    required=("id","title","status","owner","repository","branch","goal","scope","acceptance_criteria","evidence","contract_version","revision","priority","depends_on","capability_ids","resource_scope","budget")
    exact_fields(task,required,("blocked_reason","handoff_to"))
    need(task["contract_version"]==2 and uint(task["revision"],1),"task v2/revision required")
    need(identifier(task["id"]) and all(text(task[x]) for x in ("title","repository","goal")),"invalid task identity")
    need(task["status"] in STATES and task["priority"] in ("P0","P1","P2"),"invalid status or priority")
    need(task["owner"] is None or identifier(task["owner"]),"invalid owner")
    need(task["branch"] is None or text(task["branch"]),"invalid branch")
    if task["status"] in ACTIVE:need(identifier(task["owner"]),"active task needs owner")
    if task["status"]=="BLOCKED":need(text(task.get("blocked_reason")),"blocked task needs reason")
    if "handoff_to" in task:need(task["handoff_to"] is None or identifier(task["handoff_to"]),"invalid handoff")
    for k in ("scope","acceptance_criteria","resource_scope"):need(strings(task[k],1),"invalid "+k)
    need(strings(task["evidence"]),"invalid evidence references")
    if task["status"] in ("PASSED","DONE"):need(bool(task["evidence"]),"passed or done task needs evidence references")
    need(strings(task["depends_on"],ids=True) and task["id"] not in task["depends_on"],"invalid dependencies")
    _,caps,_,_=catalogs(root)
    need(strings(task["capability_ids"],1,True) and set(task["capability_ids"])<=set(caps),"unknown capability")
    check_budget(task["budget"])
    return task
def check_graph(tasks,root=ROOT):
    need(isinstance(tasks,list) and bool(tasks),"missing task graph")
    byid={}
    for t in tasks:
        check_task(t,root)
        need(t["id"] not in byid,"duplicate task id")
        byid[t["id"]]=t
    for t in tasks:
        need(set(t["depends_on"])<=set(byid),"missing parent")
    # Kahn's algorithm avoids recursion overflow on a deep graph.
    parents={k:set(v["depends_on"]) for k,v in byid.items()}
    todo=[k for k,p in parents.items() if not p]; visited=set()
    while todo:
        n=todo.pop();visited.add(n)
        for k,edges in parents.items():
            if n in edges:
                edges.remove(n)
                if not edges and k not in visited:todo.append(k)
    need(len(visited)==len(byid),"dependency cycle")
    for t in tasks:
        if t["status"] in ACTIVE:
            need(all(byid[x]["status"]=="DONE" for x in t["depends_on"]),"active task has unfinished dependency")
    return byid
def check_transition(old,new,review_eligible=False,release=False):
    need(old in TRANSITIONS and new in TRANSITIONS[old],"illegal status transition")
    if new in ("PASSED","DONE"):need(review_eligible is True,"review evidence required")
    if old=="CLAIMED" and new=="BACKLOG":need(release is True,"owner release required")
    return True
def check_profile(p,root=ROOT):
    exact_fields(p,("contract_version","profile_id","role_id","state","capability_ids","skill_ids","tool_grants","budget","model_policy","runtime_activation"))
    roles,caps,skills,tools=catalogs(root)
    need(type(p["contract_version"]) is int and p["contract_version"]==1 and identifier(p["profile_id"]),"invalid profile")
    need(p["state"]=="DRAFT" and p["runtime_activation"]=="UNVERIFIED","profile is design only")
    need(p["role_id"] in roles and p["model_policy"]=="deterministic-first","unknown role or model policy")
    need(strings(p["capability_ids"],1,True) and set(p["capability_ids"])<=set(caps),"unknown capability")
    need(strings(p["skill_ids"],ids=True) and set(p["skill_ids"])<=set(skills),"unknown/noncanonical skill")
    supported={s for cid in p["capability_ids"] for s in caps[cid]["canonical_skills"]}
    need(set(p["skill_ids"])<=supported,"skill outside declared capabilities")
    # Any role can request a shared requirement, but tool grants remain role-scoped.
    lookup=check_tool_registry(tools,roles)
    need(strings(p["tool_grants"]),"invalid grants")
    for grant in p["tool_grants"]:
        parts=grant.split(":")
        need(len(parts)==2 and parts[0] in lookup and parts[1] in lookup[parts[0]],"unknown grant")
        need(p["role_id"] in lookup[parts[0]][parts[1]]["eligible_roles"],"grant outside role policy")
    check_budget(p["budget"])
    return p
def create_profile(profile_id,role_id,capability_ids,tool_grants,budget,root=ROOT):
    roles,caps,skills,tools=catalogs(root)
    need(strings(capability_ids,1,True) and set(capability_ids)<=set(caps),"unknown capability")
    p={"contract_version":1,"profile_id":profile_id,"role_id":role_id,"state":"DRAFT",
       "capability_ids":capability_ids,"skill_ids":sorted({s for cid in capability_ids for s in caps[cid]["canonical_skills"]}),
       "tool_grants":tool_grants,"budget":budget,"model_policy":"deterministic-first","runtime_activation":"UNVERIFIED"}
    return check_profile(p,root)
def plan_action(profile,task,tool,operation,target,estimate,spent,root=ROOT):
    # No approval token or dispatch path exists here. Even an eligible result is not authorization.
    try:
        check_profile(profile,root);check_task(task,root)
        roles,_,_,reg=catalogs(root); lookup=check_tool_registry(reg,roles)
        need(task["status"] in ("CLAIMED","IN_PROGRESS"),"task is not executing")
        need(task["owner"]==profile["profile_id"],"wrong task owner")
        need(set(task["capability_ids"])<=set(profile["capability_ids"]),"task outside profile capabilities")
        need(tool in lookup and operation in lookup[tool],"unknown tool operation")
        op=lookup[tool][operation]
        need(tool+":"+operation in profile["tool_grants"],"missing explicit grant")
        need(target in task["resource_scope"],"target outside exact resource scope")
        for record in (estimate,spent):
            exact_fields(record,("currency","cost_minor","tokens","elapsed_seconds","attempt"))
            need(record["currency"]==task["budget"]["currency"]==profile["budget"]["currency"],"currency mismatch")
            need(all(uint(record[k]) for k in ("cost_minor","tokens","elapsed_seconds")) and uint(record["attempt"],1),"unknown or invalid usage")
        need(estimate["attempt"]==spent["attempt"],"attempt mismatch")
        for b in (task["budget"],profile["budget"]):
            for k,lim in (("cost_minor","max_cost_minor"),("tokens","max_tokens"),("elapsed_seconds","max_runtime_seconds")):
                need(estimate[k]+spent[k]<=b[lim],"budget exceeded: "+k)
            need(spent["attempt"]<=b["max_attempts"],"attempt cap exceeded")
        if op["approval_required"]:
            return {"decision":"APPROVAL_REQUIRED","reason":"external effect; approval and runtime enforcement required","runtime_authorized":False}
        return {"decision":"ELIGIBLE_FOR_RUNTIME_CHECK","reason":"offline scope and budget checks passed; verify actual binding and authorization","runtime_authorized":False}
    except (ContractError,TypeError,KeyError) as exc:
        return {"decision":"DENY","reason":str(exc),"runtime_authorized":False}
def check_result(task,result,root=ROOT):
    check_task(task,root)
    exact_fields(result,("contract_version","task_id","task_sha256","worker","reviewer","review_status","summary","criteria","blockers","changed_paths","next_action","usage"))
    need(result["contract_version"]==2 and result["task_id"]==task["id"] and result["task_sha256"]==hash_record(task),"stale or different task revision")
    need(identifier(result["worker"]) and result["worker"]==task["owner"],"worker mismatch")
    need(identifier(result["reviewer"]) and result["reviewer"]!=result["worker"],"independent reviewer required")
    need(result["review_status"] in ("PASS","HOLD","BLOCKED") and text(result["summary"]) and text(result["next_action"]),"invalid result status")
    need(strings(result["blockers"]) and strings(result["changed_paths"]),"invalid result lists")
    need(isinstance(result["criteria"],list),"criteria must be list")
    seen=set()
    for c in result["criteria"]:
        exact_fields(c,("criterion","status","evidence"))
        need(c["criterion"] in task["acceptance_criteria"] and c["criterion"] not in seen,"unknown/duplicate criterion")
        seen.add(c["criterion"])
        need(c["status"] in ("PASS","FAIL","HOLD") and isinstance(c["evidence"],list),"invalid criterion")
        for e in c["evidence"]:
            exact_fields(e,("kind","locator","observation","sha256"))
            need(e["kind"] in ("test","ci","runtime-log","artifact","source","audit") and text(e["locator"]) and text(e["observation"]),"missing evidence locator or observation")
            need(e["sha256"] is None or isinstance(e["sha256"],str) and re.fullmatch(r"[0-9a-f]{64}",e["sha256"]),"invalid evidence digest")
        if c["status"]=="PASS":need(bool(c["evidence"]),"passed criterion lacks evidence")
    need(seen==set(task["acceptance_criteria"]),"missing criteria")
    u=result["usage"]; exact_fields(u,("currency","cost_minor","tokens","elapsed_seconds","attempt"))
    need(u["currency"]==task["budget"]["currency"] and uint(u["elapsed_seconds"]) and uint(u["attempt"],1),"invalid usage record")
    for k in ("cost_minor","tokens"):need(u[k] is None or uint(u[k]),"invalid "+k)
    if result["review_status"]=="PASS":
        need(task["status"] in ("VERIFY","PASSED"),"result not at review boundary")
        need(not result["blockers"] and all(c["status"]=="PASS" for c in result["criteria"]),"failed criterion or blocker")
        need(u["cost_minor"] is not None and u["tokens"] is not None,"unknown usage prevents PASS")
        for k,lim in (("cost_minor","max_cost_minor"),("tokens","max_tokens"),("elapsed_seconds","max_runtime_seconds"),("attempt","max_attempts")):
            need(u[k]<=task["budget"][lim],"actual budget exceeded: "+k)
    return {"status":"REVIEW_ELIGIBLE" if result["review_status"]=="PASS" else result["review_status"],"evidence_authenticity":"NOT_VERIFIED","runtime_authorized":False}
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind",choices=("task","graph","profile","result","action","factory"))
    parser.add_argument("input",type=Path);args=parser.parse_args()
    try:
        d=json.loads(args.input.read_text(encoding="utf-8"))
        if args.kind=="task":check_task(d);r={"status":"STRUCTURAL_PASS"}
        elif args.kind=="graph":check_graph(d);r={"status":"STRUCTURAL_PASS"}
        elif args.kind=="profile":check_profile(d);r={"status":"STRUCTURAL_PASS"}
        elif args.kind=="result":r=check_result(d["task"],d["result"])
        elif args.kind=="action":r=plan_action(**d)
        else:r=create_profile(**d)
        print(json.dumps(r,ensure_ascii=False,indent=2))
        return 1 if r.get("decision")=="DENY" or r.get("status") in ("HOLD","BLOCKED") else 0
    except (ContractError,KeyError,TypeError,ValueError,OSError) as exc:
        print(json.dumps({"status":"BLOCKED","reason":str(exc)}));return 1
if __name__=="__main__":raise SystemExit(main())
