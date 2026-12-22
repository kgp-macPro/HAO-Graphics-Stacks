#!/usr/bin/env python3
"""Run HAO's collective semantics test with the macOS x86 half-vector ABI.

The GPU IR bodies are unchanged. Only the CPU test boundary gets adapters:
Clang's C ABI represents half2 as i32 and half3/half4 as double, unlike a
handwritten LLVM function taking <N x half>. All reference assertions remain.
"""
import argparse, re, sys, types, unittest
from pathlib import Path


def host_abi_adapter(name,source):
 match=re.search(r'define (<([234]) x half>) @'+re.escape(name)+r'\(',source)
 if not match:return source
 ty=match[1];width=int(match[2])*16;host='i32' if width==32 else 'double'
 original=name+'_gpu_ir_body'
 source=source.replace('@'+name+'(', '@'+original+'(',1)
 lines=[f'define {host} @{name}({host} %host_value) {{','entry:']
 if host=='double':
  lines.append('  %bits64 = bitcast double %host_value to i64')
  if width==48:lines.append('  %bits = trunc i64 %bits64 to i48')
  value='%bits' if width==48 else '%bits64'
 else:value='%host_value'
 lines += [f'  %value = bitcast i{width} {value} to {ty}',
           f'  %result = call {ty} @{original}({ty} %value)',
           f'  %outbits = bitcast {ty} %result to i{width}']
 if host=='double':
  if width==48:lines.append('  %padded = zext i48 %outbits to i64')
  lines.append('  %out = bitcast i64 '+('%padded' if width==48 else '%outbits')+' to double')
  lines.append('  ret double %out')
 else:lines.append('  ret i32 %outbits')
 return source+'\n'+'\n'.join(lines+['}'])+'\n'


def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--hao',type=Path,required=True)
 p.add_argument('--all-cpu',action='store_true',help='run the full HAO metallib CPU suite with this corrected host boundary')
 a=p.parse_args()
 lib=a.hao.resolve()/'cache/metallib/lib';path=lib/'test_collective_runtime.py';source=path.read_text()
 needle='                path.write_text(source)'
 if source.count(needle)!=1:raise ValueError('HAO collective test source differs')
 source=source.replace(needle,'                source = host_abi_adapter(name, source)\n'+needle)
 sys.path.insert(0,str(lib));module=types.ModuleType('test_collective_runtime')
 module.__file__=str(path);module.host_abi_adapter=host_abi_adapter
 exec(compile(source,str(path),'exec'),module.__dict__)
 sys.modules['test_collective_runtime']=module
 suite=(unittest.defaultTestLoader.discover(str(lib)) if a.all_cpu else unittest.defaultTestLoader.loadTestsFromModule(module))
 result=unittest.TextTestRunner(verbosity=2).run(suite)
 return 0 if result.wasSuccessful() else 1

if __name__=='__main__':sys.exit(main())
