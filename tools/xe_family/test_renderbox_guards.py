#!/usr/bin/env python3
"""Execute generated PCI guards with modeled IOKit and real CFData ownership."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parent))
from targets import target

PREFIX = r'''
#import <Foundation/Foundation.h>
#import <IOKit/IOKitLib.h>
#include <cassert>
#include <cstdint>
#include <initializer_list>
@protocol MTLDevice
@property(readonly) uint64_t registryID;
@end
@interface FakeDevice : NSObject <MTLDevice>
@property uint64_t registryID;
@end
@implementation FakeDevice
@end
constexpr unsigned fakeMainPortDefault=0;
unsigned vendor=0x8086,product=0,bytes=4,releases=0,depths=0;
bool missing=false,rootMissing=false,matchingMissing=false,neverPCI=false;
CFMutableDictionaryRef IORegistryEntryIDMatching(uint64_t id){
 if(!id||matchingMissing)return nullptr;
 return CFDictionaryCreateMutable(nullptr,0,nullptr,nullptr);
}
unsigned IOServiceGetMatchingService(unsigned,CFMutableDictionaryRef d){CFRelease(d);return rootMissing?0:1;}
bool IOObjectConformsTo(unsigned entry,const char*){return !neverPCI&&entry==3;}
void IOObjectRelease(unsigned){++releases;}
int IORegistryEntryGetParentEntry(unsigned entry,const char*,unsigned *parent){*parent=entry+1;++depths;return 0;}
CFTypeRef IORegistryEntryCreateCFProperty(unsigned,CFStringRef key,CFAllocatorRef,unsigned){
 if(missing)return nullptr;
 uint32_t word=CFEqual(key,CFSTR("vendor-id"))?vendor:product;
 return CFDataCreate(nullptr,reinterpret_cast<const UInt8*>(&word),bytes);
}
'''
SUFFIX = r'''
int main(){@autoreleasepool{
 FakeDevice *d=[FakeDevice new];d.registryID=1234;
 const unsigned expected=EXPECTED;
 for(unsigned v:{0x8086U,0x1002U,0U})for(unsigned p:{0x9a49U,0x9a40U,0x9a59U,0x4680U,0xa780U,0x46a6U,0U}){
  vendor=v;product=p;releases=depths=0;
  assert(bool(HAOIntelDeviceAllowed(d))==(v==0x8086&&p==expected));
  assert(releases==3&&depths==2);
 }
 vendor=0x8086;product=expected;
 for(unsigned n:{0U,1U,2U,3U}){bytes=n;assert(!HAOIntelDeviceAllowed(d));}bytes=4;
 missing=true;assert(!HAOIntelDeviceAllowed(d));missing=false;
 matchingMissing=true;assert(!HAOIntelDeviceAllowed(d));matchingMissing=false;
 rootMissing=true;assert(!HAOIntelDeviceAllowed(d));rootMissing=false;
 neverPCI=true;releases=depths=0;assert(!HAOIntelDeviceAllowed(d));assert(depths==32&&releases==33);neverPCI=false;
 d.registryID=0;assert(!HAOIntelDeviceAllowed(d));assert(!HAOIntelDeviceAllowed(nil));
 [d release];
}}
'''


def main(a):
    selected=target(a.family)
    env=dict(__import__('os').environ)
    env['DEVELOPER_DIR']=str(a.clang.resolve().parents[4]);env['SDKROOT']=str(a.sdk.resolve())
    checked=[]
    for label,source in [('scoped',a.candidate/'renderbox/scoped-source/source/IntelPCIDeviceGuard.m'),
                         ('sync',a.candidate/'renderbox/sync-source/IntelPCIDeviceGuard.m')]:
        text=source.read_text()
        text='\n'.join(line for line in text.splitlines() if not line.startswith(('#import','#include')))
        with tempfile.TemporaryDirectory(prefix='xe-guard-') as name:
            root=Path(name);unit=root/'guard.mm';exe=root/'guard'
            code=PREFIX+text+SUFFIX.replace('EXPECTED','0x'+selected['device'])
            for symbol in ('IORegistryEntryIDMatching','IOServiceGetMatchingService','IOObjectConformsTo','IOObjectRelease','IORegistryEntryGetParentEntry','IORegistryEntryCreateCFProperty'):
                code=code.replace(symbol,'Fixture'+symbol)
            code=code.replace('kIOMainPortDefault','fakeMainPortDefault')
            unit.write_text(code)
            subprocess.run([str(a.clang),'-arch','x86_64','-isysroot',str(a.sdk),'-std=c++17',
                            '-fno-objc-arc','-framework','Foundation','-framework','CoreFoundation',str(unit),'-o',str(exe)],check=True,env=env)
            subprocess.run([str(exe)],check=True,env=env)
        checked.append(label)
    print(json.dumps({'family':a.family,'passed':checked,'scope':'generated real guards; mocked IOKit hierarchy and real CFData; no GPU/driver loaded'}))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('candidate','clang','sdk'):p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--family',required=True)
    main(p.parse_args())
