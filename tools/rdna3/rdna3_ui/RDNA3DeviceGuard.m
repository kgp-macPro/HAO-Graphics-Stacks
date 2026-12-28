#import "RDNA3DeviceGuard.h"
#import <IOKit/IOKitLib.h>
#import <objc/runtime.h>
#include <stdint.h>
#include <string.h>
#include <sys/sysctl.h>
#include <sys/utsname.h>

BOOL HAORDNA3BuildAllowed(void) {
    struct utsname host;
    char build[128] = {0};
    size_t size = sizeof(build) - 1;
    return !uname(&host) && !strcmp(host.release, "27.2.0") &&
           !sysctlbyname("kern.osversion", build, &size, NULL, 0) &&
           !strcmp(build, "26B131");
}

// Future native backend must publish this two-word contract on its Metal service.
// The current GEN=3 survey kernel never publishes it; both UI components stay inactive.
static BOOL backendReady(io_registry_entry_t entry) {
    CFTypeRef token=IORegistryEntryCreateCFProperty(entry,CFSTR("HAO,RDNA3MetalBackend"),kCFAllocatorDefault,0);
    BOOL ready=NO;
    if(token && CFGetTypeID(token)==CFDataGetTypeID() && CFDataGetLength((CFDataRef)token)==8) {
        uint32_t values[2];memcpy(values,CFDataGetBytePtr((CFDataRef)token),8);
        ready=values[0]==1 && values[1]==15;
    }
    if(token)CFRelease(token);
    return ready;
}

static BOOL supportedDesktop(uint32_t product,uint32_t revision) {
    if(product==0x744c)return revision==0xc8 || revision==0xcc;
    if(product==0x747e)return revision==0xc8 || revision==0xff;
    if(product==0x7480)return revision==0xc0 || revision==0xc2 || revision==0xcf;
    if(product==0x7499)return revision==0xc0 || revision==0xc1;
    return NO;
}

static BOOL readPCIWord(io_registry_entry_t entry, CFStringRef key, uint32_t *result) {
    CFTypeRef value = IORegistryEntryCreateCFProperty(entry, key, kCFAllocatorDefault, 0);
    BOOL found = value && CFGetTypeID(value) == CFDataGetTypeID() &&
                 CFDataGetLength((CFDataRef)value) >= 4;
    if (found) {
        const UInt8 *bytes = CFDataGetBytePtr((CFDataRef)value);
        *result = (uint32_t)bytes[0] | ((uint32_t)bytes[1] << 8) |
                  ((uint32_t)bytes[2] << 16) | ((uint32_t)bytes[3] << 24);
    }
    if (value) CFRelease(value);
    return found;
}

BOOL HAORDNA3DeviceAllowed(id<MTLDevice> device) {
    Class native = objc_lookUpClass("RDNA4MTLDevice");
    if (!device || !native || object_getClass(device) != native || !device.registryID) return NO;
    CFMutableDictionaryRef matching = IORegistryEntryIDMatching(device.registryID);
    if (!matching) return NO;
    io_registry_entry_t entry = IOServiceGetMatchingService(kIOMainPortDefault, matching);
    if (!entry || !backendReady(entry)) { if(entry)IOObjectRelease(entry); return NO; }
    for (unsigned depth = 0; entry && depth < 32; ++depth) {
        if (IOObjectConformsTo(entry, "IOPCIDevice")) {
            uint32_t vendor = 0, product = 0, revision = 0;
            BOOL identified = readPCIWord(entry, CFSTR("vendor-id"), &vendor) &&
                              readPCIWord(entry, CFSTR("device-id"), &product) &&
                              readPCIWord(entry, CFSTR("revision-id"), &revision);
            IOObjectRelease(entry);
            return identified && vendor == 0x1002 && revision <= 0xff && supportedDesktop(product,revision);
        }
        io_registry_entry_t parent = IO_OBJECT_NULL;
        kern_return_t result = IORegistryEntryGetParentEntry(entry, kIOServicePlane, &parent);
        IOObjectRelease(entry);
        entry = result == KERN_SUCCESS ? parent : IO_OBJECT_NULL;
    }
    if (entry) IOObjectRelease(entry);
    return NO;
}
