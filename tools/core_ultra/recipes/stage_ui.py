import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from environment import *
import importlib.util, shutil, re, json
ui=w/'out/ui'
ui.mkdir(parents=True,exist_ok=True)
guard=ui/'guard';guard.mkdir(exist_ok=True)
for name in ('WTLDeviceGuard.h','WTLDeviceGuard.m','WTLDeviceGuardARC.m'):shutil.copyfile(HERE/'ui'/name,guard/name)

# Keep upstream files untouched beside a private Objective-C namespace, avoiding
# runtime class collisions with another WTL/NullMoth Metal plugin in a process.
plugin=w/'source/hao-plugin'
plugin.mkdir(exist_ok=True)
for p in (w/'source/plugin').iterdir():
 if p.is_file():
  try: t=p.read_text()
  except UnicodeError:shutil.copyfile(p,plugin/p.name);continue
  (plugin/p.name.replace('NVMTL','HAOWTL')).write_text(t.replace('NVMTL','HAOWTL'))
for p in guard.iterdir():shutil.copyfile(p,plugin/p.name)
def one(p,a,b):
 t=p.read_text()
 if t.count(a)!=1:raise ValueError((str(p),a[:80],t.count(a)))
 p.write_text(t.replace(a,b))
p=plugin/'HAOWTLDevice.m'
one(p,'#include <dlfcn.h>','#include <dlfcn.h>\n#import "WTLDeviceGuard.h"')
one(p,'- (instancetype)initWithAcceleratorPort:(mach_port_t)port {',
    '- (instancetype)initWithAcceleratorPort:(mach_port_t)port {\n    if(!HAOWTLServiceAllowed(port)) {self=[super init];return nil;}')
one(p,'    if (getenv("HAOWTL_ENABLE")) return true;',
    '    if(HAOWTLBuildAllowed()&&!getenv("HAO_WTL_METAL_OFF")) return true;')
# NVIDIA-specific codec/ANGLE constructors are irrelevant to this Intel-only carrier.
for name in ('nvmtl_nvdec_in_decode_service','nvmtl_angle_allow_nvidia'):
 one(p,'static void '+name+'(void)\n{','static void '+name+'(void)\n{\n    return; /* Intel-only: never register NVIDIA codecs or change ANGLE environment. */')
bundle='/Library/GPUBundles/HAOWTLMetal.bundle/Contents/MacOS'
for p in plugin.iterdir():
 if p.suffix in ('.m','.h','.c'):
  t=p.read_text().replace('/Library/GPUBundles/nvmtl/',bundle+'/')
  p.write_text(t)
# This private carrier is the single supported Metal plugin personality.
import plistlib
p=w/'source/kexts/XeGfxAccel/accel/xe/Info.plist'
d=plistlib.loads(p.read_bytes());d['IOKitPersonalities']['XeGfxAccel']['MetalPluginClassName']='HAOWTLDevice';p.write_bytes(plistlib.dumps(d,sort_keys=False))

sys.path.insert(0,str(ROOT/'tools/rdna3/rdna3_ui'))
from derive_sync import derive
kit=Path(cfg['kit'])
code,pins=derive(ROOT,kit)
for a,b in (('RDNA4DeviceGuard','WTLDeviceGuard'),('HAORDNA4','HAOWTL'),('hao_rdna4','hao_wtl'),('HAO_RDNA4','HAO_WTL'),
 ('RDNA4MTLDevice','HAOWTLDevice'),('RDNA4MTLCommandBuffer','HAOWTLCommandBuffer'),('RDNA4MTLRenderEncoder','HAOWTLRenderCommandEncoder'),
 ('RDNA4MTLComputeEncoder','HAOWTLComputeCommandEncoder'),('RDNA4MTLBuffer','HAOWTLBuffer'),('RDNA4','WTL7d67')):
 code=code.replace(a,b)
code=code.replace('MTLCreateSystemDefaultDevice()','HAOWTLCopyDevice()')
sync=ui/'sync-source';sync.mkdir(exist_ok=True)
(sync/'wtl-full-sync.m').write_text(code)
for name in ('WTLDeviceGuard.h','WTLDeviceGuard.m'):shutil.copyfile(guard/name,sync/name)
shutil.copyfile(kit/'Sources/rs_copy_metallib.h',sync/'rs_copy_metallib.h')
for name in ('LICENSE','NOTICE.md'):shutil.copyfile(kit/'Upstream'/name,sync/('UPSTREAM-'+name))
import json
(ui/'sync-inputs.json').write_text(json.dumps(pins,indent=2)+'\n')

sys.path.insert(0,str(ROOT/'tools'))
import stage_navi21_renderbox as rb
rb.FAMILY_VARIANTS['wtl-7d67']={'name':'WTL 7d67 private','slug':'wtl','ids':('7d67',)}
stage=ui/'scoped-source'
if stage.exists():raise ValueError('Preserve existing scoped output; choose fresh directory')
import argparse
rb.stage(argparse.Namespace(x299=Path(cfg['x299']),output=stage,variant='wtl-7d67',profile='status',build=False))
src=stage/'source'
for p in (src/'AgentRenderBoxFix.m',src/'profiles/ScopedRenderBoxFix-FileProvider-20261220.m',src/'RenderBoxSpecialization.inc',src/'prepare.py'):
 p.write_text(p.read_text().replace('AMDPCIDeviceGuard','WTLDeviceGuard').replace('HAOAMDDeviceAllowed','HAOWTLDeviceAllowed'))
for name in ('WTLDeviceGuard.h','WTLDeviceGuard.m','WTLDeviceGuardARC.m'):shutil.copyfile(guard/name,src/name)
(src/'AMDPCIDeviceGuard.h').unlink();(src/'AMDPCIDeviceGuard.m').unlink()
p=src/'profiles/ScopedRenderBoxFix-FileProvider-20261220.m'
t=p.read_text().replace('MTLCreateSystemDefaultDevice()','HAOWTLCopyDevice()');p.write_text(t)
one(p,'#import "RenderBoxSpecialization.inc"','#import "RenderBoxSpecialization.inc"\nstatic BOOL haoWTLScopedHost;')
one(p,'__attribute__((visibility("default"))) BOOL HAOInstallStatusRenderBox(void) {',
 '__attribute__((visibility("default"))) BOOL HAOInstallStatusRenderBox(void) {\n    if(!haoWTLScopedHost||!HAOWTLBuildAllowed())return NO;')
one(p,'    if (name && !strcmp(name, "WindowServer")) return;',
 '    if (name && !strcmp(name, "WindowServer")) return;\n    if(!HAOWTLBuildAllowed())return;')
one(p,'        if (!strcmp(resolved, targetPaths[i])) {','        if (!strcmp(resolved, targetPaths[i])) {\n            haoWTLScopedHost=YES;')
one(p,'    if (!eligible) return;','    if (!eligible) return;\n    haoWTLScopedHost=YES;')
p=src/'prepare.py'
one(p,'        overlay.rename(args.output)','        framework.rename(args.output)')
one(p,"        print(f'Generated four-file HAO overlay at {args.output}')","        print(f'Built local WTL scoped framework at {args.output}')")
print('Private 7d67 Scoped RenderBox / Full-Sync and Metal sources prepared')

p=plugin/'HAOWTLObjects.m';t=p.read_text();anchor='static void nvmtl_conf_knobs(void)\n{'
if anchor not in t:raise ValueError('upstream configuration constructor changed')
p.write_text(t.replace(anchor,anchor+'\n    return; /* Keep process environment untouched in this Intel port. */'))
p=plugin/'HAOWTLDevice.m';p.write_text(p.read_text().replace('/Contents/MacOS/intel_icd.json','/Contents/Resources/intel_icd.json'))
