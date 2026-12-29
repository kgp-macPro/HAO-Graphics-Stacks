#!/usr/bin/env python3
"""Audit the selected snapshot in a regular-file ZBook image before transfer.

Only attaches the supplied file read-only. No EFI mount/write, physical disk
write, snapshot selection, collection build or automatic boot is performed.
"""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import plistlib
import re
import subprocess
import sys
import tempfile
import time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from finalize_kaby_gpu import require,sha,run,verify


def disk(*args):return plistlib.loads(run('/usr/sbin/diskutil',*args))


def attached_whole(entities):
    # Same GPT/APFS-pair and slice-only cases as the Z790 final image audit.
    entries=[r.get('dev-entry','') for r in entities]
    gpt=[r['dev-entry'] for r in entities if r.get('content-hint')=='GUID_partition_scheme'
         and re.fullmatch(r'/dev/disk\d+',r.get('dev-entry',''))]
    if len(gpt)==1 and gpt[0]+'s1' in entries:return gpt[0]
    require(not gpt,'Ambiguous GPT image disk')
    candidates={m.group(1) for n in entries if (m:=re.fullmatch(r'(/dev/disk\d+)s\d+',n))}
    wholes=[n for n in entries if re.fullmatch(r'/dev/disk\d+',n)]
    require(not wholes and len(candidates)==1 and next(iter(candidates))+'s1' in entries,
            'Cannot identify one GPT image disk')
    return candidates.pop()


def detach(device):
    for attempt in range(7):
        r=subprocess.run(['/usr/bin/hdiutil','detach',device],capture_output=True)
        if r.returncode==0:return
        if attempt<6 and (r.returncode==16 or b'Resource busy' in r.stderr):time.sleep(3)
        else:raise ValueError('Could not detach read-only image: '+r.stderr.decode(errors='replace'))


def audit(a):
    require(os.geteuid()==0,'Use sudo on the Intel maintenance host for the read-only snapshot mount')
    require(a.image.is_file() and not a.image.is_symlink(),'Supply a regular target.img file, not a disk device')
    require(not a.report.exists(),'Preserve the existing report; choose a new --report')
    image=a.image.resolve();before=image.stat()
    helper=Path(__file__).resolve().parents[1]/'snapshots/snapshot.py'
    spec=importlib.util.spec_from_file_location('zbook_image_snapshot',helper)
    engine=importlib.util.module_from_spec(spec);spec.loader.exec_module(engine)
    attached=plistlib.loads(run('/usr/bin/hdiutil','attach','-readonly','-nomount','-nobrowse',
                               '-owners','on','-imagekey','diskimage-class=CRawDiskImage','-plist',image))
    whole=None
    try:
        whole=attached_whole(attached['system-entities']);node=whole.removeprefix('/dev/')
        require(disk('info','-plist',whole).get('VirtualOrPhysical')=='Virtual','Expected a virtual image disk')
        containers=[]
        for c in disk('apfs','list','-plist')['Containers']:
            if any(disk('info','-plist',s['DeviceIdentifier']).get('ParentWholeDisk')==node
                   for s in c['PhysicalStores']):containers.append(c)
        require(len(containers)==1,'Expected one APFS container belonging to this file image')
        c=containers[0];systems=[v for v in c['Volumes'] if 'System' in v.get('Roles',[])]
        require(len(systems)==1,'Expected one System volume in the file image')
        system=systems[0]['DeviceIdentifier'];snapshot=engine.selected(engine.snapshots(system))
        with tempfile.TemporaryDirectory(prefix='zbook-image-audit-') as tmp:
            with engine.mounted(system,Path(tmp)/'snapshot',snapshot=snapshot) as root:
                result=verify(a.role.resolve(),root,require_fix=True)
                collections={n:sha(root/'System/Library/KernelCollections'/n) for n in
                             ('BootKernelExtensions.kc','SystemKernelExtensions.kc')}
        result.update(snapshot=snapshot,container_uuid=c['APFSContainerUUID'],
                      system_uuid=systems[0]['APFSVolumeUUID'],collection_sha256=collections)
    finally:
        if whole:detach(whole)
    after=image.stat()
    require((before.st_ino,before.st_size,before.st_mtime_ns)==(after.st_ino,after.st_size,after.st_mtime_ns),
            'Image changed during the read-only audit')
    image_hash=sha(image);end=image.stat()
    require((after.st_ino,after.st_size,after.st_mtime_ns)==(end.st_ino,end.st_size,end.st_mtime_ns),
            'Image changed while hashing')
    result.update(image=str(image),image_bytes=after.st_size,image_sha256=image_hash,
                  scope='selected snapshot, GPU inventory and compiler/provider headers; no hardware claim',
                  efi_modified=False,physical_disk_written=False)
    with a.report.open('x') as out:out.write(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--image',type=Path,required=True);p.add_argument('--role',type=Path,required=True)
    p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    try:audit(a)
    except (OSError,RuntimeError,ValueError,KeyError,subprocess.CalledProcessError) as e:
        p.exit(1,'STOP: '+str(e)+'\n')
