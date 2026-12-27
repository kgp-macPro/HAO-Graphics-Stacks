#!/usr/bin/env python3
"""Read-only 26B131 kernel/GPU/Data verification before any RenderBox trial."""
import argparse
import json
import os
from pathlib import Path
import plistlib
import stat
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build import inventory,sha
from install_data import KERNEL,ROOTS
from check_collections import IDS,uuid
from check import check as check_candidate


def check(a):
 record=check_candidate(a.candidate.resolve())
 version=plistlib.loads((a.system/'System/Library/CoreServices/SystemVersion.plist').read_bytes())
 if version.get('ProductBuildVersion')!='26B131' or sha(a.system/'System/Library/Kernels/kernel')!=KERNEL:
  raise ValueError('exact native 26B131 kernel required')
 role=a.candidate/'kernel/extensions-role';manifest=json.loads((role/'manifest.json').read_text())
 prefixes=['System/Library/Extensions/'+n+'.kext' for n in IDS.values()]
 checked=0
 for row in manifest['entries']:
  rel=row['path']
  if not any(rel==p or rel.startswith(p+'/') for p in prefixes):continue
  p=a.system/rel
  if not p.exists() and not p.is_symlink():raise ValueError('missing installed Xe file: '+rel)
  if stat.S_IMODE(p.lstat().st_mode)!=int(row['mode'],8):raise ValueError('installed Xe mode differs: '+rel)
  if row['kind']=='file' and (p.is_symlink() or not p.is_file() or sha(p)!=row['sha256']):raise ValueError('installed Xe hash differs: '+rel)
  if row['kind']=='symlink' and (not p.is_symlink() or os.readlink(p)!=row['link_target']):raise ValueError('installed Xe link differs: '+rel)
  checked+=1
 expected=record['payloads']['userspace/Library'];actual={}
 for name in ROOTS:
  root=a.data/'Library/GPUBundles'/name
  if root.is_symlink() or not root.is_dir():raise ValueError('missing/unsafe installed Xe Data root: '+name)
  actual.update({'GPUBundles/'+name+'/'+k:v for k,v in inventory(root).items()})
 if actual!=expected:raise ValueError('installed Xe Data inventory differs')
 for n in IDS.values():subprocess.run(['/usr/bin/codesign','--verify','--deep','--strict',str(a.system/'System/Library/Extensions'/(n+'.kext'))],check=True,capture_output=True)
 for n in ROOTS:
  bundle=a.data/'Library/GPUBundles'/n
  if (bundle/'Contents/Info.plist').is_file():subprocess.run(['/usr/bin/codesign','--verify','--deep','--strict',str(bundle)],check=True,capture_output=True)
 if a.loaded:
  if a.system.resolve()!=Path('/') or a.data.resolve()!=Path('/System/Volumes/Data'):raise ValueError('--loaded is only for the current intended test installation')
  loaded_files={ident:a.system/'System/Library/Extensions'/(n+'.kext')/'Contents/MacOS'/n for ident,n in IDS.items()}
  loaded_files['org.b00t0x.WhateverXe']=a.candidate/'kernel/efi-kexts/WhateverXe.kext/Contents/MacOS/WhateverXe'
  for ident,binary in loaded_files.items():
   wanted=uuid(binary.read_bytes())
   loaded=subprocess.check_output(['/usr/sbin/kextstat','-l','-b',ident],text=True)
   if wanted not in loaded.lower().replace('-',''):raise ValueError('loaded Xe UUID not confirmed: '+ident)
 print(f'PASS: exact native kernel, {checked} Xe kernel entries, 81 Data files and strict signatures'+('; loaded Xe UUIDs match' if a.loaded else ''))
 print('Physical/effective PCI identity, accelerated desktop and Metal render/compute readback remain separate requirements.')

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--candidate',type=Path,required=True)
 p.add_argument('--system',type=Path,default=Path('/'));p.add_argument('--data',type=Path,default=Path('/System/Volumes/Data'));p.add_argument('--loaded',action='store_true')
 try:check(p.parse_args())
 except (OSError,ValueError,KeyError,subprocess.CalledProcessError) as e:p.exit(1,'STOP: '+str(e)+'\n')
