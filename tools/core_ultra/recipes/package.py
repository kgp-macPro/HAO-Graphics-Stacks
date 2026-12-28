import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from environment import *
"""Assemble the private trial with a closed runtime dependency tree. Never deploy."""
from pathlib import Path
import os,subprocess,shutil,json,hashlib,struct,plistlib,sys

out=w/'candidate'
if out.exists():raise ValueError('Preserve the previous package; use a fresh destination')
out.mkdir();payload=out/'payload'
cc=Path(env['DEVELOPER_DIR'])/'Toolchains/XcodeDefault.xctoolchain/usr/bin/clang'
def run(cmd):
 p=subprocess.run([str(x) for x in cmd],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
 if p.returncode:raise ValueError(p.stdout[-5000:])
 return p.stdout
def sign(p):
 run(['codesign','-f','-s','-','--timestamp=none','--signature-size','8',p]);run(['codesign','--verify','--strict','--deep',p])
bundle=payload/'data/Library/GPUBundles/HAOWTLMetal.bundle';b=bundle/'Contents/MacOS'
shutil.copytree(w/'out/carrier/HAOWTLMetal.bundle',bundle,symlinks=True)
src=w/'source/hao-plugin'
# Final carrier includes the constructor restrictions reviewed after the initial build.
args=[cc,'-isysroot',env['SDKROOT'],'-arch','x86_64','-mmacosx-version-min=26.0','-O2','-fblocks',
 '-bundle','-fobjc-arc','-DHAOWTL_RELEASE=1','-Wno-protocol','-Wno-incomplete-implementation',
 '-I',w/'inputs/Vulkan-Headers/include','-I',src,src/'HAOWTLDevice.m',src/'WTLDeviceGuardARC.m',b/'libHAOWTLFullSync.dylib',
 '-framework','Foundation','-framework','Metal','-framework','IOSurface','-framework','IOKit','-framework','CoreFoundation','-o',b/'HAOWTLMetal']
(w/'logs/final-carrier-build.log').write_text(run(args))
for name,p in [('XeGfx',w/'source/out/XeGfx.kext'),('XeGfxAccel',w/'out/kexts/XeGfxAccel/26/XeGfxAccel.kext'),
 ('XeGfxAGDC',w/'out/kexts/XeGfxAGDC/XeGfxAGDC.kext'),('XeGfxIntelFB',w/'out/kexts/XeGfxIntelFB/XeGfxIntelFB.kext')]:
 shutil.copytree(p,payload/'kernel'/(name+'.kext'),symlinks=True)
shutil.copytree(w/'out/kexts/NMIntelFB/NMIntelFB.kext',payload/'optional-panel/NMIntelFB.kext',symlinks=True)
rb=payload/'system/System/Library/PrivateFrameworks/RenderBox.framework'
shutil.copytree(w/'out/ui/scoped/RenderBox.framework',rb,symlinks=True)
from macho import commands,uuid,inventory
def paths(p):
 data=p.read_bytes();result=[]
 for cmd,off,size in commands(data):
  if cmd in (0xc,0x80000018,0x8000001f,0x80000023):
   n=struct.unpack_from('<I',data,off+8)[0];result.append(data[off+n:off+size].split(b'\0')[0].decode())
 return result
llvm=w/'inputs/macports-root/opt/local/libexec/llvm-20'
def resolve(dep,source):
 if dep.startswith('@loader_path/'):
  p=source.parent/dep[len('@loader_path/'):]
  if p.exists():return p.resolve()
 elif dep.startswith('@rpath/'):
  for d in (source.parent,source.parent.parent/'lib',llvm/'lib',w/'inputs/macports-root/opt/local/lib'):
   p=d/dep[len('@rpath/'):]
   if p.exists():return p.resolve()
 elif Path(dep).exists():return Path(dep).resolve()
 raise ValueError('unresolved actual dependency '+dep+' from '+str(source))
closure={}
def copylib(source,dest):
 source=source.resolve()
 if dest in closure:
  if closure[dest]!=source:raise ValueError('runtime basename collision')
  return
 dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,dest);closure[dest]=source
 edits=[]
 for dep in paths(source):
  if dep.startswith(('/usr/lib/','/System/Library/')):continue
  actual=resolve(dep,source);child=dest.parent/actual.name;copylib(actual,child)
  edits+=['-change',dep,'@loader_path/'+actual.name]
 data=dest.read_bytes();ft=struct.unpack_from('<I',data,12)[0]
 if ft==6:edits+=['-id','@rpath/'+dest.name]
 # All non-system loads are explicit sibling paths; inherited build rpaths are unnecessary.
 for cmd,off,size in commands(data):
  if cmd==0x8000001c:
   n=struct.unpack_from('<I',data,off+8)[0];old=data[off+n:off+size].split(b'\0')[0].decode();edits+=['-delete_rpath',old]
 if edits:run(['install_name_tool',*edits,dest])
 dest.chmod(0o755);sign(dest)
copylib(w/'out/prefix/lib/libvulkan_intel.dylib',b/'libvulkan_intel.dylib')
copylib(w/'out/vulkan-prefix/lib/libvulkan.1.dylib',b/'libvulkan.1.dylib')
(b/'libvulkan.dylib').symlink_to('libvulkan.1.dylib')
copylib(llvm/'lib/libLLVM.dylib',b/'air-runtime/libLLVM.dylib')
# The optional out-of-process AIR reader is LLVM opt from the same pinned toolchain.
opt=b/'air-opt';shutil.copyfile(llvm/'bin/opt',opt);opt.chmod(0o755)
edits=[]
for dep in paths(opt):
 if dep.startswith(('/usr/lib/','/System/Library/')):continue
 actual=resolve(dep,llvm/'bin/opt');copylib(actual,b/'air-runtime'/actual.name)
 edits+=['-change',dep,'@loader_path/air-runtime/'+actual.name]
if edits:run(['install_name_tool',*edits,opt])
sign(opt)
translator=b/'libnvmtl_translate.dylib'
run(['/usr/bin/strip','-S',translator]);run(['install_name_tool','-id','@rpath/libnvmtl_translate.dylib',translator]);sign(translator)
resources=bundle/'Contents/Resources';resources.mkdir(exist_ok=True)
(resources/'intel_icd.json').write_text(json.dumps({'file_format_version':'1.0.0','ICD':{'library_path':'../MacOS/libvulkan_intel.dylib','api_version':'1.4.363'}},indent=2)+'\n')
for p in (b/'libHAOWTLFullSync.dylib',bundle,rb):sign(p)
if any('noop' in p.name for p in payload.rglob('*')):raise ValueError('test model leaked into the payload')
licenses=out/'licenses';licenses.mkdir()
for relative in ('LICENSE','NOTICE','licenses','translator/LICENSE'):
 source=w/'source'/relative
 target=licenses/relative
 if source.is_dir():shutil.copytree(source,target)
 elif source.is_file():target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target)
for tree in ('mesa','drm','Vulkan-Loader','SPIRV-LLVM-Translator'):
 for source in (w/'inputs'/tree).glob('*LICENSE*'):
  if source.is_file():target=licenses/tree/source.name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target)
shutil.copytree(w/'out/ui/sync-source',licenses/'full-sync-source-notices',ignore=shutil.ignore_patterns('*.m','*.h'))
shutil.copyfile(HERE/'NOTICE.md',licenses/'HAO-NOTICE.md')
report={'status':'OFFLINE_LOCAL_CANDIDATE_HARDWARE_UNTESTED','pci':'8086:7d67','build':'26B131','kernel':'native 27.2.0',
 'upstream_revision':'ae3cc3e12f421e47b1c6edc77875bbd8aadf2b0f','scope':'private staging only; no installer or boot selection',
 'kernel_proofs':'RUN THE GENERATED PRIVATE CHECKER FOR THESE EXACT BINARIES','ui_models':json.loads((w/'out/ui-tests/result.json').read_text()),
 'translator_exports':json.loads((w/'out/translator-api-check.json').read_text()),
 'CPU_compiler_probe':json.loads((w/'out/translation-tests/pipeline-result.json').read_text()),
 'hardware':'OPEN: acceleration, actual WindowServer UI helper use, display connectors/modeset, sleep/wake, HDR/media/performance',
 'default_display_variant':'XeGfxIntelFB; NMIntelFB is a separate alternative, never combine both',
 'noop_model_in_payload':False,'entries':inventory(payload)}
(out/'manifest.json').write_text(json.dumps(report,indent=2)+'\n')
(out/'runtime-closure.json').write_text(json.dumps({str(p.relative_to(out)):str(s.relative_to(w)) for p,s in closure.items()},indent=2)+'\n')
print('PASS: private candidate packaged with Scoped RenderBox, Full-Sync, Intel ANV and AIR runtime; hardware tests open')
