#!/usr/bin/env python3
import argparse,json,os
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
p=argparse.ArgumentParser(); p.add_argument('--root',type=Path,required=True); p.add_argument('--cache',type=Path,required=True); a=p.parse_args()
s=spec_from_file_location('restore',Path(__file__).with_name('restore-handoff.py')); m=module_from_spec(s); s.loader.exec_module(m)
lock=json.loads((Path(__file__).resolve().parents[1]/'manifests/BUNDLES.json').read_text())
for b in lock['bundles']:
 row=b['tree_manifest']; path=a.cache/row['name']; m.require(path,row); m.verify_tree(a.root,json.loads(path.read_text())); print('Verified',b['archive'],flush=True)
# A newly added Make/source input is a source change even when every old hash still matches.
expected=set()
for b in lock['bundles']:
 expected.update(e['path'] for e in json.loads((a.cache/b['tree_manifest']['name']).read_text())['entries'] if e['path'].startswith('platform/'))
actual=set()
for base,ds,fs in os.walk(a.root/'platform',followlinks=False):
 rel=Path(base).relative_to(a.root/'platform')
 ds[:]=[d for d in ds if d!='__pycache__' and not (not rel.parts and d.startswith('out'))]
 for name in ds+fs:
  q=Path(base)/name
  if q.is_file() or q.is_symlink(): actual.add(q.relative_to(a.root).as_posix())
if actual!=expected: raise ValueError('Frozen platform file set changed: added=%d missing=%d'%(len(actual-expected),len(expected-actual)))
