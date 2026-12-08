#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#import <dlfcn.h>
#import <mach-o/dyld.h>
#import <objc/runtime.h>
#import <os/log.h>
#include <limits.h>
#include <pthread.h>
#include <stdatomic.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#import "RenderBoxSpecialization.inc"

static const char *const targetPaths[] = {
    "/System/Library/CoreServices/iconservicesagent",
    "/System/Library/CoreServices/ControlCenter.app/Contents/MacOS/ControlCenter",
    "/System/Library/CoreServices/MenuBarAgent.app/Contents/MacOS/MenuBarAgent",
};

__attribute__((visibility("default"))) BOOL HAOInstallStatusRenderBox(void) {
    static dispatch_once_t once;
    static BOOL installed;
    dispatch_once(&once, ^{
        id<MTLDevice> device = MTLCreateSystemDefaultDevice();
        if (![device.name isEqualToString:@"AMD Radeon VII"]) return;
        rbLiveProfile = YES;
        RBEnableLiveFallback();
        installed = installRenderBoxSpecialization(device);
        os_log_with_type(OS_LOG_DEFAULT, installed ? OS_LOG_TYPE_DEFAULT : OS_LOG_TYPE_ERROR,
                         "HAO X299 status RenderBox installed=%{public}d device=%{public}@",
                         installed, device.name);
    });
    return installed;
}

__attribute__((visibility("default"))) NSUInteger HAOStatusDestinationReads(void) {
    return RBCompletedDestinationReads();
}

/* Preserve the entry points of the installed RenderBox helper. */
__attribute__((visibility("default"))) BOOL HAOInstallRenderBoxTest(void) {
    return HAOInstallStatusRenderBox();
}

__attribute__((visibility("default"))) NSUInteger HAOTestDestinationReads(void) {
    return HAOStatusDestinationReads();
}

static void *activateForGeneralHost(void *unused) {
    (void)unused;
    for (unsigned attempt = 0; attempt < 60; ++attempt) {
        @autoreleasepool {
            id<MTLDevice> device = MTLCreateSystemDefaultDevice();
            if ([device.name isEqualToString:@"AMD Radeon VII"]) {
                BOOL installed = HAOInstallStatusRenderBox();
                os_log_with_type(OS_LOG_DEFAULT,
                                 installed ? OS_LOG_TYPE_DEFAULT : OS_LOG_TYPE_ERROR,
                                 "HAO X299 global RenderBox activation=%{public}d process=%{public}s",
                                 installed, getprogname());
                return NULL;
            }
        }
        sleep(1);
    }
    os_log_error(OS_LOG_DEFAULT,
                 "HAO X299 global RenderBox: Radeon VII unavailable after 60s process=%{public}s",
                 getprogname());
    return NULL;
}

__attribute__((constructor)) static void activateForStatusHosts(void) {
    const char *name = getprogname();
    if (name && !strcmp(name, "WindowServer")) return;
    char executable[PATH_MAX], resolved[PATH_MAX];
    uint32_t capacity = sizeof(executable);
    if (_NSGetExecutablePath(executable, &capacity) || !realpath(executable, resolved)) return;
    if (!strcmp(resolved, "/System/Applications/Maps.app/Contents/MacOS/Maps")) {
        os_log_with_type(OS_LOG_DEFAULT, OS_LOG_TYPE_DEFAULT,
                         "HAO X299 global RenderBox skipped process=Maps");
        return;
    }
    for (size_t i = 0; i < sizeof(targetPaths)/sizeof(targetPaths[0]); ++i) {
        if (!strcmp(resolved, targetPaths[i])) {
            @autoreleasepool { HAOInstallStatusRenderBox(); }
            return;
        }
    }
    pthread_t worker;
    if (pthread_create(&worker, NULL, activateForGeneralHost, NULL) == 0)
        pthread_detach(worker);
}
