import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from environment import *
import os,subprocess,plistlib,json,hashlib,shutil
ui=w/'out/ui';clang=cc
subprocess.run([cfg['python'],'-I','-B',HERE/'recipes/stage_ui.py'],env=env,check=True)
def run(args,log=None):
 p=subprocess.run([str(x) for x in args],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
 if log:(w/'logs'/log).write_text(p.stdout)
 if p.returncode:raise RuntimeError(p.stdout[-5000:])
 return p.stdout
def sign(p):
 run(['/usr/bin/codesign','--force','--sign','-','--signature-size','8','--timestamp=none',p])
 run(['/usr/bin/codesign','--verify','--deep','--strict',p])
for folder in (ui/'guard',ui/'sync-source',ui/'scoped-source/source',w/'source/hao-plugin'):
 p=folder/'WTLDeviceGuard.h';t=p.read_text().replace('HAOWTLCopyDevice(void);','HAOWTLCopyDevice(void) NS_RETURNS_RETAINED;');p.write_text(t)
p=ui/'scoped-source/source/prepare.py'
t=p.read_text().replace("SOURCE / 'WTLDeviceGuard.m'","SOURCE / 'WTLDeviceGuardARC.m'");p.write_text(t)
rb=ui/'scoped/RenderBox.framework';rb.parent.mkdir(exist_ok=True)
run([cfg['python'],'-I','-B',p,Path(cfg['hao']),
 cfg['cache'],
 cfg['resources'],rb], 'wtl-scoped-build.log')
src=ui/'sync-source'
common=[clang,'-arch','x86_64','-isysroot',env['SDKROOT'],'-mmacosx-version-min=26.0','-O2','-fblocks',
 '-framework','Foundation','-framework','Metal','-framework','CoreFoundation','-framework','IOKit']
helper=ui/'libHAOWTLFullSync.dylib'
run([*common,'-dynamiclib','-fno-objc-arc','-Wno-deprecated-declarations','-framework','IOSurface','-I',src,
 '-Wl,-install_name,@loader_path/libHAOWTLFullSync.dylib',src/'wtl-full-sync.m',src/'WTLDeviceGuard.m','-o',helper],'wtl-full-sync-build.log');sign(helper)
plugin=w/'source/hao-plugin'
# Vblank correction has no role in the requested Metal/RenderBox trial.
p=plugin/'HAOWTLGLVBlank.m';t=p.read_text();anchor='static void nvmtl_gl_vblank_fix(void)\n{'
if t.count(anchor)!=1:raise ValueError('vblank constructor source changed')
p.write_text(t.replace(anchor,anchor+'\n    return; /* Private Metal-only trial: leave AppKit OpenGL synchronization untouched. */'))
bundle=w/'out/carrier/HAOWTLMetal.bundle';b=bundle/'Contents/MacOS';b.mkdir(parents=True,exist_ok=True)
shutil.copyfile(helper,b/helper.name)
run([*common,'-bundle','-fobjc-arc','-DHAOWTL_RELEASE=1','-Wno-protocol','-Wno-incomplete-implementation',
 '-I',w/'inputs/Vulkan-Headers/include','-I',plugin,plugin/'HAOWTLDevice.m',plugin/'WTLDeviceGuardARC.m',
 b/helper.name,'-o',b/'HAOWTLMetal','-framework','IOSurface'],'wtl-carrier-build.log')
(bundle/'Contents/Info.plist').write_bytes(plistlib.dumps({'CFBundleIdentifier':'org.hao.local.WTL7d67Metal',
 'CFBundleName':'HAOWTLMetal','CFBundleExecutable':'HAOWTLMetal','CFBundleVersion':'0.0.48',
 'CFBundlePackageType':'BNDL','HAOTargetBuild':'26B131','HAOTargetPCI':'8086:7d67','HAOHardwareTests':'OPEN'},sort_keys=False))
shutil.copyfile(w/'out/xlate-target/release/libnvmtl_translate.dylib',b/'libnvmtl_translate.dylib')
for p in (rb,b/'libnvmtl_translate.dylib',bundle):sign(p)
record={'status':'BUILT_UI_AND_CARRIER_BACKEND_GATED','pci':'8086:7d67','build':'26B131',
 'hardware_tests':'OPEN','physical_backend_qualification':'OPEN','installation_prepared':False,
 'files':{str(p.relative_to(w)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (rb/'Versions/A/rbfix.dylib',helper,b/'HAOWTLMetal')}}
(ui/'component-record.json').write_text(json.dumps(record,indent=2)+'\n')
print('PASS: private Scoped RenderBox, Full-Sync and Metal carrier built; physical backend and hardware tests remain open')
