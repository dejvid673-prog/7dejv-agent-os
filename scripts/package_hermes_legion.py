#!/usr/bin/env python3
"""Build credential-free, test-only Hermes profile imports from existing role/skill sources."""
import argparse, hashlib, io, json, re, tarfile
from pathlib import Path, PurePosixPath
ROOT=Path(__file__).resolve().parents[1]
ROSTER=ROOT/"candidates/hermes/legion/roster.json"
MAX_FILE=256*1024
MAX_BUNDLE=2*1024*1024
ALLOWED_EXT={".md",".txt",".json",".py"}
APPROVED_PY={"se-chem-06/scripts/chem_calc.py","se-sci-02/scripts/doi_check.py","se-sci-06/scripts/validate_evidence.py","7dejv-offer-analysis-skill/scripts/compare_offers.py"}
PLATFORMS=("cli","api_server","desktop","web","telegram","discord","whatsapp","slack","signal","qqbot","matrix")
def jbytes(obj):
    return (json.dumps(obj,ensure_ascii=False,indent=2)+"\n").encode("utf-8")
def digest(b):return hashlib.sha256(b).hexdigest()
def rel_safe(s):
    p=PurePosixPath(s)
    if not s or "\\" in s or ":" in s or p.is_absolute() or ".." in p.parts or "." in p.parts:
        raise ValueError("unsafe path")
    return p
def validate_roster(roster):
    profiles=roster["profiles"]
    ids=[r["id"] for r in profiles];archives=[r["archive"] for r in profiles]
    if len(profiles)!=10 or len(set(ids))!=10 or len(set(archives))!=10:raise ValueError("exactly ten distinct existing role definitions required")
    if sum(r.get("target")=="existing-primary" for r in profiles)!=1:raise ValueError("one primary")
    for r in profiles:
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,62}",r["id"]):raise ValueError("invalid profile id")
        if not re.fullmatch(r"[A-Z0-9-]+",r["archive"]):raise ValueError("invalid archive")
        if not 1<=len(r["skills"])<=6:raise ValueError("skill scope")
        if len({s["name"] for s in r["skills"]})!=len(r["skills"]):raise ValueError("duplicate skill")
        for s in r["skills"]:
            if not re.fullmatch(r"[a-z0-9][a-z0-9-]*",s["name"]):raise ValueError("skill name")
            if s["source"] not in ("canonical","installed"):raise ValueError("invalid skill source")
            if s["source"]=="installed" and rel_safe(s["path"]).name!=s["name"]:raise ValueError("path mismatch")
    return profiles
def resolve_skill(s,repo,installed):
    base=(repo/"skills").resolve() if s["source"]=="canonical" else installed.resolve()
    if s["source"]=="canonical":
        matches=[p.parent for p in base.glob("*/*/SKILL.md") if p.parent.name==s["name"]]
        if len(matches)!=1:raise ValueError("canonical skill missing or ambiguous: "+s["name"])
        path=matches[0]
    else:path=base.joinpath(*rel_safe(s["path"]).parts)
    if path.is_symlink() or not path.resolve().is_relative_to(base) or not (path/"SKILL.md").is_file():raise ValueError("invalid skill source: "+s["name"])
    return path
def safe_content(path,name):
    if path.is_symlink() or not path.is_file() or path.suffix.lower() not in ALLOWED_EXT or path.stat().st_size>MAX_FILE:raise ValueError("unsupported skill file: "+name)
    if path.suffix.lower()==".py" and name not in APPROVED_PY:raise ValueError("unreviewed executable file: "+name)
    if path.stem.lower() in ("auth","credentials","secrets","config"):raise ValueError("config/credential file")
    b=path.read_bytes();t=b.decode("utf-8")
    if re.search(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|sk-[A-Za-z0-9_-]{30,}|gh[pousr]_[A-Za-z0-9]{30,}",t):raise ValueError("possible credential in "+name)
    return b
def soul(roster,role):
    text=["# "+role["title"],"Identyfikator profilu: "+role["id"]+". W polu owner dla wlasnego zadania uzyj dokladnie tego ID.",role["mission"],"## Zasady wspolne",*("- "+x for x in roster["common"]),"## Wlasciwe zadania",role["trigger"],"## Granice",*("- "+x for x in role["dependencies"])]
    if role["id"]=="7dejv-core":
        text+=["## Legion - minimalny routing","Wybieraj po rzeczywistej potrzebie, nie po samym slowie kluczowym.",*[f"- {p['id']}: {p['trigger']}" for p in roster["profiles"] if p["id"]!=role["id"]]]
    text+=["## Pilot","W tym pakiecie nie ma aktywnych integracji, danych kont, ani potwierdzonych uprawnien. Odpowiadaj na podstawie dostarczonych danych. Nie obiecuj pracy w tle, wykonania narzedzi ani delegacji, jesli ich nie masz. Rekomendacja ROUTE nie uruchamia narzedzia; gotowosc wykonania ocenia sie osobno."]
    return ("\n\n".join(text)+"\n").encode("utf-8")
def pilot_config(roster):
    b=roster["budget"]
    return {"model":{"default":"qwen3.5:4b-q4_K_M","provider":"custom","base_url":"http://127.0.0.1:11434/v1"},
            "fallback_providers":[],"toolsets":[],"platform_toolsets":{k:[] for k in PLATFORMS},
            "plugins":{"enabled":[]},"agent":{"max_turns":b["max_turns"],"run_budget_seconds":b["run_budget_seconds"]},
            "delegation":{"max_concurrent_children":b["max_concurrent_children"],"max_spawn_depth":b["max_spawn_depth"],"oneshot_max_children":b["oneshot_max_children"],"subagent_auto_approve":False,"orchestrator_enabled":False,"auto_resume":False},
            "memory":{"memory_enabled":False,"user_profile_enabled":False},"skills":{"index_desc_limit":96}}
def archive_check(path,profile,expected):
    with tarfile.open(path,"r:gz") as t:
        members=t.getmembers()
        if len(members)!=len(expected)+1 or len({m.name for m in members})!=len(members):raise ValueError("archive member mismatch")
        if not members[0].isdir() or members[0].name!=profile:raise ValueError("archive root")
        for m in members[1:]:
            p=rel_safe(m.name)
            if not m.isfile() or p.parts[0]!=profile or len(p.parts)<2:raise ValueError("bad archive member")
            relative=PurePosixPath(*p.parts[1:]).as_posix()
            if relative not in expected or digest(t.extractfile(m).read())!=expected[relative]:raise ValueError("archive hash mismatch")
def build(repo,installed,out):
    repo=repo.resolve();installed=installed.resolve();out=out.resolve()
    if out.exists() or out.is_relative_to(repo) or out.is_relative_to(installed):raise ValueError("use new private output outside source")
    roster=json.loads((repo/"candidates/hermes/legion/roster.json").read_text(encoding="utf-8"))
    roles=validate_roster(roster)
    bundles=[]
    for role in roles:
        files={"SOUL.md":soul(roster,role),"profile.yaml":jbytes({"description":role["trigger"],"description_auto":False,"ui_meta":{"hermes-bots":{"title":role["title"],"color":role["color"],"custom":True}}}),"config.yaml":jbytes(pilot_config(roster)),".no-bundled-skills":b"Keep deliberately selected skills.\n"}
        sources=[]
        for s in role["skills"]:
            path=resolve_skill(s,repo,installed)
            count=0
            for f in sorted(path.rglob("*")):
                if f.is_symlink():raise ValueError("symlink not allowed")
                if not f.is_file():continue
                rel=f.relative_to(path).as_posix()
                if "__pycache__" in PurePosixPath(rel).parts and f.suffix==".pyc":continue
                if any(part.startswith(".") or part=="__pycache__" for part in PurePosixPath(rel).parts):raise ValueError("hidden or unexpected cache skill file")
                key=s["name"]+"/"+rel
                b=safe_content(f,key)
                target="skills/"+key
                if target in files:raise ValueError("duplicate path")
                files[target]=b
                sources.append({"skill":s["name"],"source":s["source"],"path":str(f.relative_to(repo if s["source"]=="canonical" else installed).as_posix()),"sha256":digest(b)})
                count+=1
                if count>30:raise ValueError("skill file budget")
        files["LEGION-PROVENANCE.json"]=jbytes({"profile":role["id"],"status":"PILOT_ONLY","sources":sources,"dependencies":role["dependencies"],"no_credentials":True})
        if sum(map(len,files.values()))>MAX_BUNDLE:raise ValueError("profile size budget")
        bundles.append((role,files))
    out.mkdir(parents=True,exist_ok=False)
    results=[]
    for role,files in bundles:
        archive=out/(role["archive"]+".tar.gz")
        with tarfile.open(archive,"w:gz",compresslevel=6) as t:
            m=tarfile.TarInfo(role["id"]);m.type=tarfile.DIRTYPE;m.mode=0o700;m.mtime=0;t.addfile(m)
            for name,b in sorted(files.items()):
                m=tarfile.TarInfo(role["id"]+"/"+name);m.size=len(b);m.mode=0o600;m.mtime=0
                t.addfile(m,io.BytesIO(b))
        hashes={k:digest(v) for k,v in files.items()}
        archive_check(archive,role["id"],hashes)
        results.append({"id":role["id"],"archive":archive.name,"target":role.get("target","specialist"),"skills":len(role["skills"]),"files":len(files),"bytes":archive.stat().st_size,"sha256":digest(archive.read_bytes()),"file_hashes":hashes,"status":"STRUCTURAL_PASS"})
    (out/"MANIFEST.json").write_bytes(jbytes({"status":"HOLD_RUNTIME","profiles":results}))
    (out/"README.md").write_text("# 7DEJV LEGION - pilot\n\nPakiet do izolowanego testu/importu. Nie importuj CORE obok istniejacego glownego profilu. Zachowaj jego historie, model, uprawnienia i dane. Specjalisci maja jawnie puste zestawy narzedzi na etapie testu czatu i lokalny model Ollama; nie oznacza to produkcyjnej autoryzacji. Nie kopiuj .env, auth.json ani stanu z istniejacych profili. Aktywacja po zakonczeniu aktualizacji i sprawdzeniu wersji Hermes. Nie uruchamiaj cron ani zadan produkcyjnych.\n",encoding="utf-8")
    return results
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--installed-skills",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
    result=build(ROOT,a.installed_skills,a.out)
    print(json.dumps({"profiles":len(result),"skills_per_profile":{r["id"]:r["skills"] for r in result},"archives_verified":len(result),"bytes":sum(r["bytes"] for r in result),"status":"STRUCTURAL_PASS_RUNTIME_HOLD"}))
