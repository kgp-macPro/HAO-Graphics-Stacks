#!/usr/bin/env python3
"""Build the unpublished per-target Xe-LP GG2 / 26B131 stack into a new local directory.

No installer scripts, kernel loading, EFI deployment or live System writes.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE=Path(__file__).resolve().parent
GFX=HERE.parents[1]
sys.path.insert(0,str(HERE))
from targets import target
PINS={
 'wex':'6a928354b034fa6f43eafba795d0293a6d8ea37c',
 'sdk':'3f750085caa17ec3a7880f11c11bf4f48cd6a164',
 'hao':'b3367205d7244fb4289a186cb487fea3f3a40235',
 'graphics_pkg':'70d5045937c3d34dabf6c5b7faf001bec904f6c64b6c1d4d0d350bea62200933',
 'lilu_debug':'e95df95d82e8b151047abf359ecd9c853755c59293e19dfcc3907da8fbd8cf89',
}

def sha(path):
 with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def run(cmd,env,log=None):
 r=subprocess.run([str(x) for x in cmd],env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,umask=0o022)
 if log:Path(log).write_text(r.stdout)
 if r.returncode:raise ValueError(f'{Path(str(cmd[0])).name} failed ({r.returncode}): {r.stdout[-3000:]}')
 return r.stdout

def inventory(root):
 rows={}
 for p in sorted(root.rglob('*')):
  rel=str(p.relative_to(root))
  if p.is_symlink():rows[rel]={'kind':'symlink','target':os.readlink(p)}
  elif p.is_dir():continue
  elif p.is_file():rows[rel]={'kind':'file','sha256':sha(p),'mode':format(p.stat().st_mode&0o777,'04o')}
  else:raise ValueError('special file in candidate: '+rel)
 return rows

def main(a):
 selected=target(a.family)
 if os.geteuid()==0:raise ValueError('Build without sudo')
 if a.output.exists() or a.output.is_symlink():raise ValueError('output must be new')
 for name in ('wex_source','mac_kernel_sdk','graphics_package','lilu_debug','stock_role','hao','x299','kit','cache','resources','clang','sdk'):
  p=getattr(a,name).resolve();out=a.output.resolve()
  if not p.exists():raise ValueError('missing input: '+name)
  if p.is_relative_to(out) or out.is_relative_to(p):raise ValueError('output overlaps '+name)
 sys.path.insert(0,str(GFX/'tools'))
 from intel_build_environment import build_environment
 env,toolchain=build_environment(a.clang.resolve(),a.sdk.resolve())
 env['DEVELOPER_DIR']=str(a.clang.resolve().parents[4])
 # Verify the selected Developer directory instead of changing xcode-select.
 if not (Path(env['DEVELOPER_DIR'])/'usr/bin/xcodebuild').is_file():
  raise ValueError('clang must be inside Xcode.app/Contents/Developer/Toolchains')
 for arg,key in [('graphics_package','graphics_pkg'),('lilu_debug','lilu_debug')]:
  if sha(getattr(a,arg))!=PINS[key]:raise ValueError('locked archive differs: '+arg)
 for path,key in [(a.hao,'hao'),(a.mac_kernel_sdk,'sdk')]:
  if run(['git','-C',path,'rev-parse','HEAD'],env).strip()!=PINS[key]:raise ValueError('source revision differs: '+key)
  if key=='sdk' and run(['git','-C',path,'status','--porcelain'],env).strip():raise ValueError('MacKernelSDK has local changes')
 run(['git','-C',a.wex_source,'cat-file','-e',PINS['wex']+'^{commit}'],env)
 a.output.mkdir(parents=True)
 out=a.output.resolve();source=out/'WhateverXe'
 run(['git','clone','--no-hardlinks','--no-checkout',a.wex_source.resolve(),source],env,out/'clone.log')
 run(['git','-C',source,'checkout','--detach',PINS['wex']],env)
 patch=HERE/'whateverxe-0.9.0-goldengate-family.patch'
 run(['git','-C',source,'apply','--check',patch],env)
 run(['git','-C',source,'apply',patch],env)
 expanded=out/'expanded-graphics'
 run(['/usr/sbin/pkgutil','--expand-full',a.graphics_package.resolve(),expanded],env,out/'expand.log')
 lilu=out/'lilu';lilu.mkdir()
 run(['/usr/bin/ditto','-x','-k',a.lilu_debug.resolve(),lilu],env)
 (source/'MacKernelSDK').symlink_to(a.mac_kernel_sdk.resolve(),target_is_directory=True)
 (source/'Lilu.kext').symlink_to(lilu/'Lilu.kext',target_is_directory=True)
 py=sys.executable
 run([py,'-B',source/'tools/build.py','--release','--output',out/'kernel-build'],env,out/'kernel-build.log')
 run([py,'-I','-B',HERE/'package_kernel_role.py','--stock-role',a.stock_role.resolve(),
      '--wex-build',out/'kernel-build','--graphics',expanded,'--hao',a.hao.resolve(),
      '--gfx',GFX,'--family',a.family,'--output',out/'kernel'],env,out/'kernel-package.log')
 route=out/'xe_compiler_route.o'
 run([a.clang.resolve(),'-arch','x86_64','-isysroot',a.sdk.resolve(),'-Oz','-ffreestanding',
      '-fno-stack-protector','-fno-asynchronous-unwind-tables','-c',HERE/'xe_compiler_route.c','-o',route],env)
 run([py,'-I','-B',HERE/'stage_userspace.py','--common',expanded/'Common.pkg/Payload',
      '--tahoe',expanded/'Tahoe.pkg/Payload','--route-object',route,'--output',out/'userspace'],env,out/'userspace.log')
 rb=[py,'-I','-B',HERE/'build_renderbox.py','--gfx',GFX,'--x299',a.x299.resolve(),
     '--hao',a.hao.resolve(),'--kit',a.kit.resolve(),'--cache',a.cache.resolve(),
     '--resources',a.resources.resolve(),'--clang',a.clang.resolve(),'--sdk',a.sdk.resolve(),
     '--family',a.family,'--output',out/'renderbox']
 run(rb,env,out/'renderbox.log')
 # Native predicate replays execute copied test spans only, never load a driver.
 run([py,'-I','-B',HERE/'test_compiler_route.py','--original',expanded/'Common.pkg/Payload',
      '--candidate',out/'userspace'],env,out/'compiler-route.log')
 run([py,'-I','-B',HERE/'test_userspace_guards.py','--original',expanded/'Tahoe.pkg/Payload',
      '--candidate',out/'userspace'],env,out/'userspace-guards.log')
 payloads={name:inventory(out/name) for name in ('kernel/extensions-role','kernel/efi-kexts','userspace/Library','renderbox')}
 record={'format':1,'candidate':selected['candidate'],'family':a.family,'pci_id':selected['pci_id'],
  'upstream_backend':selected['backend'],'display_backend':selected['display'],
  'kernel_guard_scope':'shared GG2 exact physical/effective 9a49,9a40,9a59,4680,a780; per-role kext personalities and independent UI guards restrict the selected target',
  'golden_build':'26B131','darwin':'27.2.0','status':'offline experimental candidate; no physical Xe qualification',
  'pins':PINS,'toolchain':toolchain,'wex_patch_sha256':sha(patch),
  'tool_sources_sha256':{p.name:sha(p) for p in HERE.iterdir() if p.suffix in ('.py','.m','.c','.patch')},
  'payloads':payloads,'installed_system_efi_snapshot_changes':False,
  'required_before_renderbox_deploy':['exact installed kernel and GPU/Data inventory','loaded collection UUIDs',
       'physical and effective PCI '+selected['pci_id'],'accelerated desktop','Metal render and compute readback'],
  'scope':['3 System kernel extensions in the extensions role','81 Data GPUBundles files',
           'separate experimental WhateverXe EFI kext','scoped RenderBox and final Full-Sync overlays'],
  'not_established':['owner board EFI/BootKC integration','accelerated Xe boot','HDR','suspend/resume',
                     'flicker improvement','Metal/OpenCL/MPSGraph or VA hardware workloads']}
 (out/'candidate.json').write_text(json.dumps(record,indent=2,sort_keys=True)+'\n')
 run([py,'-I','-B',HERE/'check.py','--candidate',out],env,out/'candidate-check.log')
 print('PASS: offline candidate built and checked:',out)
 print('Experimental: requires its own separate-system accelerated Xe boot and qualification.')

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--family',required=True)
 for name in ('wex-source','mac-kernel-sdk','graphics-package','lilu-debug','stock-role','hao','x299','kit','cache','resources','clang','sdk','output'):
  p.add_argument('--'+name,dest=name.replace('-','_'),type=Path,required=True)
 try:main(p.parse_args())
 except (OSError,ValueError,RuntimeError,subprocess.CalledProcessError) as e:p.exit(1,'STOP: '+str(e)+'\n')
