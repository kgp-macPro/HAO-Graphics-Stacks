"""Finalize a declared Kaby role after KDK merge, before collection linking.

Source roles and references are immutable. The installed compiler variant has
its own record and is verified against the original unsigned section bytes.
"""
import hashlib
import json
import os
from pathlib import Path
import plistlib
import runpy
import shutil
import stat
import struct
import subprocess
import sys
import tempfile

if 'fix' not in globals():
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from compiler_fix import fix, LLVM

MANIFEST_SHA = '7fa7ae1f2b62f287c2842e84fa028a53f364b4df0c606d00c53b63c60c10a250'
EXT = 'System/Library/Extensions/'
PLUGIN = EXT+'AppleIntelGraphicsShared.bundle/Contents/MacOS/libMTLIGCCompilerPlugin.dylib'
RECORD = 'usr/share/hao-gpu/kaby-26B131.json'


def require(ok, message):
    if not ok: raise ValueError(message)


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()


def run(*args):
    r=subprocess.run(list(map(str,args)),capture_output=True)
    require(r.returncode==0,(r.stdout+r.stderr).decode(errors='replace'))
    return r.stdout


def source(artifact):
    require(sha(artifact/'manifest.json')==MANIFEST_SHA,'Expected the unchanged verified Kaby role manifest')
    m=json.loads((artifact/'manifest.json').read_text())
    details=m['offline_gpu_role']
    require(details['family']=='kaby','Expected Kaby role')
    roots=[EXT+n for n in details['source_extension_roots']]
    require(all(Path(p).parent.as_posix()==EXT.rstrip('/') for p in roots),'Invalid GPU root')
    rows={r['path']:r for r in m['entries'] if any(r['path']==p or r['path'].startswith(p+'/') for p in roots)}
    require(len(rows)==132 and PLUGIN in rows,'Incomplete original Kaby inventory')
    return m,roots,rows


def compare(root,roots,rows,overrides=None,modes=True):
    actual=set()
    for name in roots:
        start=root/name
        if start.exists():
            actual.add(name)
            for parent,dirs,files in os.walk(start,followlinks=False):
                actual.update((Path(parent)/n).relative_to(root).as_posix() for n in dirs+files)
    require(actual==set(rows),'Missing or extra GPU paths: '+', '.join(sorted(actual^set(rows))[:8]))
    for name,r in rows.items():
        p=root/name
        require(not modes or stat.S_IMODE(p.lstat().st_mode)==int(r['mode'],8),'GPU mode differs: '+name)
        if r['kind']=='file':
            require(p.is_file() and not p.is_symlink() and sha(p)==(overrides or {}).get(name,r['sha256']),
                    'GPU bytes/type differ: '+name)
        elif r['kind']=='directory':require(p.is_dir() and not p.is_symlink(),'GPU directory differs: '+name)
        elif r['kind']=='symlink':require(p.is_symlink() and os.readlink(p)==r['link_target'],'GPU link differs: '+name)
        else:raise ValueError('Unknown manifest entry kind')


def unsigned(data):
    b=bytearray(data);at=32;signature=None
    require(b[:4]==bytes.fromhex('cffaedfe'),'Expected thin Mach-O')
    for _ in range(struct.unpack_from('<I',b,16)[0]):
        cmd,size=struct.unpack_from('<II',b,at)
        require(size>=8 and at+size<=len(b),'Malformed Mach-O command')
        if cmd==0x19 and bytes(b[at+8:at+24]).rstrip(b'\0')==b'__LINKEDIT':
            b[at+32:at+40]=bytes(8);b[at+48:at+56]=bytes(8)
        if cmd==0x1d:
            signature=struct.unpack_from('<I',b,at+8)[0];b[at+12:at+16]=bytes(4)
        at+=size
    require(signature is not None,'Missing code signature allocation')
    return bytes(b[:signature])


def require_ad_hoc(data):
    # This operation updates an existing ad-hoc signature, never an Apple or
    # developer identity. HAO's pinned normalizer rehashes its code pages.
    at=32;offset=None;allocation=None
    for _ in range(struct.unpack_from('<I',data,16)[0]):
        cmd,size=struct.unpack_from('<II',data,at)
        if cmd==0x1d:offset,allocation=struct.unpack_from('<II',data,at+8)
        at+=size
    require(offset is not None,'Missing original signature')
    magic,length,count=struct.unpack_from('>III',data,offset)
    require(magic==0xfade0cc0 and offset+allocation==len(data) and
            12+count*8<=length<=allocation,'Invalid signature superblob')
    directories=[]
    for i in range(count):
        _,relative=struct.unpack_from('>II',data,offset+12+i*8)
        blob=offset+relative
        blob_magic,blob_length=struct.unpack_from('>II',data,blob)
        require(relative>=12+count*8 and relative+blob_length<=length,'Signature blob exceeds declared superblob')
        if blob_magic==0xfade0c02:
            directories.append(struct.unpack_from('>I',data,blob+12)[0])
    require(directories and all(flags&2 for flags in directories),'Expected an already ad-hoc signed compiler')
    # The pinned reference contains 15 nonzero, unreferenced allocation-tail
    # bytes after all signature blobs. Clear only this padding before pin().
    result=bytearray(data);result[offset+length:offset+allocation]=bytes(allocation-length)
    return bytes(result)


def signatures(root,roots,rows):
    bundles=images=0
    for name in roots:
        if (root/name/'Contents/Info.plist').is_file():
            run('/usr/bin/codesign','--verify','--deep','--strict',root/name);bundles+=1
    for name,r in rows.items():
        if r['kind']=='file':
            with (root/name).open('rb') as f:header=f.read(4)
            if header in (bytes.fromhex('cffaedfe'),bytes.fromhex('cafebabe')):
                run('/usr/bin/codesign','--verify','--strict',root/name);images+=1
    return {'complete_code_objects':bundles,'signed_macho_files':images}


def verify(artifact,system,require_fix=False):
    _,roots,rows=source(artifact)
    require(plistlib.loads((system/'System/Library/CoreServices/SystemVersion.plist').read_bytes())
            ['ProductBuildVersion']=='26B131','Expected 26B131 System')
    record_path=system/RECORD;overrides={};variant='original role'
    if record_path.exists():
        r=json.loads(record_path.read_text())
        require(r.get('format')==1 and r.get('source_manifest_sha256')==MANIFEST_SHA and
                r.get('llvm_provider')==LLVM and r.get('compiler_path')==PLUGIN,
                'Compiler finalization provenance differs')
        expected,proof=fix((artifact/'payload/extensions'/PLUGIN).read_bytes())
        require(unsigned((system/PLUGIN).read_bytes())==unsigned(expected),
                'Installed compiler differs beyond the documented header/provider/signature correction')
        require(r.get('compiler_fix')==proof and sha(system/PLUGIN)==r.get('compiler_sha256'),
                'Compiler finalization record differs')
        overrides={PLUGIN:r['compiler_sha256']};variant='post-KDK compiler/LLVM variant'
    else:require(not require_fix,'Missing pre-KC compiler finalization record; do not transfer/boot this fresh image')
    compare(system,roots,rows,overrides)
    counts=signatures(system,roots,rows)
    return dict(status='PASS',gpu_entries=len(rows),variant=variant,**counts,
                source_manifest_sha256=MANIFEST_SHA,compiler_sha256=sha(system/PLUGIN))


def finalize(artifact,system,donor):
    manifest=json.loads((artifact/'manifest.json').read_text())
    if manifest.get('offline_gpu_role',{}).get('family')!='kaby':
        print('Kaby post-KDK finalizer: not selected; AMD/other roles unchanged');return
    require(system.resolve()!=Path('/'),'Refusing the running System root')
    m,roots,rows=source(artifact)
    compare(artifact/'payload/extensions',roots,rows,modes=False)
    require(plistlib.loads((system/'System/Library/CoreServices/SystemVersion.plist').read_bytes())
            ['ProductBuildVersion']=='26B131','Expected offline 26B131 System')
    # Use HAO's normal complete-root replacement and installed metadata rules.
    with tempfile.TemporaryDirectory(prefix='post-kdk-kaby-') as tmp:
        partial=Path(tmp)
        (partial/'manifest.json').write_text(json.dumps(dict(m,entries=list(rows.values()))))
        (partial/'payload').symlink_to((artifact/'payload').resolve(),target_is_directory=True)
        installer=runpy.run_path(str(donor))
        installer['install_native'](partial,system,'extensions')
    compare(system,roots,rows)
    p=system/PLUGIN;original=p.read_bytes();require_ad_hoc(original)
    data,proof=fix(original)
    # Recovery has no Xcode codesign_allocate. Reuse HAO's already staged,
    # pinned ad-hoc normalizer; no allocation or new signing identity is needed.
    data=installer['adhoc_signature'].pin_bytes(require_ad_hoc(data));st=p.stat()
    os.chflags(p,st.st_flags & ~0x000e0006)
    fd,tmp=tempfile.mkstemp(prefix='.kaby-compiler-',dir=p.parent)
    try:
        with os.fdopen(fd,'wb') as f:f.write(data)
        os.chown(tmp,st.st_uid,st.st_gid);os.chmod(tmp,stat.S_IMODE(st.st_mode))
        os.replace(tmp,p);os.chflags(p,st.st_flags & ~0x20)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
    record=dict(format=1,target_build='26B131',source_manifest_sha256=MANIFEST_SHA,
                compiler_path=PLUGIN,compiler_sha256=sha(p),llvm_provider=LLVM,compiler_fix=proof,
                signer='pinned HAO tahoe-donors/adhoc_signature.py; existing ad-hoc identity only',
                order='KDK merge -> complete GPU role -> compiler/LLVM -> KernelCollections')
    destination=system/RECORD;destination.parent.mkdir(parents=True,exist_ok=True)
    destination.write_text(json.dumps(record,indent=2)+'\n');destination.chmod(0o644)
    report=verify(artifact,system,require_fix=True)
    print(json.dumps(report,indent=2))

