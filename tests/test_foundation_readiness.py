import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from foundation_contracts import load,ContractError,check_task
from foundation_readiness import profile_coverage,knowledge,decision

def p():return load(ROOT,"templates/foundation/profile.example.json")
def k():return load(ROOT,"templates/foundation/knowledge.example.json")
def d():return load(ROOT,"templates/foundation/decision.example.json")
class ReadinessTests(unittest.TestCase):
    def test_profile_not_deployed(self):
        r=profile_coverage(p());self.assertEqual(r["source_coverage"],"DECLARED");self.assertEqual(r["deployment"],"HOLD")
    def test_profile_gap(self):
        r=p();r["capability_ids"].append("fish-safety")
        self.assertEqual(profile_coverage(r)["source_coverage"],"HOLD")
    def test_profile_missing_skill(self):
        r=p();r["skill_ids"]=[]
        self.assertEqual(profile_coverage(r)["source_coverage"],"HOLD")
    def test_done_needs_evidence(self):
        t=load(ROOT,"templates/foundation/task.example.json");t["status"]="DONE"
        with self.assertRaises(ContractError):check_task(t)
    def test_knowledge_current(self):
        r=knowledge(k(),"2026-12-02")
        self.assertEqual(r["status"],"REVIEW_RECORD_CURRENT");self.assertFalse(r["publication_authorized"])
    def test_knowledge_expired(self):self.assertEqual(knowledge(k(),"2027-01-02")["status"],"HOLD")
    def test_knowledge_retracted(self):
        r=k();r["status"]="RETRACTED";self.assertEqual(knowledge(r,"2026-12-02")["status"],"INACTIVE")
    def test_knowledge_missing_review(self):
        r=k();r["reviewed_by"]=None
        with self.assertRaises(ContractError):knowledge(r,"2026-12-02")
    def test_knowledge_future_source(self):
        r=k();r["source_refs"][0]["observed_at"]="2027-01-01"
        with self.assertRaises(ContractError):knowledge(r,"2026-12-02")
    def test_knowledge_bad_date(self):
        r=k();r["review_due"]="2027-02-30"
        with self.assertRaises(ContractError):knowledge(r,"2026-12-02")
    def test_knowledge_self_supersession(self):
        r=k();r["supersedes"]=[r["id"]]
        with self.assertRaises(ContractError):knowledge(r,"2026-12-02")
    def test_decision_current_not_authority(self):
        r=decision(d(),"2026-12-02")
        self.assertEqual(r["status"],"REVIEW_RECORD_CURRENT");self.assertFalse(r["policy_change_authorized"])
    def test_decision_missing_approval(self):
        r=d();r["approved_by"]=None
        with self.assertRaises(ContractError):decision(r,"2026-12-02")
    def test_decision_future(self):
        r=d();r["effective_at"]="2027-01-01";self.assertEqual(decision(r,"2026-12-02")["status"],"HOLD")
    def test_decision_proposed(self):
        r=d();r["status"]="PROPOSED";self.assertEqual(decision(r,"2026-12-02")["status"],"HOLD")
    def test_decision_superseded(self):
        r=d();r["status"]="SUPERSEDED";self.assertEqual(decision(r,"2026-12-02")["status"],"INACTIVE")
