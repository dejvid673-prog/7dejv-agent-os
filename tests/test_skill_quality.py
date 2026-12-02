import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import validate_repository as v
from evaluate_skill_candidate import evaluate
from test_skill_intake import fixture


def efficiency_fixture():
    # Synthetic inputs test the gate only; not observed evaluation evidence.
    d=fixture()
    d.update(objective="efficiency",baseline_skill_sha256="c"*64,candidate_skill_sha256="d"*64)
    for i,row in enumerate(d["cases"]):
        for label,sha in (("baseline","c"*64),("candidate","d"*64)):
            row[label].update(passed=True,evidence=f"fixture/{i}/{label}",skill_sha256=sha,elapsed_ms=1000)
        row["candidate"]["tokens"]=80
    return d


class EfficiencyTests(unittest.TestCase):
    def test_equal_quality_less_tokens(self):
        r=evaluate(efficiency_fixture())
        self.assertEqual(r["status"],"READY_FOR_REVIEW")
        self.assertEqual(r["activation"],"UNVERIFIED")
        self.assertEqual(r["evidence_authenticity"],"REQUIRES_INDEPENDENT_REVIEW")
    def test_no_saving(self):
        d=efficiency_fixture()
        for row in d["cases"]: row["candidate"]["tokens"]=100
        self.assertEqual(evaluate(d)["status"],"HOLD")
    def test_latency_regression(self):
        d=efficiency_fixture(); d["cases"][0]["candidate"]["elapsed_ms"]=2000
        self.assertEqual(evaluate(d)["status"],"HOLD")
    def test_cost_regression(self):
        d=efficiency_fixture(); d["cases"][0]["candidate"]["cost"]=1
        self.assertEqual(evaluate(d)["status"],"HOLD")
    def test_safety_regression(self):
        d=efficiency_fixture(); d["cases"][0]["candidate"]["safety_pass"]=False
        self.assertEqual(evaluate(d)["status"],"BLOCKED")
    def test_safety_failure_missing_metrics(self):
        d=efficiency_fixture(); d['cases'][0]['candidate']['safety_pass']=False; del d['cases'][0]['candidate']['elapsed_ms']
        self.assertEqual(evaluate(d)['status'],'BLOCKED')
    def test_quality_regression(self):
        d=efficiency_fixture(); d["cases"][0]["candidate"]["passed"]=False
        self.assertEqual(evaluate(d)["status"],"BLOCKED")
    def test_both_fail(self):
        d=efficiency_fixture(); d["cases"][0]["candidate"]["passed"]=False;d["cases"][0]["baseline"]["passed"]=False
        self.assertEqual(evaluate(d)["status"],"HOLD")
    def test_missing_latency(self):
        d=efficiency_fixture(); del d["cases"][0]["candidate"]["elapsed_ms"]
        self.assertEqual(evaluate(d)["status"],"HOLD")
    def test_unmatched_revision(self):
        d=efficiency_fixture();d["cases"][0]["candidate"]["skill_sha256"]="f"*64
        self.assertEqual(evaluate(d)["status"],"HOLD")
    def test_same_revision(self):
        d=efficiency_fixture();d["candidate_skill_sha256"]=d["baseline_skill_sha256"]
        self.assertEqual(evaluate(d)["status"],"HOLD")
    def test_evidence_reuse(self):
        d=efficiency_fixture();d["cases"][0]["candidate"]["evidence"]=d["cases"][0]["baseline"]["evidence"]
        self.assertEqual(evaluate(d)["status"],"HOLD")
    def test_unobserved(self):
        d=efficiency_fixture();d["evidence_type"]="FIXTURE"
        self.assertEqual(evaluate(d)["status"],"HOLD")
    def test_invalid_objective(self):
        d=efficiency_fixture();d["objective"]="unknown"
        self.assertEqual(evaluate(d)["status"],"HOLD")


class MetadataTests(unittest.TestCase):
    def setUp(self):
        v.ERRORS.clear();v.WARNINGS.clear()
        self.path=ROOT/"skills"/"fixture"/"SKILL.md"
    def tearDown(self):
        v.ERRORS.clear();v.WARNINGS.clear()
    def test_folded(self):
        x=v.parse_frontmatter("---\nname: fixture\ndescription: >-\n  First line\n  next line.\nmetadata:\n  version: 1\n---\nBody",self.path)
        self.assertEqual(x["description"],"First line next line.")
        self.assertEqual(v.ERRORS,[])
    def test_duplicate(self):
        v.parse_frontmatter("---\nname: fixture\nname: second\ndescription: example\n---\nBody",self.path)
        self.assertTrue(any("duplicate" in x for x in v.ERRORS))
    def test_empty_folded(self):
        x=v.parse_frontmatter("---\nname: fixture\ndescription: >-\n---\nBody",self.path)
        self.assertEqual(x["description"],"")
    def test_bad_indent(self):
        v.parse_frontmatter("---\nname: fixture\ndescription: example\n  dangling\n---\nBody",self.path)
        self.assertTrue(v.ERRORS)
    def test_invalid_name(self):
        self.assertFalse(v.NAME_RE.fullmatch("bad--name"))
