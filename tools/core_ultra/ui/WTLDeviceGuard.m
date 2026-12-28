/* Original HAO integration, MIT. Local experiment; no GPU certification. */
#import "WTLDeviceGuard.h"
#import <objc/runtime.h>
#include <sys/utsname.h>
#include <sys/sysctl.h>
#include <string.h>
BOOL HAOWTLBuildAllowed(void) {
 struct utsname host;char build[128]={0};size_t n=sizeof(build)-1;
 return !uname(&host)&&!strcmp(host.release,"27.2.0")&&
  !sysctlbyname("kern.osversion",build,&n,NULL,0)&&!strcmp(build,"26B131");
}
static BOOL token(io_registry_entry_t e,CFStringRef name,uint32_t flags) {
 CFTypeRef d=IORegistryEntryCreateCFProperty(e,name,kCFAllocatorDefault,0);BOOL ok=NO;
 if(d&&CFGetTypeID(d)==CFDataGetTypeID()&&CFDataGetLength((CFDataRef)d)==8){
  uint32_t v[2];memcpy(v,CFDataGetBytePtr((CFDataRef)d),8);ok=v[0]==1&&v[1]==flags;
 }if(d)CFRelease(d);return ok;
}
static BOOL word(io_registry_entry_t e,CFStringRef name,uint32_t want){
 CFTypeRef d=IORegistryEntryCreateCFProperty(e,name,kCFAllocatorDefault,0);BOOL ok=NO;
 if(d&&CFGetTypeID(d)==CFDataGetTypeID()&&CFDataGetLength((CFDataRef)d)==4){
  const UInt8*b=CFDataGetBytePtr((CFDataRef)d);uint32_t v=b[0]|b[1]<<8|b[2]<<16|b[3]<<24;ok=v==want;
 }if(d)CFRelease(d);return ok;
}
BOOL HAOWTLServiceAllowed(io_service_t e){
 if(!HAOWTLBuildAllowed()||!e||!IOObjectConformsTo(e,"NMXAccel")||!token(e,CFSTR("HAO,WTL7d67Backend"),15))return NO;
 io_registry_entry_t p=0;
 if(IORegistryEntryGetParentEntry(e,kIOServicePlane,&p)!=KERN_SUCCESS)return NO;
 for(unsigned i=0;p&&i<32;i++){
  if(IOObjectConformsTo(p,"IOPCIDevice")){
   BOOL ok=word(p,CFSTR("vendor-id"),0x8086)&&word(p,CFSTR("device-id"),0x7d67)&&token(p,CFSTR("HAO,WTLKernelProof"),7);
   IOObjectRelease(p);return ok;
  }
  io_registry_entry_t next=0;kern_return_t r=IORegistryEntryGetParentEntry(p,kIOServicePlane,&next);IOObjectRelease(p);p=r==KERN_SUCCESS?next:0;
 }if(p)IOObjectRelease(p);return NO;
}
BOOL HAOWTLDeviceAllowed(id<MTLDevice> d){
 Class c=objc_lookUpClass("HAOWTLDevice");const char *image=c?class_getImageName(c):NULL;
 const char *suffix="/HAOWTLMetal.bundle/Contents/MacOS/HAOWTLMetal";
 if(!HAOWTLBuildAllowed()||!d||!c||object_getClass(d)!=c||!image||strlen(image)<strlen(suffix)||strcmp(image+strlen(image)-strlen(suffix),suffix)||!d.registryID)return NO;
 CFMutableDictionaryRef m=IORegistryEntryIDMatching(d.registryID);if(!m)return NO;
 io_service_t s=IOServiceGetMatchingService(kIOMainPortDefault,m);BOOL ok=HAOWTLServiceAllowed(s);if(s)IOObjectRelease(s);return ok;
}
id<MTLDevice> HAOWTLCopyDevice(void){
 if(!HAOWTLBuildAllowed())return nil;
 NSArray *all=MTLCopyAllDevices();id<MTLDevice> selected=nil;
 for(id<MTLDevice>d in all)if(HAOWTLDeviceAllowed(d)){selected=[d retain];break;}
 [all release];return selected;
}
