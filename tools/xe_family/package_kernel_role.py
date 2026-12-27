#!/usr/bin/env python3
"""Package the local Xe GG2 kernel role and a separate trial EFI kext.

Copies checked inputs into a new output directory. Never edits an EFI, installed
System, collection, snapshot or the source stock extensions role.
"""
import argparse
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import plistlib
import shutil
import stat
import subprocess
import sys

EXT=Path('System/Library/Extensions')
sys.path.insert(0,str(Path(__file__).resolve().parent))
from targets import target
KEXTS=('AppleIntelTGLGraphics','AppleIntelTGLGraphicsFramebuffer','AppleIntelTGLCompat')
def sha(path):
    with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def run(*args):
    r=subprocess.run([str(x) for x in args],capture_output=True,text=True)
    if r.returncode:raise ValueError(r.stderr[-2000:])
def build(a):
    selected=target(a.family)
    pci='0x'+selected['device']+'8086'
    if os.geteuid()==0:raise ValueError('run without sudo')
    if a.output.exists():raise ValueError('output already exists')
    for path in (a.stock_role,a.wex_build,a.graphics,a.hao,a.gfx):
        if a.output.resolve().is_relative_to(path.resolve()) or path.resolve().is_relative_to(a.output.resolve()):
            raise ValueError('output overlaps input')
    sys.path.insert(0,str(a.gfx/'tools'))
    from intel_igpu_hao_role import verify_stock
    manifest,rows=verify_stock(a.stock_role)
    for name in KEXTS:
        if (a.stock_role/'payload/extensions'/EXT/(name+'.kext')).exists():
            raise ValueError('stock already contains '+name)
    a.output.mkdir(parents=True)
    role=a.output/'extensions-role'
    shutil.copytree(a.stock_role,role,copy_function=shutil.copyfile,symlinks=True)
    # copyfile respects the caller umask; restore every staged stock mode, which
    # is part of the role's content identity and must not be normalized away.
    for p in a.stock_role.rglob('*'):
        if not p.is_symlink():os.chmod(role/p.relative_to(a.stock_role),stat.S_IMODE(p.stat().st_mode))
    for name in KEXTS:
        source=(a.wex_build if name=='AppleIntelTGLCompat' else a.graphics/'Tahoe.pkg/Payload/Library/Extensions')/(name+'.kext')
        dest=role/'payload/extensions'/EXT/(name+'.kext')
        shutil.copytree(source,dest,symlinks=True)
        info=dest/'Contents/Info.plist';data=plistlib.loads(info.read_bytes())
        data['HAOCandidate']=selected['candidate']
        if name!='AppleIntelTGLCompat':
            personalities={}
            for key,entry in data['IOKitPersonalities'].items():
                if pci in entry.get('IOPCIPrimaryMatch','').lower():
                    entry=copy.deepcopy(entry);entry['IOPCIPrimaryMatch']=pci;personalities[key]=entry
            if len(personalities)!=1:raise ValueError('expected one exact native target personality: '+name)
            data['IOKitPersonalities']=personalities
        info.write_bytes(plistlib.dumps(data))
        # Released bundles also carry a kasan executable. Seal every local
        # code object before the bundle, retaining their code and file set.
        for path in sorted(dest.rglob('*')):
            if path.is_file() and not path.is_symlink():
                with path.open('rb') as stream:magic=stream.read(4)
                if magic==bytes.fromhex('cffaedfe'):
                    run('/usr/bin/codesign','--force','--sign','-','--timestamp=none','--signature-size','0',path)
        run('/usr/bin/codesign','--force','--sign','-','--timestamp=none','--signature-size','0',dest)
        run('/usr/bin/codesign','--verify','--deep','--strict',dest)
        for path in sorted([dest,*dest.rglob('*')]):
            relative=str(path.relative_to(role/'payload/extensions'))
            row={'role':'extensions','path':relative,'uid':0,'gid':0,'flags':'80020',
                 'mtime_ns':None,'xattrs':{},'metadata_source':'HAO Xe GG2 local candidate',
                 'source':'xe-gg2/'+relative}
            if path.is_symlink():row.update(kind='symlink',mode='777',link_target=os.readlink(path))
            elif path.is_dir():row.update(kind='directory',mode='755')
            else:row.update(kind='file',mode=format(stat.S_IMODE(path.stat().st_mode),'o'),size=path.stat().st_size,sha256=sha(path))
            rows[relative]=row
    manifest['entries']=[rows[k] for k in sorted(rows)]
    manifest['totals']['extensions']={
        'files':sum(r['kind']=='file' for r in rows.values()),
        'symlinks':sum(r['kind']=='symlink' for r in rows.values()),
        'directories':sum(r['kind']=='directory' for r in rows.values()),
        'regular_bytes':sum(r.get('size',0) for r in rows.values() if r['kind']=='file')}
    manifest['hao_xe_candidate']={'identity':selected['candidate'],'pci_id':selected['pci_id'],
        'target_build':'26B131','kernel_extensions':list(KEXTS),'stock_manifest_sha256':sha(a.stock_role/'manifest.json'),
        'userspace_location':'separate Data Library/GPUBundles payload',
        'wex_location':'separate trial EFI kext; never add a hard EFI-only dependency to Compat'}
    (role/'manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    efi=a.output/'efi-kexts/WhateverXe.kext'
    shutil.copytree(a.wex_build/'WhateverXe.kext',efi,symlinks=True)
    info=efi/'Contents/Info.plist';data=plistlib.loads(info.read_bytes());data['HAOCandidate']=selected['candidate'];info.write_bytes(plistlib.dumps(data))
    run('/usr/bin/codesign','--force','--sign','-','--timestamp=none','--signature-size','0',efi)
    run('/usr/bin/codesign','--verify','--deep','--strict',efi)
    spec=importlib.util.spec_from_file_location('xe_role_lock',a.hao/'pipeline/lock.py');lock=importlib.util.module_from_spec(spec);spec.loader.exec_module(lock)
    digest=lock.row_sha256(str(role),without=('build.json',))
    record={'operation':'hao-xe-extensions','candidate':selected['candidate'],'family':a.family,
            'hao_role_sha256':digest,'manifest_sha256':sha(role/'manifest.json'),
            'kernel_kexts_to_verify':list(KEXTS),'physical_status':'not boot-tested on Xe',
            'kernel_collection_status':'requires final link and UUID inspection',
            'installed_system_efi_snapshot_changes':False}
    (role/'build.json').write_text(json.dumps(record,indent=2,sort_keys=True)+'\n')
    print(json.dumps(record,indent=2))
if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--family',required=True)
    for name in ('stock-role','wex-build','graphics','hao','gfx','output'):
        cli.add_argument('--'+name,dest=name.replace('-','_'),type=Path,required=True)
    try:build(cli.parse_args())
    except (OSError,ValueError) as error:cli.exit(1,f'STOP: {error}\n')
