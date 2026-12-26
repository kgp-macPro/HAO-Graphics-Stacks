#!/usr/bin/env python3
"""Rebuild all supported Intel family source candidates locally, including RenderBox.

Inputs are public HAO/OCLP source plus local Apple donors. Output must be a
new directory. No installed volume, snapshot, EFI or input checkout is edited.
"""
from __future__ import annotations
import argparse, json, os, plistlib, subprocess, sys
from pathlib import Path
from intel_hd4000_oclp_base import sha, PSP_SHA256
from build_hd4000_driver_core import HAO_COMMIT
from intel_build_environment import build_environment
TOOLS=Path(__file__).resolve().parent


def build(config,output,libraries=None):
 cfg={k:Path(v).expanduser().resolve() for k,v in json.loads(config.read_text()).items()}
 required=('hao','x299','psp','psp_root','clang','sdk','system','stock_role','kdk','donor_cache')
 missing=[n for n in required if n not in cfg]
 if missing:raise ValueError('missing configuration input: '+', '.join(missing))
 if output.exists():raise ValueError('output must be new')
 if sha(cfg['psp'])!=PSP_SHA256:raise ValueError('PSP hash differs')
 if subprocess.check_output(['git','-C',str(cfg['hao']),'rev-parse','HEAD'],text=True).strip()!=HAO_COMMIT:raise ValueError('HAO source commit differs')
 version=plistlib.loads((cfg['system']/'System/Library/CoreServices/SystemVersion.plist').read_bytes())
 if version['ProductBuildVersion']!='26B131':raise ValueError('Golden Gate donor build differs')
 env,toolchain=build_environment(cfg['clang'],cfg['sdk'])
 output.mkdir(parents=True);work=output/'components';work.mkdir();logs=output/'logs';logs.mkdir()
 (output/'toolchain.json').write_text(json.dumps(toolchain,indent=2,sort_keys=True)+'\n')
 def run(label,*args):
  print(label,flush=True)
  with (logs/(label+'.log')).open('w') as stream:
   r=subprocess.run(list(map(str,args)),stdout=stream,stderr=subprocess.STDOUT,env=env,umask=0o022)
  if r.returncode:raise ValueError(f'{label} failed; see {logs/(label+".log")}')
 def tool(label,name,*args):run(label,sys.executable,TOOLS/name,*args)
 hao=cfg['hao'];system=cfg['system'];sdk=cfg['sdk']
 tool('ivybridge-oclp','intel_hd4000_oclp_base.py','--profile',hao/'tools/oclp-hardware/profiles/mbp92.json','--psp',cfg['psp'],'--dmg-root',cfg['psp_root'],'--out',work/'ivybridge-oclp')
 for family in ('haswell','broadwell','skylake'):
  tool(family+'-oclp','intel_legacy_family.py','--family',family,'--psp',cfg['psp'],'--mounted',cfg['psp_root'],'--hao',hao,'--out',work/(family+'-oclp'))
 tool('framebuffer-adapter','build_hd4000_renderbox_adapter.py','--hao',hao,'--sdk',sdk,'--output',work/'framebuffer-adapter')
 for family in ('ivybridge','haswell'):
  tool(family+'-runtime','build_intel_legacy_runtime.py','--family',family,'--hao',hao,'--base',work/(family+'-oclp'),'--out',work/(family+'-runtime'))
  tool(family+'-core','build_hd4000_driver_core.py','--family',family,'--hao',hao,'--base',work/(family+'-oclp'),'--runtime',work/(family+'-runtime'),'--framebuffer',work/'framebuffer-adapter','--sdk',sdk,'--out',work/(family+'-core'))
 run('argument-buffer-fixtures','bash',hao/'tools/metal-argbuf/make',work/'argument-buffer-fixtures','--icbe',work/'ivybridge-runtime/System/Library/Extensions/AppleIntelHD4000GraphicsGLDriver.bundle/Contents/MacOS/iCBE.dylib')
 if libraries is None:
  run('golden-gate-metallibs',sys.executable,'-I',hao/'tools/metal-fixes/metal-fixes','metallibs','--system',system,'--output',work/'libraries','--work',work/'libraries-work')
  libraries=work/'libraries'
 else:
  from assemble_intel_family import repaired_libraries
  repaired_libraries(libraries)
 tool('hello','build_hd4000_hello_air29.py','--hao',hao,'--system',system,'--out',work/'hello')
 run('helloblur','sh',hao/'patches/golden-gate-hello/build/make.sh',work/'helloblur')
 hardware=work/'hardware/payload';hardware.mkdir(parents=True)
 (hardware/'system').symlink_to((work/'ivybridge-oclp').resolve())
 run('live-text-inputs',sys.executable,'-I',hao/'tools/live-text/live-text','inputs','--system',system,'--oclp-hardware',work/'hardware','--output',work/'live-text-inputs')
 run('live-text',sys.executable,'-I',hao/'tools/live-text/live-text','build','--inputs',work/'live-text-inputs','--startup-library',work/'helloblur/libhelloblur.dylib','--output',work/'live-text')
 donor=cfg['stock_role']/'payload/extensions/System/Library/Extensions'
 tool('kaby-extract','intel_igpu_extract.py','--kdk',cfg['kdk'],'--donor-extensions',donor,'--cache',cfg['donor_cache'],
      '--extractor',hao/'tools/cache-dylib/cache_dylib.py','--checker',hao/'tools/cache-dylib/check.py','--python',sys.executable,'--output',work/'kaby-extracted')
 tool('kaby-userspace','intel_igpu_overlay.py','--family','uhd630-coffee','--kdk',cfg['kdk'],'--donor-extensions',donor,'--cache',cfg['donor_cache'],'--extracted',work/'kaby-extracted','--out',work/'kaby-userspace')
 tool('ice-userspace','intel_ice_lake.py','--kdk',cfg['kdk'],'--stock-role',cfg['stock_role'],
      '--cache',cfg['donor_cache'],'--extractor',hao/'tools/cache-dylib/cache_dylib.py',
      '--checker',hao/'tools/cache-dylib/check.py','--out',work/'ice-userspace')
 for family in ('ivybridge','haswell','broadwell','skylake','kaby','ice'):
  helper=work/(family+'-renderbox-helper');native=work/(family+'-renderbox-native')
  tool(family+'-renderbox-helper','stage_intel_renderbox_helper.py','--x299',cfg['x299'],'--variant',family+'-family','--clang',cfg['clang'],'--sdk',sdk,'--output',helper)
  run(family+'-renderbox-native',sys.executable,helper/'source/prepare.py',hao,cfg.get('native_cache',Path('/System/Volumes/Preboot/Cryptexes/OS/System/Library/dyld')),system/'System/Library/PrivateFrameworks/RenderBox.framework/Versions/A/Resources',native)
  args=['--family',family,'--hao',hao,'--system',system,'--libraries',libraries,'--renderbox',native,'--out',output/'candidates'/family]
  if family=='kaby':args+=['--base',work/'kaby-userspace','--kdk',cfg['kdk'],'--stock-role',cfg['stock_role']]
  elif family=='ice':args+=['--base',work/'ice-userspace','--kdk',cfg['kdk'],'--stock-role',cfg['stock_role']]
  else:args+=['--base',work/(family+'-oclp')]
  if family in ('ivybridge','haswell'):args+=['--core',work/(family+'-core'),'--hello',work/'hello','--startup',work/'helloblur','--live-text',work/'live-text']
  tool(family+'-candidate','assemble_intel_family.py',*args)
 tool('intel-probes','stage_intel_renderbox_probes.py','--output',work/'probes','--sdk',sdk)
 tool('metallib-cpu-tests','test_intel_collectives.py','--hao',hao,'--all-cpu')
 run('framebuffer-cpu-tests',sys.executable,'-I','-m','unittest','discover','-s',hao/'patches/golden-gate-metal-framebuffer/build/tests','-p','test_lower.py')
 run('metal-fixes-cpu-tests',sys.executable,'-I','-m','unittest','discover','-s',hao/'tools/metal-fixes/tests')
 tool('verify-candidates','verify_intel_families.py','--hao',hao,'--root',output/'candidates','--report',output/'verification.json')
 summary={family:json.loads((output/'candidates'/family/'inputs.lock.json').read_text()) for family in ('ivybridge','haswell','broadwell','skylake','kaby','ice')}
 (output/'family-locks.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
 print(json.dumps(summary,indent=2))

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--inputs',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
 p.add_argument('--verified-libraries',type=Path,help='optional previously rebuilt, checksum-verified shader artifact; omit for full source rebuild')
 a=p.parse_args()
 try:build(a.inputs,a.output.resolve(),a.verified_libraries.resolve() if a.verified_libraries else None)
 except (OSError,ValueError,subprocess.CalledProcessError) as e:sys.exit(str(e))
