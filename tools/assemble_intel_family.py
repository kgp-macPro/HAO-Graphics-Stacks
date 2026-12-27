#!/usr/bin/env python3
"""Assemble a complete offline Intel GPU payload and its RenderBox overlay.

The payload is for a board-specific HAO image. It includes kernel programs,
userspace drivers and the family repairs; it is never installed by this tool.
"""
from __future__ import annotations
import argparse, hashlib, importlib.util, json, os, plistlib, shutil, stat, struct, subprocess, sys, tempfile
from pathlib import Path
from intel_hd4000_oclp_base import sha

EXT=Path('System/Library/Extensions')
RB=Path('System/Library/PrivateFrameworks/RenderBox.framework')
RBA=RB/'Versions/A'
KEXTS={
 'ivybridge':('AppleIntelHD4000Graphics.kext','AppleIntelFramebufferCapri.kext'),
 'haswell':('AppleIntelHD5000Graphics.kext','AppleIntelFramebufferAzul.kext'),
 'broadwell':('AppleIntelBDWGraphics.kext','AppleIntelBDWGraphicsFramebuffer.kext'),
 'skylake':('AppleIntelSKLGraphics.kext','AppleIntelSKLGraphicsFramebuffer.kext'),
 'kaby':('AppleIntelKBLGraphics.kext','AppleIntelKBLGraphicsFramebuffer.kext','AppleIntelCFLGraphicsFramebuffer.kext'),
 'ice':('AppleIntelICLGraphics.kext','AppleIntelICLLPGraphicsFramebuffer.kext'),
}
MAGICS=(b'\xcf\xfa\xed\xfe',b'\xca\xfe\xba\xbe',b'\xca\xfe\xba\xbf')

def command(*args):
 r=subprocess.run(list(map(str,args)),capture_output=True,text=True)
 if r.returncode:raise ValueError(f'{args[0]}: {r.stderr[-1800:]}')
 return r.stdout

def write_json(path,value):path.write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')

def tree(root):
 out={}
 for p in sorted(root.rglob('*')):
  rel=str(p.relative_to(root))
  mode=stat.S_IMODE(p.lstat().st_mode)
  if p.is_symlink():out[rel]={'kind':'symlink','target':os.readlink(p),'mode':f'{mode:04o}'}
  elif p.is_file():out[rel]={'kind':'file','sha256':sha(p),'mode':f'{mode:04o}'}
  elif p.is_dir():out[rel]={'kind':'directory','mode':f'{mode:04o}'}
 return out

def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def put(src,dst):
 if src.is_symlink():
  if dst.exists() or dst.is_symlink():
   if dst.is_dir() and not dst.is_symlink():shutil.rmtree(dst)
   else:dst.unlink()
  dst.parent.mkdir(parents=True,exist_ok=True);dst.symlink_to(os.readlink(src))
 elif src.is_dir():
  if dst.is_symlink() or dst.is_file():dst.unlink()
  dst.mkdir(parents=True,exist_ok=True)
  for p in sorted(src.iterdir()):put(p,dst/p.name)
 else:
  dst.parent.mkdir(parents=True,exist_ok=True)
  if dst.is_symlink():dst.unlink()
  shutil.copyfile(src,dst);dst.chmod(stat.S_IMODE(src.stat().st_mode))

def roots(src,dst):
 for name in ('System','usr'):
  if (src/name).exists():put(src/name,dst/name)

def check_layer(root):
 m=json.loads((root/'manifest.json').read_text())
 for rel,item in m.get('files',{}).items():
  p=root/('files' if m.get('format')==1 else '')/rel
  if isinstance(item,str):want=item
  elif item.get('type')=='symlink':
   if not p.is_symlink() or os.readlink(p)!=item['target']:raise ValueError(f'link differs: {p}')
   continue
  else:want=item.get('sha256')
  if want and sha(p)!=want:raise ValueError(f'input differs: {p}')
 for rel,want in m.get('signed_mach_o_sha256',{}).items():
  if sha(root/rel)!=want:raise ValueError(f'input differs: {rel}')
 return m

def repaired_libraries(repairs):
 sources={};outputs={}
 for file,dest in (('SOURCES',sources),('SHA256SUMS',outputs)):
  for line in (repairs/file).read_text().splitlines():
   h,p=line.split(maxsplit=1);dest[p]=h
 if sources.keys()!=outputs.keys() or len(outputs)!=11:raise ValueError('expected complete 11-library artifact')
 for p,h in outputs.items():
  if sha(repairs/p)!=h:raise ValueError(f'shader repair differs: {p}')
 return sources,outputs

def complete_framework_metadata(payload,system):
 # OCLP merge layers intentionally omit the target framework metadata/links.
 # Copy only those unchanged metadata/resources, never a cache-only executable.
 frameworks=[p for p in payload.rglob('*.framework') if p.is_dir() and not p.is_symlink()]
 for fw in frameworks:
  rel=fw.relative_to(payload);native=system/rel
  if native.is_dir():
   for p in native.rglob('*'):
    if p.is_symlink() and not (fw/p.relative_to(native)).exists():
     target=fw/p.relative_to(native)
     if not target.is_symlink():put(p,target)
   resources=native/'Versions/A/Resources'
   if resources.is_dir():
    for p in resources.iterdir():
     target=fw/'Versions/A/Resources'/p.name
     if not target.exists() and not target.is_symlink():put(p,target)
  if (fw/'Versions/A'/fw.stem).is_file():
   for name,target in ((fw.stem,'Versions/Current/'+fw.stem),('Resources','Versions/Current/Resources')):
    if not (fw/name).exists() and not (fw/name).is_symlink():(fw/name).symlink_to(target)
   if not (fw/'Versions/Current').exists() and not (fw/'Versions/Current').is_symlink():(fw/'Versions/Current').symlink_to('A')

def sign_payload(payload):
 binaries=[]
 for p in sorted(payload.rglob('*')):
  if p.is_file() and not p.is_symlink():
   with p.open('rb') as f:magic=f.read(4)
   if magic in MAGICS:
    p.chmod(0o755)
    command('/usr/bin/codesign','--force','--sign','-','--timestamp=none',
            '--signature-size','8',
            '--preserve-metadata=identifier,entitlements,flags,runtime',p)
    binaries.append(p)
 code=[];partial=[]
 for p in payload.rglob('*'):
  if p.is_symlink() or not p.is_dir() or p.suffix not in ('.framework','.kext','.bundle','.xpc','.plugin'):continue
  info=p/'Contents/Info.plist'
  if p.suffix=='.framework':info=p/'Resources/Info.plist'
  if not info.is_file():partial.append(str(p.relative_to(payload)));continue
  obj=plistlib.loads(info.read_bytes());exe=obj.get('CFBundleExecutable')
  main=p/exe if p.suffix=='.framework' and exe else p/'Contents/MacOS'/str(exe)
  if exe and main.is_file():code.append(p)
  else:partial.append(str(p.relative_to(payload)))
 for p in sorted(code,key=lambda p:(-len(p.parts),str(p))):
  command('/usr/bin/codesign','--force','--sign','-','--timestamp=none',
          '--signature-size','8',
          '--preserve-metadata=identifier,entitlements,flags,runtime',p)
 for p in code:command('/usr/bin/codesign','--verify','--deep','--strict',p)
 for p in binaries:command('/usr/bin/codesign','--verify','--strict',p)
 return {'mach_o_files':len(binaries),'complete_code_objects':len(code),
         'framework_merge_roots':sorted(partial)}

def build(a):
 if a.out.exists():raise ValueError('output must be new')
 if a.out.resolve()==a.system.resolve() or a.out.resolve().is_relative_to(Path('/System')):raise ValueError('offline output required')
 layer=check_layer(a.base)
 if a.family=='kaby' and layer.get('family') not in ('uhd630-coffee','uhd630-comet'):raise ValueError('use the complete six-bundle Kaby/Coffee userspace base')
 if a.family=='ice' and layer.get('family')!='ice':raise ValueError('use the checked Ice Lake userspace base')
 _,shader_hashes=repaired_libraries(a.libraries)
 check_layer(a.renderbox)
 # load_overlay checks the native-cache four-file RenderBox payload.
 spec=importlib.util.spec_from_file_location('hao_livepatch',a.hao/'tools/hao/src/livepatch.py');live=importlib.util.module_from_spec(spec);spec.loader.exec_module(live)
 rb_manifest=live.load_overlay(a.renderbox)
 with tempfile.TemporaryDirectory(prefix='.intel-family-',dir=a.out.parent) as temp:
  stage=Path(temp)/'candidate';payload=stage/'payload/gpu';payload.mkdir(parents=True)
  roots(a.base,payload)
  if a.core:
   check_layer(a.core);roots(a.core,payload)
  if a.family in ('kaby','ice'):
   if not a.stock_role or not a.kdk:raise ValueError('Tahoe stock extensions role and matching KDK required')
   for name in KEXTS[a.family]:
    put(a.stock_role/'payload/extensions'/EXT/name,payload/EXT/name)
    info=plistlib.loads((payload/EXT/name/'Contents/Info.plist').read_bytes())
    exe=info['CFBundleExecutable'];src=a.kdk/EXT/name/'Contents/MacOS'/exe
    if not src.is_file():raise ValueError(f'KDK kernel program missing: {name}')
    put(src,payload/EXT/name/'Contents/MacOS'/exe)
  if a.family in ('ivybridge','haswell'):
   roots(a.libraries,payload)
   if not a.hello or not a.startup or not a.live_text:raise ValueError('legacy family requires hello, startup and compiler-service artifacts')
   from build_hd4000_hello_air29 import RELATIVE as hello_relative
   put(a.hello/'default.metallib',payload/hello_relative)
   put(a.startup/'libhelloblur.dylib',payload/'usr/lib/libhelloblur.dylib')
   metal=payload/'System/Library/Frameworks/Metal.framework/Versions/A/Metal'
   command(sys.executable,'-I',a.hao/'patches/golden-gate-hello/src/edit-metal.py',metal,Path(temp)/'Metal')
   put(Path(temp)/'Metal',metal)
   roots(a.live_text/'compiler-service/replace',payload)
   llvm=payload/'System/Library/PrivateFrameworks/GPUCompiler.framework/Versions/31001/Libraries/libLLVM.dylib'
   command(sys.executable,'-I',a.hao/'patches/metal-compiler-compat/src/llvm_helper_path.py',llvm,Path(temp)/'libLLVM.dylib')
   put(Path(temp)/'libLLVM.dylib',llvm)
   if a.family=='ivybridge':
    roots(a.live_text/'framework/replace',payload)
    put(a.live_text/'framework/runtime',payload/'usr/lib/hao-live-text')
  for rel in rb_manifest['files']:put(a.renderbox/'files'/rel,payload/rel)
  # Broadwell also needs the build-matched RenderBox shader, not OCLP's
  # older 82-entry replacement. Shader compiler acceptance remains a GPU test.
  put(a.libraries/RBA/'Resources/default.metallib',payload/RBA/'Resources/default.metallib')
  sys.path.insert(0,str(a.hao/'cache/metallib/lib'))
  import mtlb
  original_names=[f['name'] for f in mtlb.check((a.system/RBA/'Resources/default.metallib').read_bytes())['fns']]
  repaired_names=[f['name'] for f in mtlb.check((payload/RBA/'Resources/default.metallib').read_bytes())['fns']]
  if original_names!=repaired_names or len(repaired_names)!=109:
   raise ValueError('RenderBox shader entry set differs from 26B131')
  resources=a.system/RBA/'Resources'
  for name in ('Info.plist','version.plist','archive.metallib'):put(resources/name,payload/RBA/'Resources'/name)
  complete_framework_metadata(payload,a.system)
  signing=sign_payload(payload)
  bindings={}
  for name in KEXTS[a.family]:
   bundle=payload/EXT/name
   info=plistlib.loads((bundle/'Contents/Info.plist').read_bytes())
   exe=bundle/'Contents/MacOS'/info['CFBundleExecutable']
   if not exe.is_file():raise ValueError(f'missing kernel binary {name}')
   bindings[name]={'bundle_id':info['CFBundleIdentifier'],'version':info['CFBundleVersion'],
      'binary_sha256':sha(exe),'personalities':info.get('IOKitPersonalities',{}),
      'dependencies':info.get('OSBundleLibraries',{})}
  from stage_intel_renderbox_helper import TARGETS
  pci_ids=TARGETS[a.family+'-family'].split()
  accelerator=bindings[KEXTS[a.family][0]]['personalities']
  def matches(personalities):
   return {x.lower() for row in personalities.values() for key in ('IOPCIPrimaryMatch','IOPCIMatch') for x in row.get(key,'').split()}
  framebuffers=set().union(*(matches(bindings[n]['personalities']) for n in KEXTS[a.family][1:]))
  common=matches(accelerator)&framebuffers
  if any('0x'+device+'8086' not in common for device in pci_ids):
   raise ValueError('RenderBox allowlist exceeds accelerator/framebuffer binding')
  # Validate actual install paths in the full legacy compiler closure.
  check=importlib.util.spec_from_file_location('hao_load_paths',a.hao/'tools/metal-fixes/tests/test_load_paths.py')
  paths=importlib.util.module_from_spec(check);check.loader.exec_module(paths)
  blobs={str(p.relative_to(payload)):p.read_bytes() for p in payload.rglob('*') if p.is_file() and not p.is_symlink()}
  problems,rpaths=paths.problems(blobs)
  if problems:raise ValueError('relative Metal load paths: '+str(problems[:4]))
  # Separate snapshot overlay has exactly the final signed framework bytes.
  overlay=stage/'renderbox-overlay';ofiles={}
  for name in ('RenderBox','rbfix.dylib','Resources/default.metallib','_CodeSignature/CodeResources'):
   rel=RBA/name;put(payload/rel,overlay/'files'/rel)
   ofiles[str(rel)]={'sha256':sha(payload/rel),'mode':'0755' if name in ('RenderBox','rbfix.dylib') else '0644','owner':'root:wheel','flags':['restricted']}
  write_json(overlay/'manifest.json',{'format':1,'pack':a.family+'-renderbox-26b131-family-candidate','phase':'live-capable','files':ofiles})
  live.load_overlay(overlay)
  listing=tree(payload)
  spec=importlib.util.spec_from_file_location('hao_payload_lock',a.hao/'pipeline/lock.py')
  row_lock=importlib.util.module_from_spec(spec);spec.loader.exec_module(row_lock)
  hao_row_sha256=row_lock.row_sha256(str(payload))
  record={'format':1,'family':a.family,'target_build':'26B131','kind':'offline-gpu-source-candidate',
          'payload_sha256':digest(listing),'entries':listing,'kernel_kexts':bindings,
          'hao_row_sha256':hao_row_sha256,
          'signatures':signing,'relative_load_path_errors':problems,'rpath_dependencies':rpaths,
          'renderbox_manifest_sha256':sha(overlay/'manifest.json'),
          'renderbox_shader_sha256':sha(payload/RBA/'Resources/default.metallib'),
          'renderbox_shader_entries':len(repaired_names),
          'renderbox_pci_ids':['8086:'+value for value in pci_ids],
          'hardware_test':'pending','image_integration':'requires board-specific BootKC, EFI and HAO baseline'}
  write_json(stage/'manifest.json',record)
  # A new explicit input row for this build; no older upstream pin is rewritten.
  write_json(stage/'inputs.lock.json',{'format':1,'family':a.family,'gpu_payload_sha256':record['payload_sha256'],
       'hao_row_sha256':hao_row_sha256,
       'payload_entries':len(listing),'renderbox_manifest_sha256':record['renderbox_manifest_sha256'],
       'library_checksums':shader_hashes})
  (stage/'gpu_payload.row').write_text('# Intel family GPU build variant; board-specific image integration required.\n'+hao_row_sha256+' '+str(a.out.resolve()/'payload/gpu')+'\n')
  stage.rename(a.out)
 return {k:record[k] for k in ('family','payload_sha256','renderbox_manifest_sha256','signatures')}

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--family',choices=tuple(KEXTS),required=True)
 for n in ('hao','system','base','libraries','renderbox','out'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('core','hello','startup','live-text','kdk','stock-role'):p.add_argument('--'+n,type=Path)
 a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
 try:print(json.dumps(build(a),indent=2))
 except (OSError,ValueError,KeyError,subprocess.CalledProcessError) as e:sys.exit(str(e))
