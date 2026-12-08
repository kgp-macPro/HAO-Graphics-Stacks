#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#import <mach-o/dyld.h>
#import <objc/runtime.h>
#import <os/log.h>
#include <limits.h>
#include <stdarg.h>
#include <string.h>

extern void agb_astc_install(Class device, Class heap, Class blit, void (*log)(const char *, ...));

static const char weatherPath[] = "/System/Applications/Weather.app/Contents/MacOS/Weather";

static void report(const char *format, ...) {
    char message[512];
    va_list args;
    va_start(args, format);
    vsnprintf(message, sizeof(message), format, args);
    va_end(args);
    os_log_with_type(OS_LOG_DEFAULT, OS_LOG_TYPE_ERROR, "HAO Weather ASTC: %{public}s", message);
}

__attribute__((visibility("default"))) BOOL HAOInstallWeatherASTC(void) {
    static dispatch_once_t once;
    static BOOL installed;
    dispatch_once(&once, ^{
        id<MTLDevice> device = MTLCreateSystemDefaultDevice();
        if (![device.name isEqualToString:@"AMD Radeon VII"]) return;
        id<MTLCommandQueue> queue = [device newCommandQueue];
        id<MTLCommandBuffer> buffer = [queue commandBuffer];
        id<MTLBlitCommandEncoder> blit = [buffer blitCommandEncoder];
        if (!queue || !buffer || !blit) return;
        Class blitClass = object_getClass(blit);
        [blit endEncoding];
        agb_astc_install(object_getClass(device), Nil, blitClass, report);
        installed = YES;
        os_log_with_type(OS_LOG_DEFAULT, OS_LOG_TYPE_DEFAULT,
                         "HAO Weather ASTC adapter installed on %{public}@", device.name);
    });
    return installed;
}

__attribute__((constructor)) static void loadWeatherFix(void) {
    if (strcmp(getprogname(), "Weather")) return;
    char executable[PATH_MAX], resolved[PATH_MAX];
    uint32_t capacity = sizeof(executable);
    if (_NSGetExecutablePath(executable, &capacity) || !realpath(executable, resolved) ||
        strcmp(resolved, weatherPath)) return;
    @autoreleasepool { HAOInstallWeatherASTC(); }
}
