#!/usr/bin/env python3
"""Register a verified private Xe preparation in a private patched HAO checkout.

Refuses all pre-existing destinations. Never writes installed volumes or EFI.
"""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build import PINS,inventory
from targets import target

def register(a):
 if os.geteuid()==0:raise ValueError('register without sudo')
 if subprocess.check_output(['git','-C',str(a.hao),'rev-parse','HEAD'],text=True).strip()!=PINS['hao']:
  raise ValueError('HAO revision differs')
 record=json.loads((a.prepared/'prepared.json').read_text());overlay=a.prepared/'source-overlay'
 selected=target(record.get('family'));prefix='xelp'+selected['device'];name='xelp_'+selected['device']
 if record.get('target')!=name:raise ValueError('prepared target identity differs')
 spec=importlib.util.spec_from_file_location('xe_register_lock',a.hao/'pipeline/lock.py');locks=importlib.util.module_from_spec(spec);spec.loader.exec_module(locks)
 row_names={'store/artifacts/'+prefix+'-extensions':prefix+'_extensions','store/artifacts/'+prefix+'-userspace':prefix+'_userspace','store/artifacts/'+prefix+'-reference-efi':name+'_reference_efi'}
 if set(record['artifact_sources'])!=set(row_names):raise ValueError('artifact scope differs')
 row_dir=overlay/'pipeline/inputs/25G342';rows=locks.rows(str(row_dir));row_checks={}
 if inventory(overlay)!=record['source_overlay_inventory']:raise ValueError('prepared source overlay differs')
 for relative,source in record['artifact_sources'].items():
  if inventory(Path(source))!=record['artifact_inventories'][source]:raise ValueError('prepared artifact differs: '+relative)
  row=row_names[relative];without=locks.without(str(row_dir),row);wanted,_=rows[row]
  if locks.row_sha256(source,without=without)!=wanted:raise ValueError('prepared artifact HAO row hash/modes differ: '+row)
  row_checks[relative]=(wanted,without)
  if not relative.startswith('store/artifacts/'+prefix+'-') or '..' in Path(relative).parts:raise ValueError('invalid artifact destination')
 sources=[(Path(source),a.hao/rel) for rel,source in record['artifact_sources'].items()]
 files=[(p,a.hao/p.relative_to(overlay)) for p in overlay.rglob('*') if p.is_file()]
 for _,dest in sources+files:
  if not dest.resolve().is_relative_to(a.hao.resolve()):raise ValueError('destination escapes private HAO checkout')
  if dest.exists() or dest.is_symlink():raise ValueError('destination already exists; preserve it: '+str(dest))
 created=[]
 try:
  for source,dest in sources:
   dest.parent.mkdir(parents=True,exist_ok=True);created.append(dest);shutil.copytree(source,dest,symlinks=True)
   wanted,without=row_checks[str(dest.relative_to(a.hao))]
   if locks.row_sha256(str(dest),without=without)!=wanted:raise ValueError('copied artifact HAO row hash differs')
  for source,dest in files:
   dest.parent.mkdir(parents=True,exist_ok=True);created.append(dest);shutil.copy2(source,dest)
 except BaseException:
  for dest in reversed(created):
   if dest.is_dir() and not dest.is_symlink():shutil.rmtree(dest)
   elif dest.exists() or dest.is_symlink():dest.unlink()
  raise
 print('PASS: new exact-target XeD target/profile/set/assembly, locked roles and Data post recipe registered')
 print('No image/KC built. No installed System, original EFI, snapshot or boot selection changed.')

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--hao',type=Path,required=True);p.add_argument('--prepared',type=Path,required=True)
 try:register(p.parse_args())
 except (OSError,ValueError,KeyError,subprocess.CalledProcessError) as e:p.exit(1,'STOP: '+str(e)+'\n')
