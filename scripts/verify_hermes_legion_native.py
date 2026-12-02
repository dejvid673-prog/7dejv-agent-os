#!/usr/bin/env python3
"""Verify a generated pilot using an existing Hermes runtime, in a NEW isolated home."""
import argparse,hashlib,json,os
from pathlib import Path,PurePosixPath
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pack",type=Path,required=True)
    parser.add_argument("--isolated-home",type=Path,required=True)
    a=parser.parse_args()
    pack=a.pack.resolve();home=a.isolated_home.resolve()
    if home.exists() or home.is_relative_to(pack) or pack.is_relative_to(home):
        raise SystemExit("Require a new isolated home outside the package")
    manifest=json.loads((pack/"MANIFEST.json").read_text(encoding="utf-8"))
    rows=manifest["profiles"]
    if len(rows)!=10 or len({r["id"] for r in rows})!=10:
        raise SystemExit("Invalid pilot manifest")
    home.mkdir(parents=True)
    os.environ["HERMES_HOME"]=str(home)
    # Import the installed native runtime only after isolating its home.
    from hermes_cli import profiles
    from hermes_cli.config import get_hermes_home
    from hermes_cli.tools_config import _get_platform_tools
    from ruamel.yaml import YAML
    if Path(get_hermes_home()).resolve()!=home:
        raise SystemExit("Runtime did not honor isolated home")
    results=[]
    for row in rows:
        target=Path(profiles.get_profile_dir(row["id"])).resolve()
        if not target.is_relative_to(home) or target.exists():
            raise SystemExit("Native target not isolated or exists")
        path=(pack/row["archive"]).resolve()
        if not path.is_relative_to(pack) or hashlib.sha256(path.read_bytes()).hexdigest()!=row["sha256"]:
            raise SystemExit("Package hash mismatch")
        imported=Path(profiles.import_profile(str(path),name=row["id"])).resolve()
        if imported!=target:raise SystemExit("Unexpected import target")
        for rel,sha in row["file_hashes"].items():
            f=(target/rel).resolve()
            if not f.is_relative_to(target) or hashlib.sha256(f.read_bytes()).hexdigest()!=sha:
                raise SystemExit("Imported content hash mismatch")
        config=YAML(typ="safe").load((target/"config.yaml").read_text(encoding="utf-8"))
        if config["model"]["base_url"]!="http://127.0.0.1:11434/v1" or config["fallback_providers"]!=[]:
            raise SystemExit("Unexpected provider")
        if (target/"auth.json").exists() or (target/".env").exists():
            raise SystemExit("Unexpected credential file")
        tools={p:sorted(_get_platform_tools(config,p)) for p in ("cli","api_server")}
        if any(tools.values()):raise SystemExit("Unexpected pilot toolsets")
        count=len(list((target/"skills").rglob("SKILL.md")))
        if count!=row["skills"]:raise SystemExit("Skill file count mismatch")
        results.append({"id":row["id"],"native_import":"PASS","skill_files":count,"hashes_checked":len(row["file_hashes"]),"resolved_tools":tools,"credential_files":False})
        print(json.dumps(results[-1]),flush=True)
    discovered={p.name:p.skill_count for p in profiles.list_profiles(lazy_skill_count=False) if p.name!="default"}
    expected={r["id"]:r["skills"] for r in rows}
    if discovered!=expected:raise SystemExit("Native profile discovery mismatch")
    output={"status":"PASS","scope":"isolated native import and discovery; no real chat or live deployment","profiles":results,"native_skill_counts":discovered}
    (home/"import-results.json").write_text(json.dumps(output,indent=2),encoding="utf-8")
    print(json.dumps({"status":"PASS","profiles":len(results),"skill_assignments":sum(discovered.values()),"resolved_toolsets":"empty cli/api_server"}),flush=True)
if __name__=="__main__":main()
