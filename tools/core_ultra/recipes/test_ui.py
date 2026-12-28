import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from environment import *
"""CPU models of the generated sources, plus inactive loading of the real helpers."""
from pathlib import Path
import subprocess,re,os,json,sys
ui=w/'out/ui'
fix=ROOT/'tools/rdna3/rdna3_ui/tests'
out=w/'out/ui-tests';out.mkdir(exist_ok=True)
sdk=str(sdk)
cc=Path(env['DEVELOPER_DIR'])/'Toolchains/XcodeDefault.xctoolchain/usr/bin/clang'
flags=[cc,'-isysroot',sdk,'-arch','x86_64','-mmacosx-version-min=26.0','-fblocks',
 '-Wno-incompatible-pointer-types','-Wno-protocol','-Wno-objc-method-access',
 '-framework','Foundation','-framework','Metal','-framework','CoreFoundation','-framework','IOKit','-framework','IOSurface']
results={}
def run(args):
 p=subprocess.run([str(x) for x in args],env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 with (out/'tests.log').open('a') as f:f.write(p.stdout)
 if p.returncode:raise ValueError(p.stdout[-4000:])
 return p.stdout.strip()
def names(t):
 for a,b in [('RDNA4MTLRenderEncoder','HAOWTLRenderCommandEncoder'),('RDNA4MTLComputeEncoder','HAOWTLComputeCommandEncoder'),
 ('RDNA4MTL','HAOWTL'),('HAORDNA3','HAOWTL'),('hao_rdna3','hao_wtl')]:t=t.replace(a,b)
 return t
common=names((fix/'common_fixture.inc').read_text()).replace('fixtureVendor=0x1002,fixtureProduct=0x7480','fixtureVendor=0x8086,fixtureProduct=0x7d67')
common=common.replace('(void)type;return !fixtureNeverPCI && entry==3;',
 'return (!strcmp(type,"NMXAccel")&&entry==1)||(!strcmp(type,"IOPCIDevice")&&!fixtureNeverPCI&&entry==3);')
common=common.replace('CFSTR("HAO,RDNA3MetalBackend")','CFSTR("HAO,WTL7d67Backend")')
common=common.replace('    int item=CFEqual(key,CFSTR("vendor-id"))?',
 '    if(CFEqual(key,CFSTR("HAO,WTLKernelProof"))){uint32_t t[2]={1,7};return CFDataCreate(NULL,(const UInt8*)t,8);}\n    int item=CFEqual(key,CFSTR("vendor-id"))?')
common+='\nstatic const char *FixtureClassImageName(Class c){(void)c;return "/private/model/HAOWTLMetal.bundle/Contents/MacOS/HAOWTLMetal";}\n'
guard='\n'.join(l for l in (ui/'guard/WTLDeviceGuard.m').read_text().splitlines() if not l.startswith(('#include','#import')))
for sym in ('IORegistryEntryIDMatching','IOServiceGetMatchingService','IOObjectConformsTo','IOObjectRelease',
 'IORegistryEntryGetParentEntry','IORegistryEntryCreateCFProperty','class_getImageName'):
 guard=guard.replace(sym,'Fixture'+sym if sym!='class_getImageName' else 'FixtureClassImageName')
guard=guard.replace('uname(','FixtureUname(').replace('sysctlbyname(','FixtureSysctl(').replace('MTLCopyAllDevices()','FixtureCopyDevices()')
cases=r'''
int main(void){@autoreleasepool{
 HAOWTLDevice *device=[HAOWTLDevice new];device.registryID=1234;fixtureDevice=device;unsigned checks=0;
 uint32_t vendors[]={0,0x1002,0x8086,0x10de};uint32_t ids[]={0,0x7d67,0x7d41,0x9a49,0xa780};
 for(unsigned v=0;v<4;v++)for(unsigned d=0;d<5;d++){
  fixtureVendor=vendors[v];fixtureProduct=ids[d];assert(HAOWTLDeviceAllowed(device)==(vendors[v]==0x8086&&ids[d]==0x7d67));++checks;
 }
 fixtureVendor=0x8086;fixtureProduct=0x7d67;assert(HAOWTLDeviceAllowed(device));++checks;
 for(fixtureBackendMode=1;fixtureBackendMode<=6;fixtureBackendMode++){assert(!HAOWTLDeviceAllowed(device));++checks;}fixtureBackendMode=0;
 for(fixtureBytes=0;fixtureBytes<4;fixtureBytes++){assert(!HAOWTLDeviceAllowed(device));++checks;}fixtureBytes=4;
 for(fixtureMissing=1;fixtureMissing<=2;fixtureMissing++){assert(!HAOWTLDeviceAllowed(device));++checks;}fixtureMissing=0;
 fixtureBuild="26C62";assert(!HAOWTLDeviceAllowed(device));++checks;fixtureBuild="26B131";
 fixtureRelease="27.3.0";assert(!HAOWTLDeviceAllowed(device));++checks;fixtureRelease="27.2.0";
 fixtureNeverPCI=1;assert(!HAOWTLDeviceAllowed(device));++checks;fixtureNeverPCI=0;
 OtherGPU *other=[OtherGPU new];other.registryID=1234;assert(!HAOWTLDeviceAllowed(other));++checks;
 fixtureDevice=other;fixtureExtraDevice=device;id selected=HAOWTLCopyDevice();assert(selected==device);[selected release];++checks;
 printf("PASS: %u actual guard/model cases: build, service token, PCI identity, wrong types/sizes/classes, mixed GPU selection\n",checks);
}}
'''
classes='''
@interface HAOWTLDevice:NSObject
@property uint64_t registryID;
@end
@implementation HAOWTLDevice
@end
@interface OtherGPU:NSObject
@property uint64_t registryID;
@end
@implementation OtherGPU
@end
'''
p=out/'guard.m';p.write_text(common+classes+guard+cases)
run([*flags,'-fno-objc-arc',p,'-o',out/'guard']);results['guard']=run([out/'guard'])
sync=(ui/'sync-source/wtl-full-sync.m').read_text().replace('#import "WTLDeviceGuard.h"','')
sync=sync.replace('__attribute__((constructor)) static void hao_wtl_sync_init(void)','static void hao_wtl_sync_init(void)')
for a,b in [('getprogname()','FixtureProgramName()'),('pthread_create(','FixtureThreadCreate('),('pthread_detach(','FixtureThreadDetach('),
 ('IOSurfaceGetID(','FixtureSurfaceID('),('IOSurfaceCopyValue(','FixtureSurfaceValue(')]:sync=sync.replace(a,b)
main=names((fix/'sync_main.inc').read_text())
main=main.replace('fixtureVendor=0x8086;assert(hao_wtl_install_checked()==0);fixtureVendor=0x1002;',
 'fixtureVendor=0x1002;assert(hao_wtl_install_checked()==0);fixtureVendor=0x8086;')
main=main.replace('fixtureRevision=0xc8;assert(hao_wtl_install_checked()==0);fixtureRevision=0xc0;',
 'fixtureProduct=0x9a49;assert(hao_wtl_install_checked()==0);fixtureProduct=0x7d67;')
main=main.replace('fixtureMissing=3;','fixtureMissing=2;')
p=out/'sync.m';p.write_text(common+names((fix/'sync_prefix.inc').read_text())+guard+sync+main)
run([*flags,'-fno-objc-arc','-I',ui/'sync-source',p,'-o',out/'sync']);results['sync']=run([out/'sync'])
inactive=names((fix/'inactive_load.m').read_text()).replace('const void *replacement,*original;','const void *replacement,*original;')
# Also intercept device enumeration: no actual MTLDevice factory may be called off-scope.
inactive=inactive.replace('int main(','''static NSArray *interceptedEnumeration(void){++gpuCalls;return @[];}
__attribute__((used)) static struct {const void *replacement,*original;} enumerateInterpose
__attribute__((section("__DATA,__interpose"))) = {(const void *)&interceptedEnumeration,(const void *)&MTLCopyAllDevices};
int main(''')
p=out/'inactive.m';p.write_text(inactive)
run([*flags,'-fobjc-arc',p,'-o',out/'inactive'])
results['inactive_helpers']=run([out/'inactive',ui/'libHAOWTLFullSync.dylib',ui/'scoped/RenderBox.framework/Versions/A/rbfix.dylib'])
(out/'result.json').write_text(json.dumps({'status':'PASS','results':results,'scope':'CPU model and inactive helper load; no GPU or driver opened; no hardware result'},indent=2)+'\n')
print(json.dumps(results,indent=2))
