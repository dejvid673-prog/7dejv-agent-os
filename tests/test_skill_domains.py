import json
import sys
import unittest
import tempfile
import shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from validate_skill_domains import validate
from catalog_route import resolve

class DomainTests(unittest.TestCase):
    def test_domain_map(self):self.assertEqual(validate(ROOT),[])
    def test_router_after_move(self):
        self.assertEqual(resolve(ROOT,'skill','7dejv-catalog-router')['path'],'skills/01-orchestration/7dejv-catalog-router/SKILL.md')
    def test_candidate_not_routable(self):
        with self.assertRaises(ValueError):resolve(ROOT,'skill','7dejv-sales-opportunity-audit')
    def test_no_prompt_layer(self):
        self.assertFalse((ROOT/'prompts').exists())
        self.assertFalse((ROOT/'registry/prompts.json').exists())
    def test_reject_bad_reference(self):
        with tempfile.TemporaryDirectory() as tmp:
            t=Path(tmp)
            for name in ('skills','registry','candidates'):shutil.copytree(ROOT/name,t/name)
            f=t/'registry/capabilities.json'; d=json.loads(f.read_text(encoding='utf-8'))
            d['requirements'][0]['canonical_skills']=['nonexistent-skill'];f.write_text(json.dumps(d),encoding='utf-8')
            self.assertTrue(validate(t))
    def test_reject_prompt_restoration(self):
        with tempfile.TemporaryDirectory() as tmp:
            t=Path(tmp)
            for name in ('skills','registry','candidates'):shutil.copytree(ROOT/name,t/name)
            (t/'prompts').mkdir()
            self.assertTrue(any('retired prompt layer' in x for x in validate(t)))
