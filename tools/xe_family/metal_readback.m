// HAO Xe hardware qualification: compile and render/compute readback with the generated exact target PCI guard.
#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#import "IntelPCIDeviceGuard.h"
static void require(BOOL ok,NSString *message){if(!ok){fprintf(stderr,"STOP: %s\n",message.UTF8String);exit(1);}}
int main(void){@autoreleasepool{
 id<MTLDevice> d=MTLCreateSystemDefaultDevice();
 require(d && HAOIntelDeviceAllowed(d),@"default Metal GPU must be the exact scoped Intel Xe-LP target device");
 NSError *error=nil;
 NSString *src=@"#include <metal_stdlib>\nusing namespace metal;\nkernel void k(device uint *o[[buffer(0)]],uint i[[thread_position_in_grid]]){o[i]=i^0x53a19u;}\nvertex float4 v(uint i[[vertex_id]]){float2 p[3]={float2(-1,-1),float2(3,-1),float2(-1,3)};return float4(p[i],0,1);}\nfragment float4 f(){return float4(1,0,0,1);}";
 id<MTLLibrary> lib=[d newLibraryWithSource:src options:nil error:&error];require(lib!=nil,error.localizedDescription);
 id<MTLComputePipelineState> cp=[d newComputePipelineStateWithFunction:[lib newFunctionWithName:@"k"] error:&error];require(cp!=nil,error.localizedDescription);
 id<MTLCommandQueue> q=[d newCommandQueue];require(q!=nil,@"command queue failed");
 id<MTLBuffer> b=[d newBufferWithLength:1024*sizeof(uint32_t) options:MTLResourceStorageModeShared];require(b!=nil,@"readback buffer failed");
 id<MTLCommandBuffer> cb=[q commandBuffer];id<MTLComputeCommandEncoder> ce=[cb computeCommandEncoder];
 [ce setComputePipelineState:cp];[ce setBuffer:b offset:0 atIndex:0];[ce dispatchThreads:MTLSizeMake(1024,1,1) threadsPerThreadgroup:MTLSizeMake(32,1,1)];[ce endEncoding];[cb commit];[cb waitUntilCompleted];
 require(cb.status==MTLCommandBufferStatusCompleted,cb.error.localizedDescription?:@"compute command failed");
 for(unsigned i=0;i<1024;i++)require(((uint32_t*)b.contents)[i]==(i^0x53a19),@"compute readback differs");
 MTLTextureDescriptor *td=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatRGBA8Unorm width:16 height:16 mipmapped:NO];td.usage=MTLTextureUsageRenderTarget;td.storageMode=MTLStorageModeShared;
 id<MTLTexture> tex=[d newTextureWithDescriptor:td];require(tex!=nil,@"render target failed");
 MTLRenderPipelineDescriptor *pd=[MTLRenderPipelineDescriptor new];pd.vertexFunction=[lib newFunctionWithName:@"v"];pd.fragmentFunction=[lib newFunctionWithName:@"f"];pd.colorAttachments[0].pixelFormat=td.pixelFormat;
 id<MTLRenderPipelineState> rp=[d newRenderPipelineStateWithDescriptor:pd error:&error];require(rp!=nil,error.localizedDescription);
 MTLRenderPassDescriptor *pass=[MTLRenderPassDescriptor renderPassDescriptor];pass.colorAttachments[0].texture=tex;pass.colorAttachments[0].loadAction=MTLLoadActionClear;pass.colorAttachments[0].storeAction=MTLStoreActionStore;
 cb=[q commandBuffer];id<MTLRenderCommandEncoder> re=[cb renderCommandEncoderWithDescriptor:pass];require(re!=nil,@"render encoder failed");[re setRenderPipelineState:rp];[re drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];[re endEncoding];[cb commit];[cb waitUntilCompleted];
 require(cb.status==MTLCommandBufferStatusCompleted,cb.error.localizedDescription?:@"render command failed");
 uint8_t pixels[16*16*4];[tex getBytes:pixels bytesPerRow:16*4 fromRegion:MTLRegionMake2D(0,0,16,16) mipmapLevel:0];
 for(unsigned i=0;i<16*16;i++)require(pixels[i*4]==255 && pixels[i*4+1]==0 && pixels[i*4+2]==0 && pixels[i*4+3]==255,@"render readback differs");
 printf("PASS: %s; runtime shader compile; compute1024/1024; render256/256\n",d.name.UTF8String);
 printf("This qualifies these readbacks only; benchmarks, display, HDR, sleep/wake and Full-Sync are separate tests.\n");
 return 0;
}}
