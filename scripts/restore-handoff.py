#!/usr/bin/env python3
"""Restore SHA-locked host bundles into a new Linux directory. Never touches ADB."""
import argparse, hashlib, json, os, subprocess, tarfile
from pathlib import Path

def digest(p):
 with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def require(p,row):
 if not p.is_file() or p.stat().st_size!=row['bytes'] or digest(p)!=row['sha256']:
  raise ValueError('Missing or changed asset: '+str(p))

def safe_filter(member,destination):
 checked=tarfile.data_filter(member,destination)
 # Python 3.14 normalizes link spelling; preserve it after checking resolved safety.
 return checked.replace(mode=member.mode&0o777,linkname=member.linkname) if checked is not None else None

class Parts:
 def __init__(self,paths): self.paths=iter(paths); self.f=None
 def read(self,n=-1):
  if n<0: raise ValueError('Streaming reader requires bounded reads')
  out=bytearray()
  while len(out)<n:
   if self.f is None:
    p=next(self.paths,None)
    if p is None: break
    self.f=p.open('rb',buffering=1024*1024)
   b=self.f.read(n-len(out)); out.extend(b)
   if not b: self.f.close(); self.f=None
  return bytes(out)
 def close(self):
  if self.f: self.f.close()

def verify_tree(root, manifest):
 for e in manifest['entries']:
  p=root/e['path']
  if e['kind']=='symlink':
   if not p.is_symlink() or os.readlink(p)!=e['target']: raise ValueError('Changed link '+str(p))
  else:
   require(p,e)
   if p.stat().st_mode&0o777!=e['mode']: raise ValueError('Changed mode '+str(p))

def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('--cache',type=Path,required=True)
 ap.add_argument('--destination',type=Path,required=True)
 ap.add_argument('--download',choices=['github','gitlab'])
 a=ap.parse_args(); repo=Path(__file__).resolve().parents[1]
 root=str(a.destination.resolve())
 if any(c in root for c in "\n' "): raise ValueError('Choose a Linux destination without whitespace or single quotes')
 lock=json.loads((repo/'manifests/BUNDLES.json').read_text())
 a.cache.mkdir(parents=True,exist_ok=True)
 needed=[v for b in lock['bundles'] for v in b['parts']+[b['tree_manifest']]]
 if a.download:
  for row in needed:
   p=a.cache/row['name']
   if p.exists(): require(p,row); continue
   if a.download=='github':
    cmd=['gh','release','download','handoff-2026.12.01','--repo','xusu616/OPPO-R7t-mt6752-android6','--pattern',row['name'],'--dir',str(a.cache)]
   else:
    cmd=['glab','release','download','handoff-2026.12.01','--repo','gitlab.com/xusu616/OPPO-R7t-mt6752-android6','--asset-name',row['name'],'--dir',str(a.cache)]
   subprocess.run(cmd,check=True)
 for row in needed: require(a.cache/row['name'],row)
 if a.destination.exists(): raise ValueError('Destination must not exist; existing files will not be overwritten')
 if os.name!='posix': raise ValueError('Restore under Linux/WSL onto a native Linux filesystem to preserve modes and symlinks')
 for b in lock['bundles']:
  h=hashlib.sha256()
  for r in b['parts']:
   with (a.cache/r['name']).open('rb') as f:
    for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
  if h.hexdigest()!=b['sha256']: raise ValueError('Combined archive digest mismatch '+b['archive'])
 a.destination.mkdir(parents=True)
 # Safe tar extraction rejects traversal, absolute links, devices and links outside the new root.
 for b in lock['bundles']:
  reader=Parts([a.cache/r['name'] for r in b['parts']])
  try:
   with tarfile.open(fileobj=reader,mode='r|gz') as t: t.extractall(a.destination,filter=safe_filter)
  finally: reader.close()
  m=json.loads((a.cache/b['tree_manifest']['name']).read_text())
  verify_tree(a.destination,m)
  print('Verified',b['archive'],len(m['entries']),'entries',flush=True)
 env=a.destination/'env.sh'
 env.write_text("export R7T_HANDOFF_ROOT='%s'\n"%root+
  "export R7T_BUILD_ROOT=\"$R7T_HANDOFF_ROOT/platform\"\n"+
  "export R7T_SOURCE_ARTIFACTS_ROOT=\"$R7T_HANDOFF_ROOT/artifacts\"\n"+
  "export R7T_ARTIFACTS_ROOT=\"$R7T_HANDOFF_ROOT/artifacts\"\n"+
  "export R7T_GCC_ROOT=\"$R7T_HANDOFF_ROOT/kernel-toolchain/gcc49\"\n"+
  "export R7T_KERNEL_BC_BIN=\"$R7T_HANDOFF_ROOT/kernel-toolchain/bc/usr/bin\"\n"+
  "export R7T_KERNEL_HEADERS_SOURCE=\"$R7T_HANDOFF_ROOT/kernel/src\"\n"+
  "export R7T_KERNEL_HEADERS_BUILD_DIR=\"$R7T_HANDOFF_ROOT/kernel/out\"\n")
 (a.destination/'RESTORE-VERIFIED.json').write_text(json.dumps({'snapshot':lock['snapshot'],'verified_bundles':[b['sha256'] for b in lock['bundles']],'device_operations':'none'},indent=2)+'\n')
 print('Restore complete. Source',env,'then run scripts/preflight.sh from the repository.')
if __name__=='__main__': main()
