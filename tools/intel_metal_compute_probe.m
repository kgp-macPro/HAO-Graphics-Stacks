// Read-only Metal compiler and compute readback probe for an exact GPU device.
#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

int main(int argc, const char *argv[]) {
    @autoreleasepool {
        if (argc != 2) {
            fprintf(stderr, "usage: intel-metal-compute-probe 'exact Metal device name'\n");
            for (id<MTLDevice> device in MTLCopyAllDevices()) {
                fprintf(stderr, "  %s registryID=0x%llx\n", device.name.UTF8String,
                        (unsigned long long)device.registryID);
            }
            return 2;
        }
        NSString *wanted = [NSString stringWithUTF8String:argv[1]];
        id<MTLDevice> device = nil;
        for (id<MTLDevice> candidate in MTLCopyAllDevices()) {
            if ([candidate.name isEqualToString:wanted]) {
                if (device) {
                    fprintf(stderr, "ambiguous Metal device name: %s\n", argv[1]);
                    return 2;
                }
                device = candidate;
            }
        }
        if (!device) {
            fprintf(stderr, "Metal device unavailable: %s\n", argv[1]);
            return 2;
        }
        static NSString *const source =
            @"#include <metal_stdlib>\n"
             "using namespace metal;\n"
             "kernel void fill(device uint *out [[buffer(0)]], "
             "uint i [[thread_position_in_grid]]) { out[i] = i * 17u + 3u; }\n";
        NSError *error = nil;
        id<MTLLibrary> library = [device newLibraryWithSource:source options:nil error:&error];
        if (!library) {
            fprintf(stderr, "Metal shader compilation failed: %s\n",
                    error.localizedDescription.UTF8String);
            return 1;
        }
        id<MTLFunction> function = [library newFunctionWithName:@"fill"];
        id<MTLComputePipelineState> pipeline =
            [device newComputePipelineStateWithFunction:function error:&error];
        if (!pipeline) {
            fprintf(stderr, "Metal compute pipeline failed: %s\n",
                    error.localizedDescription.UTF8String);
            return 1;
        }
        const NSUInteger count = 256;
        id<MTLBuffer> buffer = [device newBufferWithLength:count * sizeof(uint32_t)
                                                   options:MTLResourceStorageModeShared];
        id<MTLCommandQueue> queue = [device newCommandQueue];
        if (!buffer || !queue) {
            fprintf(stderr, "Metal buffer or command queue unavailable\n");
            return 1;
        }
        memset(buffer.contents, 0, buffer.length);
        id<MTLCommandBuffer> command = [queue commandBuffer];
        id<MTLComputeCommandEncoder> encoder = [command computeCommandEncoder];
        [encoder setComputePipelineState:pipeline];
        [encoder setBuffer:buffer offset:0 atIndex:0];
        [encoder dispatchThreads:MTLSizeMake(count, 1, 1)
          threadsPerThreadgroup:MTLSizeMake(MIN((NSUInteger)64, pipeline.maxTotalThreadsPerThreadgroup), 1, 1)];
        [encoder endEncoding];
        [command commit];
        [command waitUntilCompleted];
        if (command.status != MTLCommandBufferStatusCompleted) {
            fprintf(stderr, "Metal compute command failed: %s\n",
                    command.error.localizedDescription.UTF8String);
            return 1;
        }
        const uint32_t *results = buffer.contents;
        NSUInteger mismatches = 0;
        for (NSUInteger index = 0; index < count; ++index) {
            if (results[index] != (uint32_t)(index * 17 + 3)) ++mismatches;
        }
        printf("device=%s registryID=0x%llx count=%lu mismatches=%lu result=%s\n",
               device.name.UTF8String, (unsigned long long)device.registryID,
               (unsigned long)count, (unsigned long)mismatches,
               mismatches ? "FAIL" : "PASS");
        return mismatches ? 1 : 0;
    }
}
