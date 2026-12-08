#import <Metal/Metal.h>

typedef struct {
    BOOL color;
    BOOL coverage;
    NSUInteger colorAttachment;
    NSUInteger colorSlot;
    NSUInteger coverageSlot;
} RBDestinationRead;

void RBTagPipeline(id<MTLRenderPipelineState> pipeline, RBDestinationRead read);
void RBTagFallbackPipeline(id<MTLRenderPipelineState> pipeline, id<MTLRenderPipelineState> fallback);
void RBEnableLiveFallback(void);
id<MTLRenderCommandEncoder> RBWrapRenderEncoder(id<MTLCommandBuffer> command,
    MTLRenderPassDescriptor *descriptor, id<MTLRenderCommandEncoder> encoder);
NSUInteger RBCompletedDestinationReads(void);
BOOL RBInstallConcreteEncoderHooks(Class encoderClass);
void RBAttachConcreteEncoder(id<MTLCommandBuffer> command, MTLRenderPassDescriptor *descriptor,
                             id<MTLRenderCommandEncoder> encoder);
