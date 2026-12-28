#!/usr/bin/env python3
"""Copy explicit local inputs into a fresh private kernel-link fixture."""
import argparse, json, os, plistlib, shutil, stat, subprocess, sys, zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_candidate import sha, uuid

LILU_SHA='e95df95d82e8b151047abf359ecd9c853755c59293e19dfcc3907da8fbd8cf89'
KERNEL_SHA='3c9317518535791503970fbec322b9bba70e91f3a233536205ccd77b047ffc83'

def main(a):
    out=a.output.resolve()
    if out.exists(): raise ValueError('preserve existing proof; use a fresh directory')
    if sha(a.lilu)!=LILU_SHA: raise ValueError('pinned Lilu archive differs')
    if sha(a.provider_root/'System/Library/Kernels/kernel')!=KERNEL_SHA: raise ValueError('native 26B131 kernel differs')
    out.mkdir()
    def ignore(path,names):
        return [n for n in names if n.startswith('AppleIntelTGL') or n.startswith(('.xe-kc-proof','.rdna4-kc','.rdna3-kc','.common-rdna3-kc')) or n in ('Lilu.kext','AMDRadeonRDNA4.kext')]
    shutil.copytree(a.provider_root,out/'root',symlinks=True,ignore=ignore)
    root=out/'root'; exts=root/'System/Library/Extensions'
    with zipfile.ZipFile(a.lilu) as archive:
        for item in archive.infolist():
            parts=Path(item.filename).parts
            if 'Lilu.kext' not in parts: continue
            p=exts.joinpath(*parts[parts.index('Lilu.kext'):])
            if not p.resolve().is_relative_to(exts.resolve()): raise ValueError('unsafe Lilu ZIP member')
            if item.is_dir(): p.mkdir(parents=True,exist_ok=True);continue
            p.parent.mkdir(parents=True,exist_ok=True)
            if stat.S_ISLNK(item.external_attr>>16): raise ValueError('unexpected Lilu archive symlink')
            p.write_bytes(archive.read(item));p.chmod(stat.S_IMODE(item.external_attr>>16) or 0o644)
    candidate_kext=a.candidate/'payload/efi/OC/Kexts/AMDRadeonRDNA4.kext'
    subprocess.run(['/usr/bin/ditto',str(candidate_kext),str(exts/'AMDRadeonRDNA4.kext')],check=True)
    # Match the direct KPI export sets (including N_INDR aliases), not just
    # names present somewhere in the raw native kernel's symbol table.
    kext=exts/'AMDRadeonRDNA4.kext/Contents'
    required=set(subprocess.check_output(['nm','-uj',str(kext/'MacOS/AMDRadeonRDNA4')],text=True).split())
    providers={}
    for p in (exts/'System.kext/PlugIns').glob('*.kext'):
        info=plistlib.loads((p/'Info.plist').read_bytes())
        ident=info.get('CFBundleIdentifier','')
        binary=p/info.get('CFBundleExecutable','')
        if ident.startswith('com.apple.kpi.') and binary.is_file():
            providers[ident]=set(subprocess.check_output(['nm','-gj',str(binary)],text=True,stderr=subprocess.DEVNULL).split())
    for ident,name in [('as.vit9696.Lilu','Lilu'),('com.apple.iokit.IOPCIFamily','IOPCIFamily')]:
        providers[ident]=set(subprocess.check_output(['nm','-arch','x86_64','-gjU',str(exts/(name+'.kext')/'Contents/MacOS'/name)],text=True).split())
    declared=plistlib.loads((kext/'Info.plist').read_bytes())['OSBundleLibraries']
    allowed=set().union(*(providers[k] for k in declared))
    missing=sorted(required-allowed)
    if missing: raise ValueError('imports absent from direct KPI/provider exports: '+', '.join(missing))
    (out/'kpi-import-review.json').write_text(json.dumps({'status':'PASS','imports':len(required),
        'declared_libraries':declared,'providers':{s:[k for k in declared if s in providers[k]] for s in sorted(required)}},indent=2)+'\n')
    for name in ('kmutil','kcbuilder.dylib'): shutil.copy2(a.kc_tools/name,out/name)
    shutil.copy2(Path(__file__).parent/'check_private_kc.py',out/'CHECK-PRIVATE-KC.py')
    shutil.copy2(Path(__file__).parent/'check_candidate.py',out/'check_candidate.py')
    pins={}
    for p in (out/'root',*(out/'root').rglob('*')):
        if p.is_symlink(): continue
        if p.is_file(): pins[str(p.relative_to(out))]=sha(p)
    for name in ('kmutil','kcbuilder.dylib','CHECK-PRIVATE-KC.py','check_candidate.py'): pins[name]=sha(out/name)
    (out/'pins.json').write_text(json.dumps(pins,indent=2,sort_keys=True)+'\n')
    ids={}
    for name in ('Lilu','AMDRadeonRDNA4'):
        p=exts/(name+'.kext')/'Contents'
        ident=plistlib.loads((p/'Info.plist').read_bytes())['CFBundleIdentifier']
        ids[ident]=uuid((p/'MacOS'/name).read_bytes())
    (out/'expected-members.json').write_text(json.dumps(ids,indent=2)+'\n')
    print('PASS: private native-kernel fixture prepared; exact common RDNA3 and Lilu UUIDs pinned')
    print(out/'CHECK-PRIVATE-KC.py')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('provider-root','kc-tools','candidate','lilu','output'):p.add_argument('--'+name,type=Path,required=True)
    try: main(p.parse_args())
    except (OSError,ValueError) as e:p.exit(1,'STOP: '+str(e)+'\n')
