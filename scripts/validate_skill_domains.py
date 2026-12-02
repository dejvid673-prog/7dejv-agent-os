#!/usr/bin/env python3
"""Validate skill domain organization and requirement references; no activation."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def load(root,p):return json.loads((root/p).read_text(encoding='utf-8'))
def validate(root):
    errors=[]
    for p in ('prompts','registry/prompts.json','schemas/prompts-registry.schema.json'):
        if (root/p).exists():errors.append('retired prompt layer: '+p)
    data=load(root,'registry/capabilities.json')
    skills=load(root,'registry/skills.json')['skills']
    upstream=load(root,'candidates/upstream/registry.json')['candidates']
    domain_ids=[x['id'] for x in data['domains']]
    roles=[x['id'] for x in data['roles']]
    if len(set(domain_ids))!=len(domain_ids) or len(set(roles))!=len(roles):errors.append('duplicate domain/role')
    sk={x['name']:x for x in skills}; up={x['id']:x for x in upstream}; ids=set(); covered=set()
    for x in skills:
        parts=Path(x['path']).parts
        if len(parts)!=4 or parts[0]!='skills' or parts[1] not in domain_ids or parts[2]!=x['name'] or parts[3]!='SKILL.md':
            errors.append('bad canonical path: '+x['path'])
        elif not (root/Path(x['path'])).is_file():errors.append('missing canonical skill: '+x['name'])
        elif not (root/'skills'/parts[1]/'README.md').is_file():errors.append('missing domain README')
    for domain in domain_ids:
        if not (root/'skills'/domain/'README.md').is_file():errors.append('missing domain README: '+domain)
    for row in data['requirements']:
        name=row['id']
        if name in ids:errors.append('duplicate requirement: '+name)
        ids.add(name)
        if row['domain'] not in domain_ids or row['owner_role'] not in roles or row['priority'] not in ('P0','P1','P2'):errors.append('bad requirement scope: '+name)
        for n in row['canonical_skills']:
            if n not in sk:errors.append('unresolved canonical skill: '+n)
            else:covered.add(n)
        for n in row['upstream_candidates']:
            if n not in up:errors.append('unresolved upstream candidate: '+n)
        draft=row.get('draft_path')
        if draft and (not (root/draft).resolve().is_relative_to((root/'candidates/skills').resolve()) or not (root/draft).is_file() or 'Status: HOLD' not in (root/draft).read_text(encoding='utf-8')):
            errors.append('invalid draft: '+name)
        expected='CANONICAL_SOURCE' if row['canonical_skills'] else 'DRAFT' if draft else 'CANDIDATE' if row['upstream_candidates'] else 'GAP'
        if row['status']!=expected or row['runtime']!='UNVERIFIED':errors.append('unsupported readiness claim: '+name)
    if set(sk)-covered:errors.append('unmapped canonical skills: '+','.join(sorted(set(sk)-covered)))
    return errors
if __name__=='__main__':
    errors=validate(ROOT)
    print(json.dumps({'status':'PASS' if not errors else 'BLOCKED','errors':errors}))
    raise SystemExit(bool(errors))
