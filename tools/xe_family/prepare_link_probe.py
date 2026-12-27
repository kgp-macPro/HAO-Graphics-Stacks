#!/usr/bin/env python3
"""Prepare a private root-only kmutil proof; never operate on mounted volumes."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import plistlib
import runpy
import shutil
import struct
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import inventory, sha
from check import check
from install_data import KERNEL

KDK_PREPARER_SHA256='3b721fe62179da80235663aa90cea543514b6d4018579ffe98a604da563b1dba'
# Canonical release-overlay file SHA256/mode/symlink inventory from the
# already pinned 25G342 KDK and the same Intel preparer used by HAO assembly.
KDK_OVERLAY_SHA256='9cf35e8037638db5dc34cf499ede6982c18e1ad9959b1378334b8833ba815b95'
XE_NAMES=('AppleIntelTGLGraphics','AppleIntelTGLGraphicsFramebuffer','AppleIntelTGLCompat')


def dependencies(root):
    """Check real bundle metadata-to-executable closure before requesting root.

    This is not a kernel linker or an OSBundleCompatibleVersion verifier.
    It catches missing KDK executables without changing dependency declarations.
    """
    providers={}
    for path in sorted(root.glob('**/Info.plist')):
        info=plistlib.loads(path.read_bytes())
        ident=info.get('CFBundleIdentifier')
        if not ident:continue
        providers.setdefault(ident,[]).append((path,info))
    queue=['com.apple.driver.AppleIntelTGLGraphics',
           'com.apple.driver.AppleIntelTGLGraphicsFramebuffer','org.b00t0x.AppleIntelTGLCompat']
    visited={}
    while queue:
        ident=queue.pop(0)
        if ident in visited:continue
        matches=[]
        for path,info in providers.get(ident,[]):
            name=info.get('CFBundleExecutable')
            executable=(path.parent/'MacOS'/name if path.parent.name=='Contents' else path.parent/name) if name else None
            if executable is not None:
                if not executable.is_file():continue
                if not executable.resolve().is_relative_to(root.resolve()):raise ValueError('external dependency executable: '+ident)
                with executable.open('rb') as stream:header=stream.read(8)
                if header!=struct.pack('<II',0xfeedfacf,0x1000007):continue
            matches.append((path,info,executable))
        if len(matches)!=1:raise ValueError('missing or ambiguous x86_64 dependency executable: '+ident)
        path,info,executable=matches[0]
        # Apple's architecture-specific Info.plist key replaces the generic
        # dictionary. Merging both would invent ARM-only dependencies.
        libraries=info.get('OSBundleLibraries_x86_64',info.get('OSBundleLibraries',{}))
        visited[ident]={'info':str(path.relative_to(root)),
            'executable':str(executable.relative_to(root)) if executable else None,
            'executable_sha256':sha(executable) if executable else None,
            'requires':libraries}
        queue.extend(libraries)
    return visited


RUNNER = r'''#!/usr/bin/env python3
import hashlib,json,os,pathlib,subprocess,sys
BASE=pathlib.Path(__file__).resolve().parent
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    if os.geteuid()!=0:raise ValueError('Run this private offline check with sudo.')
    plan=json.loads((BASE/'probe.json').read_text())
    if str(BASE)!=plan['private_directory']:raise ValueError('probe moved; prepare a new one')
    if digest(pathlib.Path(plan['candidate'])/'candidate.json')!=plan['candidate_json_sha256']:raise ValueError('candidate record changed')
    root=BASE/'root'
    if root.is_symlink() or root.resolve()!=root:raise ValueError('unsafe private root')
    # Validate all inputs before changing ownership. No hardlinks into source
    # candidates and no symlink traversal when applying ownership.
    actual={}
    for p in sorted(BASE.rglob('*')):
        rel=str(p.relative_to(BASE))
        if rel=='probe.json' or rel.startswith('root/.xe-kc-proof/') or rel in ('root/.xe-kc-proof','boot-root.log','exact-kc-proof.json'):continue
        if p.is_symlink():actual[rel]={'kind':'symlink','target':os.readlink(p)}
        elif p.is_file():
            if p.stat().st_nlink!=1:raise ValueError('hardlinked input: '+rel)
            actual[rel]={'kind':'file','sha256':digest(p),'mode':format(p.stat().st_mode&0o777,'04o')}
        elif not p.is_dir():raise ValueError('special file: '+rel)
    if actual!=plan['inputs']:raise ValueError('private input inventory differs')
    for p in (root,*root.rglob('*')):
        if '.xe-kc-proof' in p.parts:continue
        os.chown(p,0,0,follow_symlinks=False)
    out=root/'.xe-kc-proof'
    if out.exists():raise ValueError('proof output exists; retain it and inspect the report')
    out.mkdir(mode=0o755)
    command=[str(BASE/'kmutil'),'create','-a','x86_64','--allow-missing-kdk',
        '--no-authorization','--verbose','-R',str(root),'-k',str(root/'System/Library/Kernels/kernel'),
        '-V','release','-B','/.xe-kc-proof/BootKernelExtensions.kc',
        '--repository',str(root/'System/Library/Extensions'),'--explicit-only','-n','boot']
    for name in ('AppleIntelTGLGraphics','AppleIntelTGLGraphicsFramebuffer','AppleIntelTGLCompat'):
        command+=['--bundle-path',str(root/'System/Library/Extensions'/(name+'.kext'))]
    result=subprocess.run(command,cwd=BASE,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                          env={'PATH':'/usr/bin:/bin:/usr/sbin:/sbin','LANG':'C','TMPDIR':'/private/tmp'})
    (BASE/'boot-root.log').write_text(result.stdout)
    print(plan['family'],'boot exit',result.returncode,flush=True)
    print(result.stdout[-3500:],flush=True)
    if result.returncode:raise ValueError('private kernel collection link failed')
    subprocess.run([sys.executable,'-I','-B',str(BASE/'check_collections.py'),
        '--candidate',plan['candidate'],'--collection',str(out/'BootKernelExtensions.kc'),
        '--report',str(BASE/'exact-kc-proof.json')],check=True)
    print('PASS: offline exact-member UUID link. No installed System, EFI, snapshot or boot selection changed.')
if __name__=='__main__':
    try:main()
    except (OSError,ValueError,subprocess.CalledProcessError) as e:sys.exit('STOP: '+str(e))
'''


def prepare(a):
    if os.geteuid()==0:
        raise ValueError('Prepare without sudo; only the generated proof needs it')
    candidate=check(a.candidate.resolve())
    out=a.output.resolve()
    if out.exists() or a.output.is_symlink():raise ValueError('new private output required')
    for p in (a.candidate,a.kernel,a.kmutil,a.kcbuilder,a.kdk,a.kdk_preparer):
        p=p.resolve()
        if out.is_relative_to(p) or p.is_relative_to(out):raise ValueError('output overlaps input')
    if sha(a.kernel)!=KERNEL:raise ValueError('exact native 26B131 kernel required')
    if sha(a.kdk_preparer)!=KDK_PREPARER_SHA256:raise ValueError('pinned HAO Intel KDK preparer required')
    version=plistlib.loads((a.kdk/'System/Library/CoreServices/SystemVersion.plist').read_bytes())
    if version.get('ProductBuildVersion')!='25G342':raise ValueError('matching 25G342 KDK required')
    out.mkdir(parents=True)
    root=out/'root'
    shutil.copytree(a.candidate/'kernel/extensions-role/payload/extensions',root,symlinks=True)
    # Role payload modes are staging permissions. HAO install-extensions uses
    # manifest runtime modes, then golden-pristine merges the Intel KDK. Model
    # both stages here; neither candidate nor original KDK is modified.
    manifest=json.loads((a.candidate/'kernel/extensions-role/manifest.json').read_text())
    for row in manifest['entries']:
        rel=Path(row['path'])
        if rel.is_absolute() or '..' in rel.parts:raise ValueError('unsafe role path')
        path=root/rel
        if row['kind']!='symlink':
            if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):raise ValueError('unsafe role metadata path')
            path.chmod(int(row['mode'],8))
    kdk_intel=out/'kdk-intel'
    kdk_result=runpy.run_path(str(a.kdk_preparer))['prepare'](a.kdk/'System/Library/Extensions',kdk_intel)
    kdk_inventory=inventory(kdk_intel)
    kdk_digest=hashlib.sha256(json.dumps(kdk_inventory,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    if kdk_digest!=KDK_OVERLAY_SHA256:raise ValueError('pinned 25G342 Intel KDK overlay differs')
    if any((kdk_intel/(name+'.kext')).exists() for name in XE_NAMES):raise ValueError('KDK conflicts with candidate Xe bundles')
    shutil.copytree(kdk_intel,root/'System/Library/Extensions',dirs_exist_ok=True,symlinks=True)
    for name in XE_NAMES:
        original=a.candidate/'kernel/extensions-role/payload/extensions/System/Library/Extensions'/(name+'.kext')
        if inventory(original)!=inventory(root/'System/Library/Extensions'/(name+'.kext')):raise ValueError('candidate Xe bytes or modes changed during KDK merge')
    dependency_graph=dependencies(root/'System/Library/Extensions')
    kernel=root/'System/Library/Kernels/kernel';kernel.parent.mkdir(parents=True)
    shutil.copyfile(a.kernel,kernel);kernel.chmod(0o644)
    for name,p in [('kmutil',a.kmutil),('kcbuilder.dylib',a.kcbuilder)]:
        shutil.copyfile(p,out/name);(out/name).chmod(0o755)
    for name in ('check_collections.py','macho_read.py'):
        shutil.copyfile(Path(__file__).with_name(name),out/name)
    (out/'check-private-kc.py').write_text(RUNNER)
    (out/'dependency-preflight.json').write_text(json.dumps(dependency_graph,indent=2,sort_keys=True)+'\n')
    plan={'family':candidate['family'],'candidate':str(a.candidate.resolve()),
          'private_directory':str(out),'candidate_json_sha256':sha(a.candidate/'candidate.json'),'inputs':inventory(out),
          'private_root_preparation':{'runtime_modes_from_role_manifest':True,
              'kdk_build':'25G342','kdk_preparer_sha256':KDK_PREPARER_SHA256,
              'kdk_release_overlay_sha256':kdk_digest,'kdk_preparation':kdk_result,
              'candidate_xe_bundles_unchanged':True,'dependency_preflight_count':len(dependency_graph)},
          'status':'prepared only; root link NOT run; no physical qualification'}
    (out/'probe.json').write_text(json.dumps(plan,indent=2,sort_keys=True)+'\n')
    print('Prepared private proof only. Run after review:')
    import shlex
    print('sudo '+shlex.quote(sys.executable)+' -I -B '+shlex.quote(str(out/'check-private-kc.py')))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('candidate','kernel','kmutil','kcbuilder','kdk','kdk-preparer','output'):
        p.add_argument('--'+n,type=Path,required=True)
    try:prepare(p.parse_args())
    except (OSError,ValueError,KeyError,subprocess.CalledProcessError) as e:p.exit(1,'STOP: '+str(e)+'\n')
