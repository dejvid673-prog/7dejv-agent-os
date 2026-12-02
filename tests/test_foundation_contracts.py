import copy
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from foundation_contracts import *

def task():return load(ROOT,"templates/foundation/task.example.json")
def profile():return load(ROOT,"templates/foundation/profile.example.json")
def action():return load(ROOT,"templates/foundation/action.example.json")
def reviewed():
    t=task();t["status"]="VERIFY"
    r={"contract_version":2,"task_id":t["id"],"task_sha256":hash_record(t),"worker":t["owner"],"reviewer":"fixture-reviewer","review_status":"PASS","summary":"synthetic fixture only","criteria":[{"criterion":t["acceptance_criteria"][0],"status":"PASS","evidence":[{"kind":"test","locator":"fixture://test","observation":"synthetic","sha256":None}]}],"blockers":[],"changed_paths":[],"next_action":"review actual evidence","usage":{"currency":"PLN","cost_minor":0,"tokens":100,"elapsed_seconds":2,"attempt":1}}
    return t,r
class FoundationTests(unittest.TestCase):
    def test_examples(self):check_task(task());check_profile(profile())
    def test_factory(self):
        p=create_profile(**load(ROOT,"templates/foundation/factory-input.example.json"))
        self.assertEqual(p["skill_ids"],["7dejv-catalog-router"])
        self.assertEqual(p["runtime_activation"],"UNVERIFIED")
    def test_legacy_rejected_by_v2_gate(self):
        t=task();del t["contract_version"]
        with self.assertRaises(ContractError):check_task(t)
    def test_unknown_capability(self):
        t=task();t["capability_ids"]=["unknown"]
        with self.assertRaises(ContractError):check_task(t)
    def test_task_no_owner(self):
        t=task();t["owner"]=None
        with self.assertRaises(ContractError):check_task(t)
    def test_blocker_reason(self):
        t=task();t["status"]="BLOCKED"
        with self.assertRaises(ContractError):check_task(t)
    def test_duplicate_criteria(self):
        t=task();t["acceptance_criteria"]*=2
        with self.assertRaises(ContractError):check_task(t)
    def test_graph(self):
        t=task();p=task();p["id"]="parent";p["status"]="DONE";p["evidence"]=["fixture://evidence"];t["depends_on"]=["parent"]
        self.assertEqual(len(check_graph([t,p])),2)
    def test_graph_unfinished(self):
        t=task();p=task();p["id"]="parent";p["status"]="BACKLOG";t["depends_on"]=["parent"]
        with self.assertRaises(ContractError):check_graph([t,p])
    def test_graph_cycle(self):
        t=task();p=task();p["id"]="parent";t["depends_on"]=["parent"];p["depends_on"]=[t["id"]]
        with self.assertRaises(ContractError):check_graph([t,p])
    def test_graph_missing_parent(self):
        t=task();t["depends_on"]=["parent"]
        with self.assertRaises(ContractError):check_graph([t])
    def test_transition(self):
        self.assertTrue(check_transition("VERIFY","PASSED",review_eligible=True))
        with self.assertRaises(ContractError):check_transition("IN_PROGRESS","DONE")
        with self.assertRaises(ContractError):check_transition("VERIFY","PASSED")
        with self.assertRaises(ContractError):check_transition("CLAIMED","BACKLOG")
    def test_profile_noncanonical(self):
        p=profile();p["skill_ids"].append("7dejv-sales-opportunity-audit")
        with self.assertRaises(ContractError):check_profile(p)
    def test_profile_unrelated_skill(self):
        p=profile();p["skill_ids"].append("7dejv-product-copy-skill")
        with self.assertRaises(ContractError):check_profile(p)
    def test_profile_role_scope(self):
        p=profile();p["tool_grants"].append("finance:post-transaction")
        with self.assertRaises(ContractError):check_profile(p)
    def test_action_eligible(self):
        r=plan_action(**action());self.assertEqual(r["decision"],"ELIGIBLE_FOR_RUNTIME_CHECK");self.assertFalse(r["runtime_authorized"])
    def test_action_unknown(self):
        d=action();d["operation"]="invented"
        self.assertEqual(plan_action(**d)["decision"],"DENY")
    def test_action_missing_grant(self):
        d=action();d["profile"]["tool_grants"]=[]
        self.assertEqual(plan_action(**d)["decision"],"DENY")
    def test_action_wrong_owner(self):
        d=action();d["task"]["owner"]="other"
        self.assertEqual(plan_action(**d)["decision"],"DENY")
    def test_action_scope(self):
        d=action();d["target"]="repo:other/other"
        self.assertEqual(plan_action(**d)["decision"],"DENY")
    def test_action_unknown_cost(self):
        d=action();d["estimate"]["cost_minor"]=None
        self.assertEqual(plan_action(**d)["decision"],"DENY")
    def test_action_currency(self):
        d=action();d["estimate"]["currency"]="USD"
        self.assertEqual(plan_action(**d)["decision"],"DENY")
    def test_action_budget(self):
        d=action();d["estimate"]["cost_minor"]=1
        self.assertEqual(plan_action(**d)["decision"],"DENY")
    def test_action_attempt(self):
        d=action();d["estimate"]["attempt"]=d["spent"]["attempt"]=3
        self.assertEqual(plan_action(**d)["decision"],"DENY")
    def test_action_external(self):
        d=action();d["profile"]["tool_grants"]=["native-kanban:dispatch"];d["tool"]="native-kanban";d["operation"]="dispatch"
        r=plan_action(**d);self.assertEqual(r["decision"],"APPROVAL_REQUIRED");self.assertFalse(r["runtime_authorized"])
    def test_registry_unsafe(self):
        roles,_,_,r=catalogs();r["tools"][0]["operations"][2]["approval_required"]=False
        with self.assertRaises(ContractError):check_tool_registry(r,roles)
    def test_result_eligible_only(self):
        t,r=reviewed();x=check_result(t,r);self.assertEqual(x["status"],"REVIEW_ELIGIBLE");self.assertEqual(x["evidence_authenticity"],"NOT_VERIFIED")
    def test_result_stale(self):
        t,r=reviewed();t["revision"]+=1
        with self.assertRaises(ContractError):check_result(t,r)
    def test_result_self_review(self):
        t,r=reviewed();r["reviewer"]=r["worker"]
        with self.assertRaises(ContractError):check_result(t,r)
    def test_result_missing_evidence(self):
        t,r=reviewed();r["criteria"][0]["evidence"]=[]
        with self.assertRaises(ContractError):check_result(t,r)
    def test_result_failed_criterion(self):
        t,r=reviewed();r["criteria"][0]["status"]="FAIL"
        with self.assertRaises(ContractError):check_result(t,r)
    def test_result_unknown_usage(self):
        t,r=reviewed();r["usage"]["cost_minor"]=None
        with self.assertRaises(ContractError):check_result(t,r)
    def test_result_actual_budget(self):
        t,r=reviewed();r["usage"]["tokens"]=12001
        with self.assertRaises(ContractError):check_result(t,r)
