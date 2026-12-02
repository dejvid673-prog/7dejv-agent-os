#!/usr/bin/env python3
"""Check the live archive boundary and manifest shape, not remote availability."""
import json
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]
def validate(root):
    data=json.loads((root/'docs/archive/source-manifest.json').read_text(encoding='utf-8'))
    errors=[]
    if (root/'sources').exists(): errors.append('historical source bodies restored to current tree')
    if not re.fullmatch(r'[0-9a-f]{40}',data.get('source_commit','')): errors.append('invalid pinned commit')
    seen=set()
    for entry in data.get('files',[]):
        path=entry.get('path','')
        if not path.startswith('sources/') or '..' in Path(path).parts or path in seen: errors.append('invalid or duplicate archive path: '+path)
        seen.add(path)
        if not re.fullmatch(r'[0-9a-f]{40}',entry.get('blob_sha','')): errors.append('invalid archive blob: '+path)
    if len(seen)!=246: errors.append('baseline archive coverage mismatch')
    return errors
if __name__=='__main__':
    errors=validate(ROOT)
    print(json.dumps({'status':'PASS' if not errors else 'BLOCKED','errors':errors}))
    raise SystemExit(bool(errors))
