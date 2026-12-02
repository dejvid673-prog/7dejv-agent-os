import json
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from catalog_route import resolve
from validate_archive import validate

class CatalogTests(unittest.TestCase):
    def test_registered_skill(self):
        r=resolve(ROOT,'skill','7dejv-catalog-router')
        self.assertEqual(r['runtime_activation'],'UNVERIFIED')
    def test_registered_organizer(self):
        self.assertEqual(resolve(ROOT,'agent','skills-organizer-agent')['path'],'agents/skills-organizer-agent.md')
    def test_unregistered_hermes(self):
        with self.assertRaises(ValueError): resolve(ROOT,'agent','hermes')
    def test_missing(self):
        with self.assertRaises(ValueError): resolve(ROOT,'skill','invented-skill')
    def test_escape_and_ambiguity(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); (root/'registry').mkdir(); (root/'skills').mkdir(); (root/'secret.md').write_text('fixture')
            f=root/'registry/skills.json'; e={'name':'x','path':'skills/../secret.md','status':'canonical'}
            f.write_text(json.dumps({'skills':[e]}))
            with self.assertRaises(ValueError): resolve(root,'skill','x')
            f.write_text(json.dumps({'skills':[e,e]}))
            with self.assertRaises(ValueError): resolve(root,'skill','x')
    def test_archive(self):
        self.assertEqual(validate(ROOT),[])
    def test_archive_restoration_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); (root/'docs/archive').mkdir(parents=True); (root/'sources').mkdir()
            (root/'docs/archive/source-manifest.json').write_bytes((ROOT/'docs/archive/source-manifest.json').read_bytes())
            self.assertTrue(validate(root))
