#!/usr/bin/env python3
"""Pinned Core Ultra 8086:7d67 offline source build. No installation or reboot."""
import argparse, hashlib, json, os, platform, shutil, subprocess, sys, tarfile
from pathlib import Path
import plistlib
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE))
from macho import uuid,members
KERNEL_SHA='3c9317518535791503970fbec322b9bba70e91f3a233536205ccd77b047ffc83'

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(cmd,env=None,cwd=None):
 p=subprocess.run([str(x) for x in cmd],env=env,cwd=cwd,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 if p.returncode:raise ValueError(p.stdout[-6000:])
 return p.stdout
def configure(a):
 if platform.system()!='Darwin' or platform.machine()!='x86_64':raise ValueError('native x86_64 macOS build host required')
 if os.geteuid()==0:raise ValueError('build as your ordinary user; sudo is used only for the separate private link proof')
 w=a.work.resolve()
 if w.exists():raise ValueError('preserve existing work: choose a fresh --work directory')
 paths={k:getattr(a,k).resolve() for k in ('developer','sdk','x299','hao','kit','cache','resources','native_root','native_kc','kc_tools')}
 for name,p in paths.items():
  if not p.exists():raise ValueError('input missing: '+name+' '+str(p))
  if p==w or p.is_relative_to(w) or w.is_relative_to(p):raise ValueError('work/input paths overlap: '+name)
 for version in (paths['native_root']/'System/Library/CoreServices/SystemVersion.plist',):
  if plistlib.loads(version.read_bytes()).get('ProductBuildVersion')!='26B131':raise ValueError('native provider-root build differs')
 kernel=paths['native_root']/'System/Library/Kernels/kernel'
 if sha(kernel)!=KERNEL_SHA:raise ValueError('native 26B131 kernel SHA-256 differs; do not substitute another OS build')
 if members(paths['native_kc']).get('com.apple.kernel')!=uuid(kernel.read_bytes()):raise ValueError('reference KC kernel UUID differs from native 26B131 input')
 for n in ('kmutil','kcbuilder.dylib'):
  if not (paths['kc_tools']/n).is_file():raise ValueError('paired native collection tool missing: '+n)
 clang=paths['developer']/'Toolchains/XcodeDefault.xctoolchain/usr/bin/clang'
 e=dict(os.environ,DEVELOPER_DIR=str(paths['developer']),SDKROOT=str(paths['sdk']))
 version=run([clang,'--version'],env=e)
 if 'clang version 21.' not in version or json.loads((paths['sdk']/'SDKSettings.json').read_text()).get('Version')!='26.5':raise ValueError('reviewed Xcode 26.5 / Apple clang 21 / SDK 26.5 required')
 pin=run(['git','-C',paths['hao'],'rev-parse','HEAD']).strip()
 if pin!='b3367205d7244fb4289a186cb487fea3f3a40235':raise ValueError('RenderBox extractor HAO Patcher pin differs')
 sys.path.insert(0,str(ROOT/'tools'));import metal_sync_engine
 metal_sync_engine.check_kit(paths['kit'])
 w.mkdir(parents=True);(w/'logs').mkdir();(w/'out').mkdir()
 config={'work':str(w),'python':sys.executable,'target_build':'26B131','pci':'8086:7d67',**{k:str(v) for k,v in paths.items()}}
 for key in ('source_cache','archive_cache'):
  v=getattr(a,key);config[key]=str(v.resolve()) if v else None
 (w/'config.json').write_text(json.dumps(config,indent=2)+'\n')
 print('PASS: inputs recorded; no input tree, System, EFI or boot selection changed')

def clone_sources(cfg):
 w=Path(cfg['work']);source_cache=Path(cfg['source_cache']) if cfg.get('source_cache') else None
 sources=json.loads((HERE/'sources.json').read_text())['sources']
 (w/'inputs').mkdir(exist_ok=True)
 for name,spec in sources.items():
  dest=w/('source' if name=='xegfx' else 'inputs/'+name)
  if dest.exists():
   if run(['git','-C',dest,'rev-parse','HEAD']).strip()!=spec['commit']:raise ValueError('retained input pin differs: '+name)
   continue
  cache=None
  if source_cache:
   candidates=[source_cache/name]
   if name=='xegfx':candidates+=[source_cache.parent/'upstream']
   cache=next((p for p in candidates if (p/'.git').exists()),None)
  if cache:
   run(['git','init',dest]);run(['git','-C',dest,'remote','add','origin',spec['url']])
   objects=run(['git','-C',cache.resolve(),'rev-parse','--git-path','objects']).strip()
   obj=Path(objects);obj=obj if obj.is_absolute() else cache.resolve()/obj
   (dest/'.git/objects/info/alternates').write_text(str(obj.resolve())+'\n')
   run(['git','-C',dest,'config','remote.origin.promisor','true'])
   run(['git','-C',dest,'config','remote.origin.partialclonefilter','blob:none'])
  else:
   run(['git','init',dest]);run(['git','-C',dest,'remote','add','origin',spec['url']])
   run(['git','-C',dest,'fetch','--depth','1','--filter=blob:none','origin',spec['commit']])
  if spec.get('sparse'):run(['git','-C',dest,'sparse-checkout','set','--no-cone',*spec['sparse']])
  try:run(['git','-C',dest,'cat-file','-e',spec['commit']+'^{commit}'])
  except ValueError:run(['git','-C',dest,'fetch','--depth','1','origin',spec['commit']])
  run(['git','-C',dest,'checkout','--detach',spec['commit']])
  print('PIN:',name,spec['commit'],flush=True)
 for tree,patch in [('source','0001-haowtl-26b131.patch'),('inputs/drm','0002-libdrm-darwin-xegfx.patch'),('inputs/mesa','0003-mesa-darwin-xegfx-model.patch')]:
  marker=w/tree/'.hao-port-applied'
  if marker.exists():
   if marker.read_text().strip()!=sha(HERE/'patches'/patch):raise ValueError('source patch identity differs')
   continue
  run(['git','-C',w/tree,'apply','--check',HERE/'patches'/patch]);run(['git','-C',w/tree,'apply',HERE/'patches'/patch])
  marker.write_text(sha(HERE/'patches'/patch)+'\n')
 (w/'source/out').mkdir(exist_ok=True)
 lock=w/'source/translator/wrapper/Cargo.lock'
 if sha(lock)!=json.loads((HERE/'sources.json').read_text())['cargo_lock_sha256']:raise ValueError('Cargo lock differs')
 archives=json.loads((HERE/'archives.json').read_text())['archives'];downloads=w/'downloads';downloads.mkdir(exist_ok=True)
 for spec in archives:
  p=downloads/spec['filename']
  if not p.exists() and cfg.get('archive_cache'):
   original=Path(cfg['archive_cache'])/spec['filename']
   if original.is_file():shutil.copyfile(original,p)
  if not p.exists():run(['curl','-fL','--retry','3','-o',p,spec['url']])
  if sha(p)!=spec['sha256']:raise ValueError('archive hash differs: '+spec['filename'])
 print('PASS: pinned sources, source patches and archive checksums')

def recipe(cfg,name,*args):
 w=Path(cfg['work']);e=dict(os.environ,HAO_CORE_ULTRA_CONFIG=str(w/'config.json'))
 target=HERE/'recipes'/name;log=w/'logs'/('public-'+Path(name).stem+'.log')
 with log.open('w') as stream:
  p=subprocess.run([cfg['python'],'-I','-B',str(target),*map(str,args)],env=e,stdout=stream,stderr=subprocess.STDOUT)
 if p.returncode:raise ValueError(name+' failed; see '+str(log)+'\n'+log.read_text()[-5000:])
 print('PASS:',name,flush=True)

def main(a):
 if a.command=='configure':configure(a);return
 w=a.work.resolve();cfg=json.loads((w/'config.json').read_text())
 if Path(cfg['work'])!=w or cfg['target_build']!='26B131' or cfg['pci']!='8086:7d67':raise ValueError('build configuration differs')
 if os.geteuid()==0:raise ValueError('run build/check recipes without sudo')
 if a.command=='fetch':clone_sources(cfg)
 elif a.command=='tools':recipe(cfg,'build_tools.py')
 elif a.command=='kernel':recipe(cfg,'build_kernel.py')
 elif a.command=='userspace':
  for name in ('build_mesa_host.py','build_mesa_target.py','build_loader_translator.py'):recipe(cfg,name)
 elif a.command=='ui':
  for name in ('build_ui.py','test_ui.py','test_shader_translation.py','test_anv.py'):recipe(cfg,name)
 elif a.command=='package':recipe(cfg,'package.py')
 elif a.command=='test':
  for name,args in [('test_ui.py',()),('test_shader_translation.py',('--package',)),('test_anv.py',('--package',)),('test_carrier.py',()),('check.py',('--record',))]:recipe(cfg,name,*args)
 elif a.command=='check':recipe(cfg,'check.py')
 elif a.command=='prepare-kc':recipe(cfg,'prepare_kc.py')

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
 c=sub.add_parser('configure');c.add_argument('--work',type=Path,required=True)
 for key in ('developer','sdk','x299','hao','kit','cache','resources','native-root','native-kc','kc-tools'):c.add_argument('--'+key,type=Path,required=True)
 for key in ('source-cache','archive-cache'):c.add_argument('--'+key,type=Path)
 for name in ('fetch','tools','kernel','userspace','ui','package','test','check','prepare-kc'):sub.add_parser(name).add_argument('--work',type=Path,required=True)
 try:main(p.parse_args())
 except (OSError,ValueError,KeyError,subprocess.CalledProcessError) as e:p.exit(1,'STOP: '+str(e)+'\n')
