import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import workspace_batch as b
import package_workspace_pilot as p

class BatchTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)
        (self.root/"a.json").write_text(json.dumps([{"id":1,"private":"omit"}]))
        (self.root/"b.json").write_text(json.dumps([{"id":2}]))
    def tearDown(self):
        self.tmp.cleanup()
    def test_batch(self):
        r=b.project(self.root,["a.json","b.json"],["id"])
        self.assertEqual(r["rows"],2)
        self.assertEqual(r["results"][0]["rows"],[{"id":1}])
    def test_traversal(self):
        with self.assertRaises(ValueError): b.project(self.root,["../a.json"],["id"])
    def test_absolute(self):
        with self.assertRaises(ValueError): b.project(self.root,[str(self.root/"a.json")],["id"])
    def test_duplicate(self):
        with self.assertRaises(ValueError): b.project(self.root,["a.json","./a.json"],["id"])
    def test_budget(self):
        (self.root/"c.json").write_text(json.dumps([{"id":"x"*1500}]))
        with self.assertRaises(ValueError): b.project(self.root,["c.json"],["id"],1024)
    def test_unicode_budget(self):
        (self.root/"c.json").write_text(json.dumps([{"id":"\u0105"*300}]))
        with self.assertRaises(ValueError): b.project(self.root,["c.json"],["id"],1024)
    def test_ads_path(self):
        with self.assertRaises(ValueError): b.project(self.root,["a.json:private.json"],["id"])
    def test_bad_rows(self):
        (self.root/"c.json").write_text("[1]")
        with self.assertRaises(ValueError): b.project(self.root,["c.json"],["id"])
    def test_packaged(self):
        r=p.build(Path(__file__).resolve().parents[1], self.root/"release")
        self.assertEqual(r["rows"],250)
        self.assertEqual(r["runtime_activation"],"UNVERIFIED")
        with zipfile.ZipFile(r["archive"]) as z:
            prefix="skills/7dejv-code-first-execution/"
            self.assertIn(prefix+"scripts/capability_census.py",z.namelist())
            self.assertIn(prefix+"evals/evals.json",z.namelist())
            self.assertIn(prefix+"scripts/browser_batch.mjs",z.namelist())
            self.assertIn(prefix+"templates/browser/browser-plan.json",z.namelist())
            self.assertIn(prefix+"templates/browser/browser-sample.html",z.namelist())
            self.assertIn(prefix+"docs/architecture/BROWSER_BATCH.md",z.namelist())
            self.assertEqual(json.loads(z.read("plugin.json"))["version"],"0.1.2")
        hashes=json.loads((self.root/"release"/"SOURCE-HASHES.json").read_text(encoding="utf-8"))
        self.assertIn("scripts/capability_census.py",hashes)
        with self.assertRaises(ValueError): p.build(Path(__file__).resolve().parents[1],self.root/"release")
