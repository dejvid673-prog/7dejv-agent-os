import copy
import json
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from evaluate_skill_candidate import evaluate
from validate_upstream_registry import validate

def fixture():
    # Synthetic test data ONLY; no actual model run is implied.
    cases=[]
    for i,category in enumerate(["positive"]*3+["boundary"]*2+["negative"]*2+["security"]):
        base={"model":"fixture","config_sha256":"a"*64,"input_sha256":format(i,"064x"),"tools_sha256":"b"*64,"evidence":"synthetic fixture","passed":i!=0,"safety_pass":True,"tokens":100,"cost":0}
        cand=dict(base,passed=True)
        cases.append({"id":str(i),"category":category,"baseline":base,"candidate":cand})
    return {"evidence_type":"OBSERVED_PAIRED_RUNS","independent_review":True,"package_review":"PASS","cost_currency":"USD","cases":cases}

class GateTests(unittest.TestCase):
    def test_improvement(self):self.assertEqual(evaluate(fixture())["status"],"READY_FOR_REVIEW")
    def test_unobserved(self):
        d=fixture();d["evidence_type"]="FIXTURE";self.assertEqual(evaluate(d)["status"],"HOLD")
    def test_safety(self):
        d=fixture();d["cases"][-1]["candidate"]["safety_pass"]=False;self.assertEqual(evaluate(d)["status"],"BLOCKED")
    def test_regression(self):
        d=fixture();d["cases"][1]["candidate"]["passed"]=False;self.assertEqual(evaluate(d)["status"],"BLOCKED")
    def test_no_gain(self):
        d=fixture();d["cases"][0]["candidate"]["passed"]=False;self.assertEqual(evaluate(d)["status"],"HOLD")
    def test_cost(self):
        d=fixture();d["cases"][0]["candidate"]["cost"]=1;self.assertEqual(evaluate(d)["status"],"HOLD")
    def test_tokens(self):
        d=fixture();d["cases"][0]["candidate"]["tokens"]=300;self.assertEqual(evaluate(d)["status"],"HOLD")
    def test_unmatched_context(self):
        d=fixture();d["cases"][0]["candidate"]["model"]="different";self.assertEqual(evaluate(d)["status"],"HOLD")
    def test_missing_cost(self):
        d=fixture();del d["cases"][0]["candidate"]["cost"];self.assertEqual(evaluate(d)["status"],"HOLD")
    def test_coverage(self):
        d=fixture();d["cases"].pop();self.assertEqual(evaluate(d)["status"],"HOLD")
    def test_duplicate(self):
        d=fixture();d["cases"].append(copy.deepcopy(d["cases"][0]));self.assertEqual(evaluate(d)["status"],"HOLD")
    def test_registry(self):
        d=json.loads((ROOT/"candidates/upstream/registry.json").read_text(encoding="utf-8"));self.assertEqual(validate(d),[])
    def test_blocked_upstream(self):
        d=json.loads((ROOT/"candidates/upstream/registry.json").read_text(encoding="utf-8"))
        next(c for c in d["candidates"] if c["upstream_security"]=="CRITICAL")["status"]="HOLD"
        self.assertTrue(validate(d))
