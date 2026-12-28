#!/usr/bin/env python3
"""Translate the pinned Full-Sync copy shaders with the RDNA4 CPU-only CLI."""
import argparse, hashlib, json, os, re, subprocess
from pathlib import Path
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main(a):
    if a.output.exists():raise ValueError('preserve earlier evidence; use a new directory')
    header=a.components/'sync-source/rs_copy_metallib.h'
    if sha(header)!='f16072ed0b5e514152f57c61828914af06eb3efcc493e6b54b1ad14272284285':
        raise ValueError('pinned copy shader header differs')
    array=re.search(r'g_rs_copy_metallib\[\]\s*=\s*\{(.*?)\};',header.read_text(),re.S)
    if not array:raise ValueError('shader array missing')
    data=bytes(int(v,16) for v in re.findall(r'0x([0-9a-fA-F]{2})',array.group(1)))
    if data[:4]!=b'MTLB':raise ValueError('not a Metal library')
    a.output.mkdir()
    metallib=a.output/'copy.metallib';metallib.write_bytes(data)
    helper=a.components/'candidate/payload/data/Library/GPUBundles/AMDRadeonRDNA4MTLDriver.bundle/Contents/Helpers/air2amdgpu'
    env=os.environ.copy();env['RDNA4_DRAW_SCRATCH']='1';env['TMPDIR']=str(a.output.resolve())+'/'
    # CLI mode neither opens an accelerator nor starts the --serve daemon.
    rows=[]
    for name in ('rs_vs','rs_fs'):
        target=a.output/(name+'.rgfx')
        r=subprocess.run([str(helper.resolve()),str(metallib.resolve()),name,str(target.resolve())],
                         env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=30)
        (a.output/(name+'.log')).write_text(r.stdout)
        if r.returncode or not target.is_file() or target.stat().st_size==0:
            raise ValueError(name+' translation failed: '+r.stdout[-1800:])
        rows.append({'function':name,'sha256':sha(target),'bytes':target.stat().st_size,'output':r.stdout.strip()})
    report={'status':'PASS','shader_header_sha256':sha(header),'metallib_sha256':sha(metallib),
            'translator_sha256':sha(helper),'functions':rows,
            'scope':'offline pinned upstream gfx1201 translator, native-draw mode; no GPU/driver/daemon opened; not a Navi44/48 hardware result'}
    (a.output/'result.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--components',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    try:main(p.parse_args())
    except (OSError,ValueError,subprocess.TimeoutExpired) as e:p.exit(1,'STOP: '+str(e)+'\n')
