#!/usr/bin/env python3
"""Verify independent Intel rebuilds and emit explicit local HAO input rows.

Old upstream reference rows are reported without modification. A new row is
accepted only after the two independently built payloads match under HAO's
own row-hash rules; hello is first materialized in HAO's full row layout.
"""
from __future__ import annotations
import argparse, importlib.util, json, shutil, sys
from pathlib import Path
from intel_hd4000_oclp_base import sha
from build_hd4000_hello_air29 import RELATIVE, SOURCE_SHA, OUTPUT_SHA

def hello_row(source,output):
 p=output/RELATIVE;p.parent.mkdir(parents=True,exist_ok=False)
 if sha(source/'default.metallib')!=OUTPUT_SHA:raise ValueError('hello payload differs')
 shutil.copyfile(source/'default.metallib',p);p.chmod(0o644)
 (output/'SOURCES').write_text(SOURCE_SHA+'  '+str(RELATIVE)+'\n')
 (output/'SHA256SUMS').write_text(OUTPUT_SHA+'  '+str(RELATIVE)+'\n')
 (output/'build.json').write_text(json.dumps({'system_build':'26B131','input_sha256':SOURCE_SHA,'output_sha256':OUTPUT_SHA,'assembly':'HAO compatibility rewrite; direct AIR 2.9 assembly'},indent=2)+'\n')

def verify_sums(root):
 for line in (root/'SHA256SUMS').read_text().splitlines():
  want,relative=line.split(maxsplit=1)
  if sha(root/relative)!=want:raise ValueError('checksum differs: '+relative)

def run(a):
 if a.out.exists():raise ValueError('output must be new')
 spec=importlib.util.spec_from_file_location('hao_input_lock',a.hao/'pipeline/lock.py');lock=importlib.util.module_from_spec(spec);spec.loader.exec_module(lock)
 a.out.mkdir(parents=True)
 hello_row(a.hello,a.out/'hello-a');hello_row(a.hello_repro,a.out/'hello-b')
 checks={
 'metallib_repairs_golden_gate':(a.hao/'pipeline/inputs/golden/26B131',a.libraries,a.libraries_repro),
 'hello_metallib_golden_gate':(a.hao/'pipeline/inputs/golden/26B131',a.out/'hello-a',a.out/'hello-b'),
 'metal_argbuf':(a.hao/'pipeline/inputs/25G342',a.argbuf,a.argbuf_repro),
 }
 report={}
 for name,(folder,first,second) in checks.items():
  if name!='metal_argbuf':verify_sums(first);verify_sums(second)
  left=lock.row_hash(str(folder),name,str(first));right=lock.row_hash(str(folder),name,str(second))
  if left!=right:raise ValueError(f'independent row rebuild differs: {name}: {left} / {right}')
  expected=lock.rows(str(folder))[name][0]
  target=a.out/'rows'/name;target.parent.mkdir(exist_ok=True)
  target.write_text('# Independently reproduced Intel build variant; upstream reference retained.\n'+left+' '+str(first.resolve())+'\n')
  report[name]={'reference_sha256':expected,'rebuilt_sha256':left,'independent_rebuild_matches':True,
                'matches_old_reference':left==expected,'scope':lock.scope(str(folder),name),'without':lock.without(str(folder),name)}
 (a.out/'verification.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
 return report

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('hao','libraries','libraries-repro','hello','hello-repro','argbuf','argbuf-repro','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args()
 try:print(json.dumps(run(a),indent=2))
 except (OSError,ValueError) as e:sys.exit(str(e))
