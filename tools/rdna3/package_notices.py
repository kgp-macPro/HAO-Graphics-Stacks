#!/usr/bin/env python3
"""Retain component license texts beside a local candidate; signed payload unchanged."""
import argparse, hashlib, json, shutil
from pathlib import Path
KIT=Path(__file__).resolve().parent

def stage(source,llvm_source,candidate):
    out=candidate/'notices'
    if out.exists():raise ValueError('preserve existing notice output')
    files=[(KIT/n,n) for n in ('LICENSE-HAO-MIT.txt','UPSTREAM-BSD-3-Clause.txt','UPSTREAM-NULLMOTH-LICENSE.txt','NOTICE.md')]
    for path in (source/'src/rdna3/upstream-notices').iterdir():
        if path.is_file():files.append((path,path.name))
    files += [(source/'lib/linux-firmware/LICENSES/LICENSE.amdgpu','AMD-firmware-LICENSE'),
              (source/'lib/linux-firmware/WHENCE','AMD-firmware-WHENCE'),
              (source/'lib/Mesa/docs/license.rst','Mesa-license.rst'),
              (source/'lib/Mesa/licenses/MIT','Mesa-MIT'),
              (llvm_source/'llvm/LICENSE.TXT','LLVM-LICENSE.txt')]
    for name in ('Lilu','MacKernelSDK'):
        found=[p for p in (source/'lib'/name).iterdir() if p.is_file() and p.name.lower().startswith(('license','copying'))]
        if not found:raise ValueError('component license absent: '+name)
        files += [(p,name+'-'+p.name) for p in found]
    for path,name in files:
        if not path.is_file():raise ValueError('notice absent: '+str(path))
    out.mkdir()
    for path,name in files:shutil.copyfile(path,out/name)
    record={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.iterdir())}
    (candidate/'notice-manifest.json').write_text(json.dumps(record,indent=2)+'\n')
    print('PASS: component licenses retained beside candidate; no signed payload changes')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('source','llvm-source','candidate'):p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args();stage(a.source,a.llvm_source,a.candidate)
