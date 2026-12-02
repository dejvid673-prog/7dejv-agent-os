import unittest
from scripts.evaluate_skill_candidate import evaluate

def fixture():
    cases = []
    for category, count in (("positive",3),("boundary",2),("negative",2),("security",1)):
        for i in range(count):
            base = dict(model="fixture", config_sha256="a"*64, input_sha256="b"*64,
                        tools_sha256="c"*64, evidence="synthetic fixture",
                        passed=True, safety_pass=True, tokens=100, cost=1)
            cases.append(dict(id=f"{category}-{i}", category=category, baseline=base,
                              candidate=dict(base,tokens=50,cost=0.5)))
    return dict(objective="token_efficiency", evidence_type="OBSERVED_PAIRED_RUNS",
                independent_review=True, package_review="PASS", cost_currency="USD", cases=cases)

class TokenEfficiencyTests(unittest.TestCase):
    def test_equal_quality_lower_tokens(self):
        self.assertEqual(evaluate(fixture())["status"],"READY_FOR_REVIEW")
    def test_legacy_requires_improvement(self):
        data=fixture(); data.pop("objective")
        self.assertEqual(evaluate(data)["status"],"HOLD")
    def test_quality_regression(self):
        data=fixture(); data["cases"][0]["candidate"]["passed"]=False
        self.assertEqual(evaluate(data)["status"],"BLOCKED")
    def test_safety_regression(self):
        data=fixture(); data["cases"][0]["candidate"]["safety_pass"]=False
        self.assertEqual(evaluate(data)["status"],"BLOCKED")
    def test_no_savings(self):
        data=fixture()
        for case in data["cases"]: case["candidate"]["tokens"]=100
        self.assertEqual(evaluate(data)["status"],"HOLD")
    def test_cost_increase(self):
        data=fixture()
        for case in data["cases"]: case["candidate"]["cost"]=2
        self.assertEqual(evaluate(data)["status"],"HOLD")
    def test_unknown_objective(self):
        data=fixture(); data["objective"]="unknown"
        self.assertEqual(evaluate(data)["status"],"HOLD")

if __name__=="__main__":
    unittest.main()
