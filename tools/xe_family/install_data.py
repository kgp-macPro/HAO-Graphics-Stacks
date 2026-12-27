#!/usr/bin/env python3
"""Install the locked Xe Data payload only into an offline assembly volume group.

Called by the generated HAO post recipe. No live mode, EFI or System writes.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import plistlib
import shutil
import subprocess
import tempfile

ROOTS=('AppleIntelTGLGraphicsGLDriver.bundle','AppleIntelTGLGraphicsMTLDriver.bundle',
       'AppleIntelTGLGraphicsVADriver.bundle','XeCompilerAdapter.bundle','XeOpenCL')
KERNEL='3c9317518535791503970fbec322b9bba70e91f3a233536205ccd77b047ffc83'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def disk(path):
 return plistlib.loads(subprocess.check_output(['/usr/sbin/diskutil','info','-plist',str(path)]))
def entries(root):
 result={}
 for p in sorted(root.rglob('*')):
  rel=str(p.relative_to(root))
  if p.is_symlink():result[rel]={'kind':'symlink','target':os.readlink(p)}
  elif p.is_file():result[rel]={'kind':'file','sha256':sha(p),'mode':format(p.stat().st_mode&0o777,'04o')}
  elif not p.is_dir():raise ValueError('special payload file')
 return result

def verify_inputs(payload,system):
 record=json.loads((payload/'payload-record.json').read_text())
 have=entries(payload/'Library')
 for rel,meta in record['files'].items():
  path=Path(rel)
  if path.is_absolute() or '..' in path.parts or path.parts[:1]!=('GPUBundles',):raise ValueError('invalid payload relative path')
  if meta['kind']=='file' and meta['mode'] not in ('0644','0755'):raise ValueError('unexpected payload mode')
  if meta['kind']=='symlink':
   link=Path(meta['target'])
   if link.is_absolute() or '..' in link.parts:raise ValueError('unsafe payload symlink')
 if have!=record['files'] or sum(v['kind']=='file' for v in have.values())!=81:
  raise ValueError('Data payload differs from its 81-file record')
 if {p.name for p in (payload/'Library/GPUBundles').iterdir()}!=set(ROOTS):raise ValueError('Data root set differs')
 version=plistlib.loads((system/'System/Library/CoreServices/SystemVersion.plist').read_bytes())
 if version.get('ProductBuildVersion')!='26B131' or sha(system/'System/Library/Kernels/kernel')!=KERNEL:
  raise ValueError('requires exact native Golden Gate 26B131 kernel')
 for rel,meta in record['kernel_files'].items():
  p=system/rel
  if p.is_symlink() or not p.is_file() or sha(p)!=meta['sha256']:
   raise ValueError('System Xe kernel payload differs: '+rel)
 return record

def validate_target(system,data,expected_uuid):
 for p in (system,data):
  if p in (Path('/'),Path('/System/Volumes/Data')) or p.is_symlink():raise ValueError('offline roots required')
 if system.is_relative_to(data) or data.is_relative_to(system):raise ValueError('System/Data overlap')
 sinfo,dinfo,live=disk(system),disk(data),disk('/')
 group=sinfo.get('APFSVolumeGroupID')
 if not group or group!=dinfo.get('APFSVolumeGroupID') or group==live.get('APFSVolumeGroupID'):
  raise ValueError('separate matching offline volume group required')
 if str(dinfo.get('VolumeUUID','')).upper()!=expected_uuid.upper():raise ValueError('Data UUID differs')
 if Path(dinfo.get('MountPoint','')).resolve()!=data or Path(sinfo.get('MountPoint','')).resolve()!=system:
  raise ValueError('roots must be the actual offline volume mount points')
 for rel in ('Library','Library/GPUBundles'):
  p=data/rel
  if p.is_symlink() or (p.exists() and not p.is_dir()):raise ValueError('unsafe Data parent: '+rel)

def install(a):
 if os.geteuid()!=0:raise ValueError('offline assembly install requires root')
 system,data,payload=a.system.resolve(),a.data.resolve(),a.payload.resolve()
 validate_target(system,data,a.data_uuid)
 record=verify_inputs(payload,system)
 dest=data/'Library/GPUBundles';dest.mkdir(parents=True,exist_ok=True)
 current=[n for n in ROOTS if (dest/n).exists() or (dest/n).is_symlink()]
 if current:
  if len(current)!=len(ROOTS):raise ValueError('partial pre-existing Xe roots; preserve and inspect them')
  actual={}
  for n in ROOTS:
   if (dest/n).is_symlink():raise ValueError('pre-existing Xe root is a symlink')
   actual.update({'GPUBundles/'+n+'/'+k:v for k,v in entries(dest/n).items()})
  if actual!=record['files']:raise ValueError('pre-existing GPU files differ; never overwrite them')
  print('PASS: offline Data payload already current, 81/81');return
 moved=[]
 with tempfile.TemporaryDirectory(prefix='.hao-xe-stage-',dir=dest) as tmp:
  stage=Path(tmp)
  for name in ROOTS:shutil.copytree(payload/'Library/GPUBundles'/name,stage/name,symlinks=True)
  for p in stage.rglob('*'):
   if p.is_symlink():os.chown(p,0,0,follow_symlinks=False)
   elif p.is_dir():os.chown(p,0,0);p.chmod(0o755)
   elif p.is_file():os.chown(p,0,0);p.chmod(int(record['files']['GPUBundles/'+str(p.relative_to(stage))]['mode'],8))
  try:
   for name in ROOTS:(stage/name).rename(dest/name);moved.append(dest/name)
   for name in ROOTS:
    if (dest/name/'Contents/Info.plist').is_file():
     subprocess.run(['/usr/bin/codesign','--verify','--deep','--strict',str(dest/name)],check=True,capture_output=True)
  except BaseException:
   for p in reversed(moved):shutil.rmtree(p)
   raise
 print('PASS: 81 Xe userspace files installed into the separate assembly Data volume')
 print('No System, live Data, EFI, snapshot or boot selection changed by this helper.')

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for name in ('payload','system','data'):p.add_argument('--'+name,type=Path,required=True)
 p.add_argument('--data-uuid',required=True)
 try:install(p.parse_args())
 except (OSError,ValueError,KeyError,subprocess.CalledProcessError) as e:p.exit(1,'STOP: '+str(e)+'\n')
