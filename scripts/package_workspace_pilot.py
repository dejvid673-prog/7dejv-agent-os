#!/usr/bin/env python3
"""Build a test-only local plugin from the single source skill; no installation."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
NAME = "7dejv-workspace-pilot"
SKILL = "7dejv-code-first-execution"

def build(root, dest):
    root = Path(root).resolve()
    dest = Path(dest).resolve()
    if dest.exists() or dest.is_relative_to(root):
        raise ValueError("destination must be a new directory outside the source repo")
    sources = {
      "SKILL.md": root / "candidates/skills/11-engineering-automation" / SKILL / "SKILL.md",
      "scripts/code_first.py": root / "scripts/code_first.py",
      "scripts/workspace_batch.py": root / "scripts/workspace_batch.py",
      "scripts/capability_census.py": root / "scripts/capability_census.py",
      "scripts/browser_batch.mjs": root / "scripts/browser_batch.mjs",
      "templates/browser/browser-plan.json": root / "templates/browser/browser-plan.json",
      "templates/browser/browser-sample.html": root / "templates/browser/browser-sample.html",
      "docs/architecture/BROWSER_BATCH.md": root / "docs/architecture/BROWSER_BATCH.md",
      "evals/evals.json": root / "candidates/skills/11-engineering-automation" / SKILL / "evals/evals.json",
      "docs/architecture/CODE_FIRST_EXECUTION.md": root / "docs/architecture/CODE_FIRST_EXECUTION.md",
    }
    for path in sources.values():
        if not path.is_file():
            raise ValueError("missing source")
    dest.mkdir(parents=True,exist_ok=False)
    plugin = dest / "plugins" / NAME
    skill = plugin / "skills" / SKILL
    skill.mkdir(parents=True)
    hashes = {}
    for rel, source in sources.items():
        target = skill / rel
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(source,target)
        hashes[rel] = hashlib.sha256(target.read_bytes()).hexdigest()
    manifest = {"$schema":"https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
                "name":NAME,"version":"0.1.2",
                "description":"Test-only 7DEJV read-only code-first workflow and bounded batch extraction."}
    (plugin / "plugin.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    market = dest / ".agents/plugins"
    market.mkdir(parents=True)
    (market / "marketplace.json").write_text(json.dumps({"name":"7dejv-pilot","plugins":[{"name":NAME,
       "source":{"source":"local","path":"./plugins/"+NAME},
       "policy":{"installation":"AVAILABLE","authentication":"ON_INSTALL"},
       "category":"Productivity"}]},indent=2),encoding="utf-8")
    (dest / "SOURCE-HASHES.json").write_text(json.dumps(hashes,indent=2),encoding="utf-8")
    shutil.copyfile(root/"docs/architecture/WORKSPACE_PILOT.md", dest/"START-WORK.md")
    fixtures=dest/"fixtures"
    fixtures.mkdir()
    for i in range(10):
        (fixtures/f"sample-{i}.json").write_text(json.dumps([{"id":i*25+j,"price":j+100,"description":"synthetic " * 80} for j in range(25)]),encoding="utf-8")
    archive = dest / (NAME+".zip")
    with zipfile.ZipFile(archive,"w",compression=zipfile.ZIP_DEFLATED) as z:
        for path in sorted(plugin.rglob("*")):
            if path.is_file():
                z.write(path,path.relative_to(plugin).as_posix())
    with zipfile.ZipFile(archive) as z:
        if z.testzip() is not None or "plugin.json" not in z.namelist():
            raise ValueError("invalid archive")
    # Exercise the packaged copy, not merely the source script.
    test = subprocess.run([sys.executable,str(skill/"scripts/workspace_batch.py"),
         "--root",str(fixtures),"--files",*[f"sample-{i}.json" for i in range(10)],
         "--fields","id","price"],capture_output=True,text=True,check=True)
    result=json.loads(test.stdout)
    assert result["rows"]==250 and result["files"]==10
    assert all(set(row)=={"id","price"} for f in result["results"] for row in f["rows"])
    return {"status":"PACKAGED_AND_OFFLINE_TESTED","plugin":NAME,"files":10,"rows":250,
            "archive":str(archive),"sha256":hashlib.sha256(archive.read_bytes()).hexdigest(),
            "runtime_activation":"UNVERIFIED"}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--dest",required=True)
    a=p.parse_args()
    print(json.dumps(build(ROOT,a.dest)))
