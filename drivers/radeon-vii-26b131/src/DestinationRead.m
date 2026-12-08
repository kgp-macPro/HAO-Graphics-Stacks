#import "DestinationRead.h"
#import <Foundation/Foundation.h>
#import <objc/runtime.h>
#import <stdatomic.h>
#import <os/log.h>

static char pipelineKey, fallbackKey, replayKey;
static _Atomic NSUInteger completedReads;
static _Thread_local BOOL reopening, replayDispatch;
static BOOL liveFallback;
static _Atomic NSUInteger loggedFallbacks;

void RBEnableLiveFallback(void) { liveFallback=YES; }

void RBTagFallbackPipeline(id<MTLRenderPipelineState> pipeline, id<MTLRenderPipelineState> fallback) {
    if(pipeline && fallback) objc_setAssociatedObject(pipeline,&fallbackKey,fallback,OBJC_ASSOCIATION_RETAIN_NONATOMIC);
}

void RBTagPipeline(id<MTLRenderPipelineState> pipeline, RBDestinationRead read) {
    if (pipeline && (read.color || read.coverage))
        objc_setAssociatedObject(pipeline,&pipelineKey,[NSValue valueWithBytes:&read objCType:@encode(RBDestinationRead)],
                                 OBJC_ASSOCIATION_RETAIN_NONATOMIC);
}

NSUInteger RBCompletedDestinationReads(void) { return atomic_load(&completedReads); }

@interface HAOStatusRenderReplay : NSProxy
@property (nonatomic, strong) id<MTLCommandBuffer> command;
@property (nonatomic, strong) MTLRenderPassDescriptor *pass;
@property (nonatomic, strong) id<MTLRenderCommandEncoder> encoder;
@property (nonatomic, strong) NSMutableArray<NSInvocation *> *replay;
@property (nonatomic, strong) NSMutableArray<NSData *> *byteArguments;
@property (nonatomic, strong) NSString *unsupported;
@property RBDestinationRead read;
@property (nonatomic, strong) id<MTLRenderPipelineState> pipeline;
@property BOOL submitted;
@end

static void unsupported(NSString *reason) {
    fprintf(stderr,"RB_DESTINATION unsupported: %s\n",reason.UTF8String);
    fflush(stderr);
    _Exit(76);
}

static BOOL preservable(id<MTLTexture> texture) {
    return !texture || (texture.sampleCount == 1 && texture.storageMode != MTLStorageModeMemoryless &&
                        !texture.framebufferOnly);
}

static BOOL copyable(MTLRenderPassAttachmentDescriptor *attachment) {
    id<MTLTexture> source=attachment.texture;
    return source && source.textureType==MTLTextureType2D && preservable(source) &&
           !attachment.level && !attachment.slice && !attachment.depthPlane;
}

static id<MTLTexture> allocateCopy(id<MTLCommandBuffer> command, MTLRenderPassAttachmentDescriptor *attachment) {
    id<MTLTexture> source = attachment.texture;
    MTLTextureDescriptor *desc = [MTLTextureDescriptor texture2DDescriptorWithPixelFormat:source.pixelFormat
        width:source.width height:source.height mipmapped:NO];
    desc.storageMode = MTLStorageModePrivate;
    desc.usage = MTLTextureUsageShaderRead;
    return [command.device newTextureWithDescriptor:desc];
}

static void copyAttachment(id<MTLBlitCommandEncoder> blit, id<MTLTexture> source, id<MTLTexture> copy) {
    if(!copy) return;
    MTLOrigin origin = MTLOriginMake(0,0,0);
    [blit copyFromTexture:source sourceSlice:0 sourceLevel:0 sourceOrigin:origin
               sourceSize:MTLSizeMake(source.width,source.height,1) toTexture:copy destinationSlice:0
         destinationLevel:0 destinationOrigin:origin];
}

@implementation HAOStatusRenderReplay

- (NSString *)splitBlocker {
    if(self.unsupported) return self.unsupported;
    if(self.pass.visibilityResultBuffer) return @"visibility results on a split render pass";
    for (NSUInteger i=0;i<8;i++) {
        MTLRenderPassColorAttachmentDescriptor *a = self.pass.colorAttachments[i];
        if (!preservable(a.texture) || a.resolveTexture) return @"color attachment cannot survive a split";
    }
    if (!preservable(self.pass.depthAttachment.texture) || !preservable(self.pass.stencilAttachment.texture) ||
        self.pass.depthAttachment.resolveTexture || self.pass.stencilAttachment.resolveTexture)
        return @"depth or stencil cannot survive a split";
    RBDestinationRead read=self.read;
    if ((read.color && !copyable(self.pass.colorAttachments[read.colorAttachment])) ||
        (read.coverage && !copyable(self.pass.colorAttachments[1]))) return @"sampled render attachment cannot be copied";
    if (!self.submitted &&
        ((read.color && self.pass.colorAttachments[read.colorAttachment].loadAction==MTLLoadActionDontCare) ||
         (read.coverage && self.pass.colorAttachments[1].loadAction==MTLLoadActionDontCare)))
        return @"first destination read has unspecified attachment contents";
    return nil;
}

- (void)drawFallback:(NSInvocation *)call reason:(NSString *)reason {
    if(!liveFallback) unsupported(reason);
    id<MTLRenderPipelineState> native=objc_getAssociatedObject(self.pipeline,&fallbackKey);
    if(atomic_fetch_add(&loggedFallbacks,1)<8)
        os_log_error(OS_LOG_DEFAULT,"HAO RenderBox test kept native draw: %{public}@",reason);
    if(!native || !self.encoder) return;
    [self.encoder setRenderPipelineState:native];
    [call invokeWithTarget:self.encoder];
    [self.encoder setRenderPipelineState:self.pipeline];
    self.submitted=YES;
}

- (BOOL)splitForDestinationRead {
    RBDestinationRead read=self.read;
    id<MTLTexture> color=read.color?allocateCopy(self.command,self.pass.colorAttachments[read.colorAttachment]):nil;
    id<MTLTexture> coverage=read.coverage?allocateCopy(self.command,self.pass.colorAttachments[1]):nil;
    if((read.color&&!color)||(read.coverage&&!coverage)) return NO;
    for(NSUInteger i=0;i<8;i++) if(self.pass.colorAttachments[i].texture)
        [self.encoder setColorStoreAction:MTLStoreActionStore atIndex:i];
    if (self.pass.depthAttachment.texture) [self.encoder setDepthStoreAction:MTLStoreActionStore];
    if (self.pass.stencilAttachment.texture) [self.encoder setStencilStoreAction:MTLStoreActionStore];
    [self.encoder endEncoding];

    id<MTLBlitCommandEncoder> blit = [self.command blitCommandEncoder];
    if (!blit) {
        self.encoder=nil;
        self.unsupported=@"no blit encoder after storing the target";
        return NO;
    }
    copyAttachment(blit,self.pass.colorAttachments[read.colorAttachment].texture,color);
    copyAttachment(blit,self.pass.colorAttachments[1].texture,coverage);
    [blit endEncoding];

    MTLRenderPassDescriptor *next = [self.pass copy];
    for (NSUInteger i=0;i<8;i++) if (next.colorAttachments[i].texture) next.colorAttachments[i].loadAction = MTLLoadActionLoad;
    if (next.depthAttachment.texture) next.depthAttachment.loadAction = MTLLoadActionLoad;
    if (next.stencilAttachment.texture) next.stencilAttachment.loadAction = MTLLoadActionLoad;
    reopening=YES;
    self.encoder = [self.command renderCommandEncoderWithDescriptor:next];
    reopening=NO;
    if (!self.encoder) return NO;
    for (NSInvocation *call in self.replay) [call invokeWithTarget:self.encoder];
    if (color) [self.encoder setFragmentTexture:color atIndex:read.colorSlot];
    if (coverage) [self.encoder setFragmentTexture:coverage atIndex:read.coverageSlot];
    atomic_fetch_add(&completedReads,1);
    return YES;
}

- (void)recordState:(NSInvocation *)call {
    SEL sel=call.selector;
    BOOL bytes = sel == @selector(setVertexBytes:length:atIndex:) || sel == @selector(setFragmentBytes:length:atIndex:);
    if (bytes) {
        const void *pointer;
        NSUInteger length;
        [call getArgument:&pointer atIndex:2];
        [call getArgument:&length atIndex:3];
        if ((length && !pointer) || length > 65536) { self.unsupported=@"inline bytes cannot be replayed"; return; }
        NSData *copy = [NSData dataWithBytes:pointer length:length];
        [self.byteArguments addObject:copy];
        pointer = copy.bytes;
        [call setArgument:&pointer atIndex:2];
    } else {
        for (NSUInteger i=2;i<call.methodSignature.numberOfArguments;i++) {
            const char *type=[call.methodSignature getArgumentTypeAtIndex:i];
            while (*type && strchr("rnNoORV",*type)) type++;
            if (*type == '^') {
                self.unsupported=[NSString stringWithFormat:@"encoder state with borrowed pointer: %@",NSStringFromSelector(sel)];
                return;
            }
        }
    }
    if (self.replay.count >= 4096) { self.unsupported=@"encoder state journal limit"; return; }
    [call retainArguments];
    [self.replay addObject:call];
}

- (BOOL)replayVerifiedRing:(NSInvocation *)call {
    NSUInteger primitive=0,count=0,offset=0,instances=1;
    MTLIndexType type=MTLIndexTypeUInt16;
    id<MTLBuffer> __unsafe_unretained indices=nil;
    [call getArgument:&primitive atIndex:2];
    [call getArgument:&count atIndex:3];
    [call getArgument:&type atIndex:4];
    [call getArgument:&indices atIndex:5];
    [call getArgument:&offset atIndex:6];
    if(call.methodSignature.numberOfArguments>7)[call getArgument:&instances atIndex:7];
    const uint16_t ring[]={4,0,5,1,6,2,7,3,4,0};
    if(primitive!=MTLPrimitiveTypeTriangleStrip || count!=sizeof(ring)/sizeof(*ring) ||
       type!=MTLIndexTypeUInt16 || instances!=1 || !indices ||
       indices.storageMode!=MTLStorageModeShared || offset>indices.length ||
       sizeof(ring)>indices.length-offset || !indices.contents ||
       memcmp((const uint8_t *)indices.contents+offset,ring,sizeof(ring))) return NO;

    uint16_t ordered[8][3];
    for(NSUInteger i=0;i<8;i++){
        // Preserve the strip's alternating winding and original vertex IDs.
        ordered[i][0]=ring[i+(i&1)];
        ordered[i][1]=ring[i+((i&1)^1)];
        ordered[i][2]=ring[i+2];
    }
    if(!self.command.retainedReferences) return NO;
    __attribute__((objc_precise_lifetime)) id<MTLBuffer> buffer=
        [self.command.device newBufferWithBytes:ordered length:sizeof(ordered) options:MTLResourceStorageModeShared];
    if(!buffer) return NO;
    const NSUInteger corners=3;
    id<MTLBuffer> __unsafe_unretained argument=buffer;
    [call setArgument:(void *)&corners atIndex:3];
    [call setArgument:&argument atIndex:5];
    for(NSUInteger i=0;i<8;i++){
        NSUInteger triangleOffset=i*sizeof(ordered[0]);
        [call setArgument:&triangleOffset atIndex:6];
        if([self splitForDestinationRead]) [call invokeWithTarget:self.encoder];
        else [self drawFallback:call reason:@"cannot read destination for ordered triangle"];
    }
    self.submitted=YES;
    fprintf(stderr,"RB_ORDERED_RING triangles=8 color=%d coverage=%d\n",self.read.color,self.read.coverage);
    return YES;
}

- (NSMethodSignature *)methodSignatureForSelector:(SEL)sel {
    return [(NSObject *)self.encoder methodSignatureForSelector:sel];
}

- (BOOL)respondsToSelector:(SEL)sel { return [self.encoder respondsToSelector:sel]; }

- (void)forwardInvocation:(NSInvocation *)call {
    SEL sel=call.selector;
    NSString *name=NSStringFromSelector(sel);
    if (sel == @selector(setRenderPipelineState:)) {
        id __unsafe_unretained pipeline = nil;
        [call getArgument:&pipeline atIndex:2];
        self.pipeline=pipeline;
        RBDestinationRead read={0};
        [objc_getAssociatedObject(pipeline,&pipelineKey) getValue:&read size:sizeof(read)];
        self.read=read;
    }
    if ([name hasPrefix:@"draw"] && (self.read.color || self.read.coverage)) {
        NSString *reason=[self splitBlocker];
        if(reason) { [self drawFallback:call reason:reason]; return; }
        // One primitive group must not depend on fragments written by other primitives in that same draw.
        if (sel == @selector(drawIndexedPrimitives:indexCount:indexType:indexBuffer:indexBufferOffset:instanceCount:) ||
            sel == @selector(drawIndexedPrimitives:indexCount:indexType:indexBuffer:indexBufferOffset:) ||
            sel == @selector(drawIndexedPrimitives:indexCount:indexType:indexBuffer:indexBufferOffset:instanceCount:baseVertex:baseInstance:)) {
            NSUInteger primitive=0,indexCount=0,instances=1;
            [call getArgument:&primitive atIndex:2];
            [call getArgument:&indexCount atIndex:3];
            if (call.methodSignature.numberOfArguments > 7) [call getArgument:&instances atIndex:7];
            if (primitive != MTLPrimitiveTypeTriangleStrip || indexCount < 3 || indexCount > 4 || instances != 1) {
                if (!getenv("HAO_RB_DIAGNOSTIC_BATCH_SNAPSHOT") && [self replayVerifiedRing:call]) return;
                MTLIndexType type=0;
                NSUInteger offset=0,base=0;
                NSInteger vertex=0;
                id<MTLBuffer> __unsafe_unretained buffer=nil;
                [call getArgument:&type atIndex:4];
                [call getArgument:&buffer atIndex:5];
                [call getArgument:&offset atIndex:6];
                if (call.methodSignature.numberOfArguments>9) {
                    [call getArgument:&vertex atIndex:8];
                    [call getArgument:&base atIndex:9];
                }
                fprintf(stderr,"RB_DRAW selector=%s primitive=%lu indexes=%lu indexType=%lu offset=%lu instances=%lu baseVertex=%ld baseInstance=%lu storage=%lu len=%lu color=%d coverage=%d\n",
                        name.UTF8String,primitive,indexCount,type,offset,instances,vertex,base,buffer.storageMode,buffer.length,self.read.color,self.read.coverage);
                NSUInteger step=type==MTLIndexTypeUInt16?2:4;
                if (offset<=buffer.length && indexCount<512 && indexCount*step<=buffer.length-offset &&
                    buffer.storageMode!=MTLStorageModePrivate && buffer.contents) {
                    const uint8_t *bytes=(const uint8_t *)buffer.contents+offset;
                    fprintf(stderr,"RB_INDICES");
                    for(NSUInteger i=0;i<indexCount;i++){
                        uint32_t value=0;
                        memcpy(&value,bytes+i*step,step);
                        fprintf(stderr," %x",value);
                    }
                    fputc('\n',stderr);
                }
                if (liveFallback || !getenv("HAO_RB_DIAGNOSTIC_BATCH_SNAPSHOT") ||
                    primitive != MTLPrimitiveTypeTriangleStrip || indexCount < 3 || !instances) {
                    [self drawFallback:call reason:@"unverified destination-reading indexed draw"];
                    return;
                }
                fprintf(stderr,"RB_APPROXIMATE one snapshot for %lu indices and %lu instances\n",indexCount,instances);
            }
        } else if (sel == @selector(drawPrimitives:vertexStart:vertexCount:)) {
            NSUInteger primitive=0,count=0;
            [call getArgument:&primitive atIndex:2];
            [call getArgument:&count atIndex:4];
            if (primitive != MTLPrimitiveTypeTriangle || count != 3) {
                [self drawFallback:call reason:@"unverified destination-reading primitive draw"];
                return;
            }
        } else { [self drawFallback:call reason:[@"unsupported destination-reading draw: " stringByAppendingString:name]]; return; }
        if(![self splitForDestinationRead]) { [self drawFallback:call reason:@"could not split destination-reading draw"]; return; }
    }
    if ([name hasPrefix:@"set"] || [name hasPrefix:@"use"]) {
        if ([name containsString:@"StoreAction"] || sel == @selector(setVisibilityResultMode:offset:))
            self.unsupported=[@"explicit store/visibility state: " stringByAppendingString:name];
        [self recordState:call];
    }
    if ([name hasPrefix:@"draw"]) self.submitted=YES;
    if ([name hasPrefix:@"pushDebugGroup"] || [name hasPrefix:@"popDebugGroup"] ||
        [name hasPrefix:@"waitForFence"] || [name hasPrefix:@"updateFence"])
        self.unsupported=[@"encoder synchronization or debug scope: " stringByAppendingString:name];
    if(self.encoder) [call invokeWithTarget:self.encoder];
    if (sel == @selector(endEncoding)) {
        [self.replay removeAllObjects];
        [self.byteArguments removeAllObjects];
        self.command=nil;
        self.encoder=nil;
    }
}

@end

id<MTLRenderCommandEncoder> RBWrapRenderEncoder(id<MTLCommandBuffer> command,
    MTLRenderPassDescriptor *descriptor, id<MTLRenderCommandEncoder> encoder) {
    if (!encoder || reopening) return encoder;
    HAOStatusRenderReplay *proxy=[HAOStatusRenderReplay alloc];
    proxy.command=command;
    proxy.pass=[descriptor copy];
    proxy.encoder=encoder;
    proxy.replay=[NSMutableArray array];
    proxy.byteArguments=[NSMutableArray array];
    return (id<MTLRenderCommandEncoder>)proxy;
}

void RBAttachConcreteEncoder(id<MTLCommandBuffer> command, MTLRenderPassDescriptor *descriptor,
                             id<MTLRenderCommandEncoder> encoder) {
    if (encoder && !reopening) {
        id state=RBWrapRenderEncoder(command,descriptor,encoder);
        objc_setAssociatedObject(encoder,&replayKey,state,OBJC_ASSOCIATION_RETAIN_NONATOMIC);
    }
}

static NSInvocation *replayCall(id sender, SEL sel) {
    NSInvocation *call=[NSInvocation invocationWithMethodSignature:[sender methodSignatureForSelector:sel]];
    call.selector=sel;
    return call;
}

static HAOStatusRenderReplay *replayFor(id sender) {
    return replayDispatch ? nil : objc_getAssociatedObject(sender,&replayKey);
}

// RenderBox calls some driver IMPs directly. Keep the real encoder as the receiver
// and forward these concrete entry points instead of returning an NSProxy to it.
#define PARAMS(...) __VA_ARGS__
#define RB_HOOK(methodSelector,parameters,arguments,record) do { \
    SEL sel=methodSelector; \
    Method m=class_getInstanceMethod(cls,sel); \
    if (!m) return NO; \
    void (*old)(id,SEL parameters)=(void *)method_getImplementation(m); \
    class_replaceMethod(cls,sel,imp_implementationWithBlock(^(id sender parameters) { \
        HAOStatusRenderReplay *journalState=replayFor(sender); \
        if (!journalState) { old(sender,sel arguments); return; } \
        replayDispatch=YES; \
        NSInvocation *call=replayCall(sender,sel); \
        record \
        [journalState forwardInvocation:call]; \
        if (sel == @selector(endEncoding)) objc_setAssociatedObject(sender,&replayKey,nil,OBJC_ASSOCIATION_RETAIN_NONATOMIC); \
        replayDispatch=NO; \
    }),method_getTypeEncoding(m)); \
} while (0)
#define ARG(v,i) [call setArgument:&v atIndex:(i)+2];

BOOL RBInstallConcreteEncoderHooks(Class cls) {
    if (!cls) return NO;
    RB_HOOK(@selector(endEncoding), , , );
    RB_HOOK(@selector(setRenderPipelineState:), PARAMS(,id state),PARAMS(,state),ARG(state,0));
    RB_HOOK(@selector(setDepthStencilState:),PARAMS(,id state),PARAMS(,state),ARG(state,0));
    RB_HOOK(@selector(setStencilReferenceValue:),PARAMS(,uint32_t value),PARAMS(,value),ARG(value,0));
    RB_HOOK(@selector(setStencilFrontReferenceValue:backReferenceValue:),PARAMS(,uint32_t f,uint32_t b),PARAMS(,f,b),ARG(f,0) ARG(b,1));
    RB_HOOK(@selector(setScissorRect:),PARAMS(,MTLScissorRect rect),PARAMS(,rect),ARG(rect,0));
    RB_HOOK(@selector(setViewport:),PARAMS(,MTLViewport viewport),PARAMS(,viewport),ARG(viewport,0));
    RB_HOOK(@selector(setFrontFacingWinding:),PARAMS(,MTLWinding value),PARAMS(,value),ARG(value,0));
    RB_HOOK(@selector(setCullMode:),PARAMS(,MTLCullMode value),PARAMS(,value),ARG(value,0));
    RB_HOOK(@selector(setFragmentTexture:atIndex:),PARAMS(,id texture,NSUInteger slot),PARAMS(,texture,slot),ARG(texture,0) ARG(slot,1));
    RB_HOOK(@selector(setFragmentSamplerState:atIndex:),PARAMS(,id sampler,NSUInteger slot),PARAMS(,sampler,slot),ARG(sampler,0) ARG(slot,1));
    RB_HOOK(@selector(setFragmentVisibleFunctionTable:atBufferIndex:),PARAMS(,id table,NSUInteger slot),PARAMS(,table,slot),ARG(table,0) ARG(slot,1));
    RB_HOOK(@selector(setFragmentBytes:length:atIndex:),PARAMS(,const void *bytes,NSUInteger len,NSUInteger slot),PARAMS(,bytes,len,slot),ARG(bytes,0) ARG(len,1) ARG(slot,2));
    RB_HOOK(@selector(setVertexBytes:length:atIndex:),PARAMS(,const void *bytes,NSUInteger len,NSUInteger slot),PARAMS(,bytes,len,slot),ARG(bytes,0) ARG(len,1) ARG(slot,2));
    RB_HOOK(@selector(setFragmentBuffer:offset:atIndex:),PARAMS(,id buf,NSUInteger offset,NSUInteger slot),PARAMS(,buf,offset,slot),ARG(buf,0) ARG(offset,1) ARG(slot,2));
    RB_HOOK(@selector(setVertexBuffer:offset:atIndex:),PARAMS(,id buf,NSUInteger offset,NSUInteger slot),PARAMS(,buf,offset,slot),ARG(buf,0) ARG(offset,1) ARG(slot,2));
    RB_HOOK(@selector(setFragmentBufferOffset:atIndex:),PARAMS(,NSUInteger offset,NSUInteger slot),PARAMS(,offset,slot),ARG(offset,0) ARG(slot,1));
    RB_HOOK(@selector(setVertexBufferOffset:atIndex:),PARAMS(,NSUInteger offset,NSUInteger slot),PARAMS(,offset,slot),ARG(offset,0) ARG(slot,1));
    RB_HOOK(@selector(drawPrimitives:vertexStart:vertexCount:),PARAMS(,MTLPrimitiveType type,NSUInteger start,NSUInteger count),PARAMS(,type,start,count),ARG(type,0) ARG(start,1) ARG(count,2));
    RB_HOOK(@selector(drawIndexedPrimitives:indexCount:indexType:indexBuffer:indexBufferOffset:),PARAMS(,MTLPrimitiveType type,NSUInteger count,MTLIndexType indexType,id buffer,NSUInteger offset),PARAMS(,type,count,indexType,buffer,offset),ARG(type,0) ARG(count,1) ARG(indexType,2) ARG(buffer,3) ARG(offset,4));
    RB_HOOK(@selector(drawIndexedPrimitives:indexCount:indexType:indexBuffer:indexBufferOffset:instanceCount:),PARAMS(,MTLPrimitiveType type,NSUInteger count,MTLIndexType indexType,id buffer,NSUInteger offset,NSUInteger instances),PARAMS(,type,count,indexType,buffer,offset,instances),ARG(type,0) ARG(count,1) ARG(indexType,2) ARG(buffer,3) ARG(offset,4) ARG(instances,5));
    RB_HOOK(@selector(drawIndexedPrimitives:indexCount:indexType:indexBuffer:indexBufferOffset:instanceCount:baseVertex:baseInstance:),PARAMS(,MTLPrimitiveType type,NSUInteger count,MTLIndexType indexType,id buffer,NSUInteger offset,NSUInteger instances,NSInteger vertex,NSUInteger base),PARAMS(,type,count,indexType,buffer,offset,instances,vertex,base),ARG(type,0) ARG(count,1) ARG(indexType,2) ARG(buffer,3) ARG(offset,4) ARG(instances,5) ARG(vertex,6) ARG(base,7));
    return YES;
}

#undef ARG
#undef RB_HOOK
#undef PARAMS
