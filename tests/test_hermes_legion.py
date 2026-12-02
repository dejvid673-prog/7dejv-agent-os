import json,sys,tempfile,unittest,tarfile,io
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import package_hermes_legion as p
class LegionTests(unittest.TestCase):
    def setUp(self):self.roster=json.loads(p.ROSTER.read_text(encoding="utf-8"))
    def test_roster(self):
        self.assertEqual(len(p.validate_roster(self.roster)),10)
    def test_duplicate_roles(self):
        self.roster["profiles"][1]["id"]=self.roster["profiles"][0]["id"]
        with self.assertRaises(ValueError):p.validate_roster(self.roster)
    def test_primary(self):
        self.roster["profiles"][1]["target"]="existing-primary"
        with self.assertRaises(ValueError):p.validate_roster(self.roster)
    def test_duplicate_skill(self):
        s=self.roster["profiles"][0]["skills"];s.append(s[0])
        with self.assertRaises(ValueError):p.validate_roster(self.roster)
    def test_path_escape(self):
        for s in ("../a","/a","C:/a","a\\b"):
            with self.assertRaises(ValueError):p.rel_safe(s)
    def test_config(self):
        c=p.pilot_config(self.roster)
        self.assertEqual(c["model"]["base_url"],"http://127.0.0.1:11434/v1")
        self.assertFalse(c["fallback_providers"]);self.assertFalse(c["toolsets"])
        self.assertTrue(all(not v for v in c["platform_toolsets"].values()))
        self.assertFalse(c["delegation"]["subagent_auto_approve"])
    def test_secret_and_script(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/"file.py";f.write_text("print(1)")
            with self.assertRaises(ValueError):p.safe_content(f,"unknown/file.py")
            f=Path(d)/"file.md";f.write_text("-----BEGIN "+"PRIVATE KEY-----")
            with self.assertRaises(ValueError):p.safe_content(f,"unknown/file.md")
    def test_archive_rejects_escape(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"bad.tar.gz"
            with tarfile.open(path,"w:gz") as t:
                m=tarfile.TarInfo("profile");m.type=tarfile.DIRTYPE;t.addfile(m)
                m=tarfile.TarInfo("profile/../escape");m.size=1;t.addfile(m,io.BytesIO(b"x"))
            with self.assertRaises(ValueError):p.archive_check(path,"profile",{"escape":p.digest(b"x")})
    def test_primary_routing(self):
        s=p.soul(self.roster,self.roster["profiles"][0]).decode()
        self.assertIn("staw-expert-fish",s);self.assertIn("7dejv-allegro",s)
        self.assertIn("Nie uruchamiaj",s)
    def test_canonical_references(self):
        for r in p.validate_roster(self.roster):
            for s in r["skills"]:
                if s["source"]=="canonical":
                    self.assertTrue((p.resolve_skill(s,p.ROOT,Path("."))/"SKILL.md").is_file())
