/* Original HAO CPU fixtures, MIT. No driver or GPU is opened. */
#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#import <IOKit/IOKitLib.h>
#import <IOSurface/IOSurface.h>
#import <objc/runtime.h>
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/sysctl.h>
#include <sys/utsname.h>
#include <pthread.h>
#include <unistd.h>

static uint32_t fixtureVendor=0x1002,fixtureProduct=0x7480,fixtureRevision=0xc0;
static int fixtureBackendMode;
static int fixtureBytes=4,fixtureMissing,fixtureMatchMissing,fixtureRootMissing,fixtureNeverPCI;
static unsigned fixtureReleases,fixtureParents,fixtureQueries,fixtureMetalCalls,fixtureThreads;
static const char *fixtureRelease="27.2.0",*fixtureBuild="26B131",*fixtureProcess="WindowServer";
static int fixtureSysctlFail,fixtureUnameFail;
static id fixtureDevice;
static CFMutableDictionaryRef FixtureIORegistryEntryIDMatching(uint64_t ident) {
    if(!ident || fixtureMatchMissing)return NULL;
    return CFDictionaryCreateMutable(NULL,0,NULL,NULL);
}
static io_service_t FixtureIOServiceGetMatchingService(mach_port_t port,CFDictionaryRef match) {
    (void)port;CFRelease(match);return fixtureRootMissing?0:1;
}
static boolean_t FixtureIOObjectConformsTo(io_object_t entry,const io_name_t type) {
    (void)type;return !fixtureNeverPCI && entry==3;
}
static kern_return_t FixtureIOObjectRelease(io_object_t entry) {
    assert(entry);++fixtureReleases;return 0;
}
static kern_return_t FixtureIORegistryEntryGetParentEntry(io_registry_entry_t entry,const io_name_t plane,io_registry_entry_t *parent) {
    (void)plane;*parent=entry+1;++fixtureParents;return 0;
}
static CFTypeRef FixtureIORegistryEntryCreateCFProperty(io_registry_entry_t entry,CFStringRef key,CFAllocatorRef allocator,IOOptionBits options) {
    (void)entry;(void)allocator;(void)options;++fixtureQueries;
    if(CFEqual(key,CFSTR("HAO,RDNA3MetalBackend"))) {
        if(fixtureBackendMode==1)return NULL;
        if(fixtureBackendMode==2)return CFRetain(kCFBooleanTrue);
        uint32_t token[3]={fixtureBackendMode==4?2u:1u,fixtureBackendMode==5?7u:15u,0};
        CFIndex bytes=fixtureBackendMode==3?4:fixtureBackendMode==6?12:8;
        return CFDataCreate(NULL,(const UInt8 *)token,bytes);
    }
    int item=CFEqual(key,CFSTR("vendor-id"))?1:CFEqual(key,CFSTR("device-id"))?2:3;
    if(fixtureMissing==item)return NULL;
    uint32_t word=item==1?fixtureVendor:item==2?fixtureProduct:fixtureRevision;
    return CFDataCreate(NULL,(const UInt8 *)&word,fixtureBytes);
}
static int FixtureUname(struct utsname *value) {
    if(fixtureUnameFail)return -1;
    memset(value,0,sizeof(*value));snprintf(value->release,sizeof(value->release),"%s",fixtureRelease);return 0;
}
static int FixtureSysctl(const char *name,void *value,size_t *size,void *newvalue,size_t newsize) {
    (void)newvalue;(void)newsize;assert(!strcmp(name,"kern.osversion"));
    if(fixtureSysctlFail)return -1;
    size_t count=strlen(fixtureBuild)+1;assert(count<=*size);memcpy(value,fixtureBuild,count);*size=count;return 0;
}
static const char *FixtureProgramName(void){return fixtureProcess;}
static id<MTLDevice> FixtureCreateDevice(void){++fixtureMetalCalls;return [fixtureDevice retain];}
static int FixtureThreadCreate(pthread_t *thread,const pthread_attr_t *attr,void *(*function)(void *),void *arg) {
    (void)attr;(void)function;(void)arg;++fixtureThreads;*thread=(pthread_t)1;return 0;
}
static int FixtureThreadDetach(pthread_t thread){(void)thread;return 0;}

static id fixtureExtraDevice;
static NSArray *FixtureCopyDevices(void){++fixtureMetalCalls;return fixtureExtraDevice?[[NSArray alloc]initWithObjects:fixtureDevice,fixtureExtraDevice,nil]:fixtureDevice?[[NSArray alloc]initWithObjects:fixtureDevice,nil]:[NSArray new];}
