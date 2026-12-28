#!/usr/bin/env python3
"""Native-kernel link and exact membership proof confined to this private fixture."""
import json, os, stat, subprocess, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_candidate import sha, members

def main():
    user_link=sys.argv[1:]==['--user-link']
    if sys.argv[1:] and not user_link: raise ValueError('only --user-link is supported')
    if os.geteuid()!=0 and not user_link:
        raise ValueError('use --user-link for an ordinary-user attempt, or sudo for root-owned inputs')
    base=Path(__file__).resolve().parent; root=base/'root'
    if root.is_symlink() or root.resolve()!=root: raise ValueError('unexpected private root')
    pins=json.loads((base/'pins.json').read_text())
    actual={str(p.relative_to(base)) for p in root.rglob('*') if p.is_file() and not p.is_symlink()
            and p.relative_to(root).parts[0] not in ('.rdna3-kc-user-proof','.rdna3-kc-proof')}
    if actual!={p for p in pins if p.startswith('root/')}: raise ValueError('private input set changed')
    for name,want in pins.items():
        path=base/name
        if path.is_symlink() or not path.is_file() or path.stat().st_nlink!=1 or sha(path)!=want:
            raise ValueError('private pinned input differs: '+name)
    for path in (root,*root.rglob('*')):
        if path.is_symlink():
            if not path.resolve().is_relative_to(root): raise ValueError('private symlink escapes root')
        elif not path.is_file() and not path.is_dir():raise ValueError('special private file')
        if os.geteuid()==0: os.chown(path,0,0,follow_symlinks=False)
    proof_name='.rdna3-kc-user-proof' if user_link else '.rdna3-kc-proof'
    dest=root/proof_name
    if dest.exists():raise ValueError('preserve existing proof output; prepare a new fixture')
    dest.mkdir(mode=0o755)
    env=os.environ.copy();env.update(PATH='/usr/bin:/bin:/usr/sbin:/sbin',LANG='C',TMPDIR='/private/tmp')
    cmd=[str(base/'kmutil'),'create','-a','x86_64','--allow-missing-kdk','--no-authorization','--verbose',
         '-R',str(root),'-k',str(root/'System/Library/Kernels/kernel'),'-V','release',
         '-B','/'+proof_name+'/BootKernelExtensions.kc','--repository',str(root/'System/Library/Extensions'),'--explicit-only']
    # Native provider closure plus the two exact injected components. This proves linkability,
    # not that a target's existing OpenCore/KC binding has been integrated or booted.
    relative=['Lilu.kext','AMDRadeonRDNA4.kext','IOAcceleratorFamily2.kext','IOGraphicsFamily.kext',
              'IONDRVSupport.kext','IOSurface.kext',
              'AppleGraphicsControl.kext/Contents/PlugIns/AppleGraphicsDeviceControl.kext']
    for name in relative:
        path=root/'System/Library/Extensions'/name
        if not path.is_dir(): raise ValueError('provider absent: '+name)
        cmd+=['--bundle-path',str(path)]
    result=subprocess.run(cmd+['-n','boot'],env=env,cwd=base,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    (base/('boot-user.log' if user_link else 'boot-root.log')).write_text(result.stdout)
    print('native boot collection exit',result.returncode,flush=True)
    print(result.stdout[-5000:],flush=True)
    if result.returncode:raise ValueError('private kernel collection link failed; original log preserved')
    collection=dest/'BootKernelExtensions.kc'; found=members(collection)
    expected=json.loads((base/'expected-members.json').read_text())
    for ident,want in expected.items():
        if found.get(ident)!=want: raise ValueError('exact member UUID absent/different: '+ident)
    (base/'exact-kc-proof.json').write_text(json.dumps({'status':'PASS','expected':expected,
        'execution_mode':'ordinary-user, no ownership changes' if user_link else 'root-owned private inputs',
        'collection_sha256':sha(collection),'members':found,
        'scope':'offline native 26B131 link and member identity; no hardware result'},indent=2)+'\n')
    print('PASS: exact common RDNA3 + Lilu UUIDs linked against native 26B131 and explicit graphics providers')
    print('No installed System, EFI, Data, snapshots, security settings, boot selection or reboot changed.')

if __name__=='__main__':
    try:main()
    except (OSError,ValueError,KeyError) as e:sys.exit('STOP: '+str(e))
