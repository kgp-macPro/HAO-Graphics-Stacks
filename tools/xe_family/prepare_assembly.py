#!/usr/bin/env python3
"""Prepare a private exact-target XeD HAO source overlay from an owner EFI reference.

Only a new output directory is written. Registration is a separate command.
The original Tahoe EFI, HAO source and candidate remain unchanged.
"""
import argparse
import copy
import importlib.util
import json
import os
from pathlib import Path
import plistlib
import shutil
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build import PINS,sha,inventory
from check import check

from targets import target as family_target
GUID='7C436110-AB2A-4BBB-A880-FE41995C9F82'
FLAGS=('-wex-haogg','-lilubetaall','-allow3d','-disablegfxfirmware')

def load_module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def prepare(a):
 if os.geteuid()==0:raise ValueError('prepare without sudo')
 if a.output.exists() or a.output.is_symlink():raise ValueError('new output required')
 out=a.output.resolve()
 for p in (a.hao,a.candidate,a.efi,a.ocvalidate):
  p=p.resolve()
  if p.is_relative_to(out) or out.is_relative_to(p):raise ValueError('output overlaps input')
 if subprocess.check_output(['git','-C',str(a.hao),'rev-parse','HEAD'],text=True).strip()!=PINS['hao']:
  raise ValueError('HAO source revision differs')
 if 'board_reference' not in (a.hao/'pipeline/stages/build-efi.py').read_text():
  raise ValueError('apply the published X299 Intel-host source patch first')
 candidate=check(a.candidate.resolve())
 selected_target=family_target(candidate['family']);target_name='xelp_'+selected_target['device'];prefix='xelp'+selected_target['device'];recipe_name='hao-'+prefix+'-data'
 original=inventory(a.efi.resolve())
 if any(p.is_symlink() for p in a.efi.rglob('*')):raise ValueError('EFI reference must not contain symlinks')
 cfg=plistlib.loads((a.efi/'OC/config.plist').read_bytes())
 model=cfg.get('PlatformInfo',{}).get('Generic',{}).get('SystemProductName')
 if not model:raise ValueError('working EFI SMBIOS required')
 for name in ('BOOT/BOOTx64.efi','OC/OpenCore.efi','OC/Drivers/OpenRuntime.efi'):
  if not (a.efi/name).is_file():raise ValueError('missing reference EFI file: '+name)
 adds=cfg['Kernel']['Add']
 if any(k.get('Enabled') and k['BundlePath']=='WhateverGreen.kext' for k in adds):
  raise ValueError('enabled WhateverGreen conflicts with WhateverXe; review the board reference first')
 lilu=[k for k in adds if k.get('Enabled') and k['BundlePath']=='Lilu.kext']
 if len(lilu)!=1:raise ValueError('exactly one enabled Lilu required')
 ver=plistlib.loads((a.efi/'OC/Kexts/Lilu.kext/Contents/Info.plist').read_bytes())['CFBundleVersion']
 if tuple(int(x) for x in ver.split('.'))<(1,7,2):raise ValueError('Lilu 1.7.2 or newer required in the owner EFI')
 locks=load_module(a.hao/'pipeline/lock.py','xe_locks')
 dirs=[a.hao/'pipeline/inputs/golden/26B131',a.hao/'pipeline/inputs/25G342',a.hao/'pipeline/inputs/common']
 row=next((d for d in dirs if (d/'tahoe_native_donors').is_file()),None)
 if row is None:raise ValueError('register the native Tahoe donor role first')
 wanted,_=locks.rows(str(row))['tahoe_native_donors']
 if len(wanted)!=64 or any(c not in '0123456789abcdef' for c in wanted):raise ValueError('native Tahoe role must be hash-pinned')
 native=Path(locks.path(str(row),'tahoe_native_donors'))
 apfs=native/'payload/system/usr/standalone/i386/apfs_aligned.efi'
 if not apfs.is_file() or apfs.is_symlink():raise ValueError('locked native Tahoe donor lacks regular apfs_aligned.efi')
 out.mkdir(parents=True)
 reference=out/'trial-reference';efi=reference/'EFI'
 shutil.copytree(a.efi,efi)
 # Modify the new trial reference only. Keep the original hardware wiring,
 # ACPI, SMBIOS and all unrelated board settings.
 old=efi/'OC/Kexts/WhateverXe.kext'
 if old.exists():shutil.rmtree(old)
 shutil.copytree(a.candidate/'kernel/efi-kexts/WhateverXe.kext',old)
 cfg['Kernel']['Add']=[k for k in adds if k['BundlePath']!='WhateverXe.kext']
 li=next(i for i,k in enumerate(cfg['Kernel']['Add']) if k.get('Enabled') and k['BundlePath']=='Lilu.kext')
 cfg['Kernel']['Add'][li]['MinKernel']='';cfg['Kernel']['Add'][li]['MaxKernel']=''
 cfg['Kernel']['Add'].insert(li+1,dict(Arch='x86_64',BundlePath='WhateverXe.kext',Comment='HAO experimental '+selected_target['pci_id']+' / native Darwin27.2.0',Enabled=True,
     ExecutablePath='Contents/MacOS/WhateverXe',PlistPath='Contents/Info.plist',MinKernel='27.2.0',MaxKernel='27.2.0'))
 nv=cfg['NVRAM'].setdefault('Add',{}).setdefault(GUID,{})
 args=nv.get('boot-args','').split()
 for flag in FLAGS:
  if flag not in args:args.append(flag)
 nv['boot-args']=' '.join(args);nv.pop('prev-lang:kbd',None)
 deletes=cfg['NVRAM'].setdefault('Delete',{}).setdefault(GUID,[])
 if 'prev-lang:kbd' not in deletes:deletes.append('prev-lang:kbd')
 drivers=cfg['UEFI']['Drivers'];found=[d for d in drivers if d['Path']=='apfs_aligned.efi']
 if len(found)>1:raise ValueError('duplicate APFS driver')
 if found:found[0]['Enabled']=True
 else:drivers.append(dict(Arguments='',Comment='HAO aligned APFS driver from locked native Tahoe donor',Enabled=True,LoadEarly=False,Path='apfs_aligned.efi'))
 shutil.copyfile(apfs,efi/'OC/Drivers/apfs_aligned.efi')
 (efi/'OC/config.plist').write_bytes(plistlib.dumps(cfg))
 subprocess.run([str(a.ocvalidate.resolve()),str(efi/'OC/config.plist')],check=True,capture_output=True)
 target=copy.deepcopy(json.loads((a.hao/'pipeline/targets/generic.json').read_text()))
 target.update(model=model,generic=False,gpu=selected_target['label']+' physical/effective '+selected_target['pci_id'],
   comment='Experimental '+selected_target['family']+' owner-reference target. No Golden Gate hardware result.',
   efi_build={'base':'board_reference','row':target_name+'_reference_efi','comment':'Private trial derivative of the owner Tahoe EFI; never X299/Z790 EFI'})
 target.pop('board_id',None)
 target['facts']['cpu']['class']=selected_target['cpu']
 target['facts']['cpu']['why']='Generic HAO baseline for the specified Intel CPU family with AVX2. Actual owner EFI/CPU boot qualification pending.'
 if 'AVX2' not in target['facts']['cpu']['flags']:target['facts']['cpu']['flags'].append('AVX2')
 reasons=load_module(a.hao/'patches/hao-opencore/src/config_reasons.py','xe_reasons')
 config_hash=sha(efi/'OC/config.plist')
 platform={'opencore_reasons':{k:'Owner reference setting retained in the private exact-target XeD trial, config SHA256 '+config_hash+'; Golden Gate hardware qualification pending.' for k in reasons.elements(cfg)},
           'kext_provenance':{},'qualification':'offline experimental; no target Golden Gate boot'}
 for k in cfg['Kernel']['Add']:
  if not k.get('Enabled'):continue
  name=k['BundlePath'].split('/Contents/')[0];folder=efi/'OC/Kexts'/name
  if not folder.is_dir():raise ValueError('enabled kext missing: '+name)
  platform['kext_provenance'][name]={'kind':'contributor-supplied','source':'private owner reference / exact generated HAO Xe candidate; release identity retained in local records',
      'files':{str(p.relative_to(folder)):sha(p) for p in folder.rglob('*') if p.is_file()}}
 target['platform_data']=platform
 overlay=out/'source-overlay'
 def write(rel,data):
  p=overlay/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(data)
 write('pipeline/targets/'+target_name+'.json',json.dumps(target,indent=2)+'\n')
 write('pipeline/profiles/'+target_name+'.json',json.dumps({'target':target_name,'packs':[],'recipes':[],'release':False},indent=2)+'\n')
 entries=(a.hao/'pipeline/sets/generic.txt').read_text().splitlines()
 entries=[n for n in entries if n.strip()!='opencore-generic']
 entries.append(recipe_name)
 write('pipeline/sets/'+target_name+'.txt','\n'.join(entries)+'\n')
 assembly=json.loads((a.hao/'pipeline/assemblies/generic-26B131.json').read_text())
 assembly.update(target=target_name,patch_set=target_name,repo='store/images/'+target_name+'-26B131')
 assembly['inputs']['extensions']=prefix+'_extensions'
 write('pipeline/assemblies/'+target_name+'-26B131.json',json.dumps(assembly,indent=2)+'\n')
 data=out/'data-role';shutil.copytree(a.candidate/'userspace/Library',data/'Library',symlinks=True)
 role=a.candidate/'kernel/extensions-role'
 manifest=json.loads((role/'manifest.json').read_text())
 selected={r['path']:r for r in manifest['entries'] if r['kind']=='file' and any(r['path'].startswith('System/Library/Extensions/'+n+'.kext/') for n in ('AppleIntelTGLGraphics','AppleIntelTGLGraphicsFramebuffer','AppleIntelTGLCompat'))}
 (data/'payload-record.json').write_text(json.dumps({'files':inventory(data/'Library'),'kernel_files':selected},indent=2,sort_keys=True)+'\n')
 recipe=overlay/'patches'/recipe_name;(recipe/'src').mkdir(parents=True)
 shutil.copyfile(Path(__file__).with_name('install_data.py'),recipe/'src/install_data.py')
 (recipe/'apply.sh').write_text('#!/bin/sh\nset -eu\n"$OCLP_PYTHON" -I "$P/src/install_data.py" --payload "$P/inputs/'+prefix+'_userspace" --system "$SYS" --data "$DATA" --data-uuid "$DATU"\n')
 patch={'revision':1,'stage':'post','pack':'base','status':'experiment','validated':False,'inputs':[prefix+'_userspace'],
        'requires':{'os':['26B131'],'donor':['25G342'],'cpu':'any','gpu':'any','firmware':'any'},
        'files':[{'path':'Library/GPUBundles/'+n,'tree':True,'origin':{'kind':'tahoe','row':prefix+'_userspace','name':n,'note':'Exact 0.4.6 Common/Tahoe Xe payload plus source-documented Golden Gate adapters; offline assembly Data only'}} for n in ('AppleIntelTGLGraphicsGLDriver.bundle','AppleIntelTGLGraphicsMTLDriver.bundle','AppleIntelTGLGraphicsVADriver.bundle','XeCompilerAdapter.bundle','XeOpenCL')]}
 (recipe/'patch.json').write_text(json.dumps(patch,indent=2)+'\n')
 for row,path,without in [(prefix+'_extensions',role,('build.json',)),(prefix+'_userspace',data,()),(target_name+'_reference_efi',reference,())]:
  digest=locks.row_sha256(str(path),without=without)
  destination={prefix+'_extensions':'store/artifacts/'+prefix+'-extensions',prefix+'_userspace':'store/artifacts/'+prefix+'-userspace',target_name+'_reference_efi':'store/artifacts/'+prefix+'-reference-efi'}[row]
  write('pipeline/inputs/25G342/'+row,('# hash: without build.json\n' if without else '')+digest+' '+destination+'\n')
 if inventory(a.efi.resolve())!=original:raise ValueError('original EFI changed')
 record={'candidate_sha256':sha(a.candidate/'candidate.json'),'original_efi_inventory':original,'trial_efi_inventory':inventory(efi),
         'artifact_sources':{'store/artifacts/'+prefix+'-extensions':str(role.resolve()),'store/artifacts/'+prefix+'-userspace':str(data.resolve()),'store/artifacts/'+prefix+'-reference-efi':str(reference.resolve())},'artifact_inventories':{str(p.resolve()):inventory(p) for p in (role,data,reference)},'source_overlay_inventory':inventory(overlay),'hao_revision':PINS['hao'],'family':selected_target['family'],'target':target_name,
         'original_efi_changed':False,'status':'prepared only; final HAO collection binding and target boot pending'}
 (out/'prepared.json').write_text(json.dumps(record,indent=2,sort_keys=True)+'\n')
 print('PASS: new private source overlay, 81-file Data role and exact-target trial EFI prepared')
 print('Original Tahoe EFI and HAO checkout unchanged. Register only with register_assembly.py.')

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for name in ('hao','candidate','efi','ocvalidate','output'):p.add_argument('--'+name,type=Path,required=True)
 try:prepare(p.parse_args())
 except (OSError,ValueError,KeyError,StopIteration,subprocess.CalledProcessError) as e:p.exit(1,'STOP: '+str(e)+'\n')
