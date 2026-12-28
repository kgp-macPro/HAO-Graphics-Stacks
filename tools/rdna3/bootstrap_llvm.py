#!/usr/bin/env python3
"""Private, pinned AMDGPU toolchain. Never changes the host tool selection."""
import hashlib, json, os, pathlib, subprocess, sys, tarfile, urllib.request

import argparse
parser=argparse.ArgumentParser(description=__doc__)
for name in ('output','archive','developer','sdk'):parser.add_argument('--'+name,type=pathlib.Path,required=True)
parser.add_argument('--jobs',type=int,default=8)
args=parser.parse_args()
base=args.output.resolve()
if base.exists():raise ValueError('preserve existing LLVM output; choose a fresh directory')
base.mkdir(parents=True)
version = '23.1.1'
archive = args.archive.resolve()
expected = 'ebe9be46fe8756d58c5b198ffad0fa2a766257add81a4dc52179bfacc7888ee6'
assert hashlib.sha256(archive.read_bytes()).hexdigest() == expected, 'LLVM source hash differs'
src = base / f'llvm-project-{version}.src'
if not src.exists():
    with tarfile.open(archive) as t:
        wanted = ('llvm/', 'lld/', 'clang/', 'cmake/', 'third-party/', 'libc/')
        members = [m for m in t if any(m.name.startswith(src.name + '/' + p) for p in wanted)]
        t.extractall(base, members=members, filter='data')
venv = base / 'build-tools'
if not (venv / 'bin/cmake').exists():
    subprocess.run([sys.executable, '-m', 'venv', str(venv)], check=True)
    subprocess.run([str(venv / 'bin/python'), '-m', 'pip', 'install', 'cmake==4.2.1', 'ninja==1.13.0'], check=True)
dev = args.developer.resolve()
tc = dev / 'Toolchains/XcodeDefault.xctoolchain/usr/bin'
sdk = args.sdk.resolve()
out = base / 'build'
env = dict(os.environ, DEVELOPER_DIR=str(dev), SDKROOT=str(sdk))
env['PATH'] = str(venv / 'bin') + ':' + str(tc) + ':' + env['PATH']
cmd = [str(venv / 'bin/cmake'), '-G', 'Ninja', '-S', str(src / 'llvm'), '-B', str(out),
       '-DCMAKE_BUILD_TYPE=MinSizeRel', '-DCMAKE_OSX_ARCHITECTURES=x86_64',
       '-DCMAKE_OSX_DEPLOYMENT_TARGET=11.0', '-DCMAKE_OSX_SYSROOT=' + str(sdk),
       '-DCMAKE_C_COMPILER=' + str(tc / 'clang'), '-DCMAKE_CXX_COMPILER=' + str(tc / 'clang++'),
       '-DLLVM_TARGETS_TO_BUILD=AMDGPU', '-DLLVM_ENABLE_PROJECTS=clang;lld',
       '-DLLVM_INCLUDE_TESTS=OFF', '-DLLVM_INCLUDE_EXAMPLES=OFF', '-DLLVM_INCLUDE_BENCHMARKS=OFF',
       '-DLLVM_INCLUDE_DOCS=OFF', '-DLLVM_ENABLE_ZLIB=OFF', '-DLLVM_ENABLE_ZSTD=OFF',
       '-DLLVM_ENABLE_LIBXML2=OFF', '-DLLVM_ENABLE_LIBEDIT=OFF', '-DLLVM_ENABLE_ASSERTIONS=OFF',
       '-DLLVM_APPEND_VC_REV=OFF', '-DLLVM_ENABLE_OCAMLDOC=OFF']
subprocess.run(cmd, check=True, env=env)
subprocess.run([str(venv / 'bin/ninja'), '-C', str(out), '-j'+str(args.jobs), 'clang', 'llc', 'llvm-mc',
                'llvm-objdump', 'llvm-readelf', 'llvm-config', 'lldELF', 'lldCommon',
                'LLVMAMDGPUTargetMCA', 'LLVMMCA', 'LLVMIRReader', 'LLVMBitReader', 'LLVMPasses'], check=True, env=env)
(base / 'record.json').write_text(json.dumps({'version': version, 'source_sha256': expected,
    'targets': ['AMDGPU'], 'compiler': str(tc / 'clang++'), 'sdk': str(sdk), 'status': 'BUILT'}, indent=2) + '\n')
print('PASS: private LLVM AMDGPU toolchain built', flush=True)
