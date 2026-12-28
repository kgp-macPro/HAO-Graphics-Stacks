import os
from pathlib import Path
import json,subprocess,os,re,hashlib
W=Path(os.environ['HAO_NAVI10_WORK']);c=json.loads((W/'config.json').read_text());out=W/'tests';out.mkdir(exist_ok=True)
env=dict(os.environ,DEVELOPER_DIR=c['developer'],SDKROOT=c['sdk']);clang=c['clang']
guard=(W/'run-a/renderbox/source/AMDPCIDeviceGuard.m').read_text()
guard='\n'.join(l for l in guard.splitlines() if not l.startswith('#'))
for name in ('IORegistryEntryIDMatching','IOServiceGetMatchingService','IOObjectConformsTo','IOObjectRelease','IORegistryEntryGetParentEntry','IORegistryEntryCreateCFProperty'):guard=guard.replace(name,'Fixture'+name)
fixture=r'''
#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#import <IOKit/IOKitLib.h>
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdbool.h>
#include <string.h>
static uint32_t vendor=0x1002,device=0x731f;static unsigned bytes=4,missing,wrongType;static bool noDict,noService,neverPCI;
@interface FakeDevice:NSObject
@property uint64_t registryID;
@end
@implementation FakeDevice
@end
static CFMutableDictionaryRef FixtureIORegistryEntryIDMatching(uint64_t n){assert(n==42);return noDict?NULL:CFDictionaryCreateMutable(NULL,0,NULL,NULL);}
static io_service_t FixtureIOServiceGetMatchingService(mach_port_t port,CFDictionaryRef m){(void)port;CFRelease(m);return noService?0:1;}
static boolean_t FixtureIOObjectConformsTo(io_object_t e,const io_name_t type){assert(!strcmp(type,"IOPCIDevice"));return !neverPCI&&e==3;}
static kern_return_t FixtureIOObjectRelease(io_object_t e){assert(e>=1&&e<=3);return KERN_SUCCESS;}
static kern_return_t FixtureIORegistryEntryGetParentEntry(io_registry_entry_t e,const io_name_t plane,io_registry_entry_t*p){(void)plane;if(e<3){*p=e+1;return KERN_SUCCESS;}return KERN_FAILURE;}
static CFTypeRef FixtureIORegistryEntryCreateCFProperty(io_registry_entry_t e,CFStringRef key,CFAllocatorRef a,IOOptionBits o){
 (void)a;(void)o;assert(e==3);unsigned i=CFEqual(key,CFSTR("vendor-id"))?1:CFEqual(key,CFSTR("device-id"))?2:0;assert(i);
 if(missing==i)return NULL;if(wrongType==i)return CFRetain(CFSTR("not data"));uint32_t data[2]={i==1?vendor:device,0};return CFDataCreate(NULL,(const UInt8*)data,bytes);
}
'''
main=r'''
int main(){@autoreleasepool{
 FakeDevice*d=[FakeDevice new];d.registryID=42;unsigned count=0;
 uint32_t vendors[]={0,0x1002,0x8086,0x10de},ids[]={0,0x731f,0x731e,0x73bf,0x73ff,0x67df,0x687f,0x7550};
 for(unsigned v=0;v<4;v++)for(unsigned i=0;i<8;i++){vendor=vendors[v];device=ids[i];assert(HAOAMDDeviceAllowed((id<MTLDevice>)d)==(vendor==0x1002&&device==0x731f));count++;}
 vendor=0x1002;device=0x731f;assert(!HAOAMDDeviceAllowed(nil));count++;d.registryID=0;assert(!HAOAMDDeviceAllowed((id<MTLDevice>)d));count++;d.registryID=42;
 noDict=true;assert(!HAOAMDDeviceAllowed((id<MTLDevice>)d));count++;noDict=false;
 noService=true;assert(!HAOAMDDeviceAllowed((id<MTLDevice>)d));count++;noService=false;
 neverPCI=true;assert(!HAOAMDDeviceAllowed((id<MTLDevice>)d));count++;neverPCI=false;
 for(bytes=0;bytes<4;bytes++){assert(!HAOAMDDeviceAllowed((id<MTLDevice>)d));count++;}bytes=4;
 for(missing=1;missing<=2;missing++){assert(!HAOAMDDeviceAllowed((id<MTLDevice>)d));count++;}missing=0;
 for(wrongType=1;wrongType<=2;wrongType++){assert(!HAOAMDDeviceAllowed((id<MTLDevice>)d));count++;}wrongType=0;
 assert(HAOAMDDeviceAllowed((id<MTLDevice>)d));count++;bytes=8;assert(HAOAMDDeviceAllowed((id<MTLDevice>)d));count++;
 printf("PASS: %u actual Navi 10 guard cases; wrong GPUs, malformed properties and missing registry paths decline\n",count);
 [d release];
}}
'''
(out/'guard.m').write_text(fixture+guard+main)
flags=[clang,'-arch','x86_64','-isysroot',c['sdk'],'-mmacosx-version-min=26.0','-O2','-fblocks','-framework','Foundation','-framework','Metal','-framework','IOKit','-framework','CoreFoundation']
subprocess.run([*flags,'-fno-objc-arc',out/'guard.m','-o',out/'guard'],env=env,check=True)
r=subprocess.run([out/'guard'],env=env,text=True,stdout=subprocess.PIPE,check=True);print(r.stdout,end='');(out/'guard-result.json').write_text(json.dumps({'status':'PASS','output':r.stdout,'scope':'actual guard source, CPU model only; no GPU or IOKit client opened'},indent=2)+'\n')
inactive=r'''
#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#import <IOKit/IOKitLib.h>
#include <dlfcn.h>
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static unsigned calls;
static id noDefault(void){calls++;return nil;}
static NSArray*noDevices(void){calls++;return @[];}
static kern_return_t noOpen(io_service_t s,task_port_t p,uint32_t k,io_connect_t*c){(void)s;(void)p;(void)k;(void)c;abort();}
#define INTERPOSE(a,b,n) __attribute__((used)) static struct{const void*replacement,*original;} n __attribute__((section("__DATA,__interpose")))={(const void*)&a,(const void*)&b}
INTERPOSE(noDefault,MTLCreateSystemDefaultDevice,d);INTERPOSE(noDevices,MTLCopyAllDevices,e);INTERPOSE(noOpen,IOServiceOpen,o);
int main(int argc,char**argv){@autoreleasepool{
 assert(argc==3);unsetenv("HAO_V20_METAL_CONTROL");unsetenv("AMD_ONEQUEUE_TEST");setenv("AMD_RINGSYNC","NAVI10_SENTINEL",1);
 void*s=dlopen(argv[1],RTLD_NOW|RTLD_LOCAL);if(!s){fprintf(stderr,"%s\n",dlerror());return 1;}
 int(*ready)(void)=dlsym(s,"hao_v20_ready");assert(ready&&ready()==0);
 void*r=dlopen(argv[2],RTLD_NOW|RTLD_LOCAL);if(!r){fprintf(stderr,"%s\n",dlerror());return 1;}
 assert(dlsym(r,"HAOInstallStatusRenderBox"));assert(!calls);assert(!strcmp(getenv("AMD_RINGSYNC"),"NAVI10_SENTINEL"));
 puts("PASS: actual signed Full-Sync and Scoped RenderBox helpers load off-scope; sync inactive; zero Metal factories or physical IOKit client opens; environment preserved");
}}
'''
(out/'inactive.m').write_text(inactive)
subprocess.run([*flags,'-fobjc-arc',out/'inactive.m','-o',out/'inactive'],env=env,check=True)
for tag in ('a','b'):
 run=W/('run-'+tag);helper=run/'full-sync/complete-bundle/System/Library/Extensions/AMDRadeonX6000MTLDriver.bundle/Contents/Frameworks/libHAORingSync.dylib';rb=run/'renderbox/overlay/files/System/Library/PrivateFrameworks/RenderBox.framework/Versions/A/rbfix.dylib'
 r=subprocess.run([out/'inactive',helper,rb],env=env,text=True,stdout=subprocess.PIPE,check=True);print(tag,r.stdout,end='');(out/('inactive-'+tag+'.json')).write_text(json.dumps({'status':'PASS','output':r.stdout,'hardware_test':False},indent=2)+'\n')
