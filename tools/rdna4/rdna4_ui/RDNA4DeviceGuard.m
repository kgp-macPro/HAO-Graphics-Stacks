#import "RDNA4DeviceGuard.h"
#import <IOKit/IOKitLib.h>
#import <objc/runtime.h>
#include <stdint.h>
#include <string.h>
#include <sys/sysctl.h>
#include <sys/utsname.h>

BOOL HAORDNA4BuildAllowed(void) {
    struct utsname host;
    char build[128] = {0};
    size_t size = sizeof(build) - 1;
    return !uname(&host) && !strcmp(host.release, "27.2.0") &&
           !sysctlbyname("kern.osversion", build, &size, NULL, 0) &&
           !strcmp(build, "26B131");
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

BOOL HAORDNA4DeviceAllowed(id<MTLDevice> device) {
    Class native = objc_lookUpClass("RDNA4MTLDevice");
    if (!device || !native || object_getClass(device) != native || !device.registryID) return NO;
    CFMutableDictionaryRef matching = IORegistryEntryIDMatching(device.registryID);
    if (!matching) return NO;
    io_registry_entry_t entry = IOServiceGetMatchingService(kIOMainPortDefault, matching);
    for (unsigned depth = 0; entry && depth < 32; ++depth) {
        if (IOObjectConformsTo(entry, "IOPCIDevice")) {
            uint32_t vendor = 0, product = 0, revision = 0;
            BOOL identified = readPCIWord(entry, CFSTR("vendor-id"), &vendor) &&
                              readPCIWord(entry, CFSTR("device-id"), &product) &&
                              readPCIWord(entry, CFSTR("revision-id"), &revision);
            IOObjectRelease(entry);
            return identified && vendor == 0x1002 && revision <= 0xff && revision != 0xc8 &&
                   (product == 0x7550 || product == 0x7551 || product == 0x7590);
        }
        io_registry_entry_t parent = IO_OBJECT_NULL;
        kern_return_t result = IORegistryEntryGetParentEntry(entry, kIOServicePlane, &parent);
        IOObjectRelease(entry);
        entry = result == KERN_SUCCESS ? parent : IO_OBJECT_NULL;
    }
    if (entry) IOObjectRelease(entry);
    return NO;
}
