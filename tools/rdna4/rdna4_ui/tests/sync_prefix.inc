#include <Block.h>
#include <time.h>
static unsigned fixtureFactories,fixtureDraws,fixturePipelineBuilds,fixtureFlagWrites;
static uint32_t fixtureSurfaceSerial=1;
static IOSurfaceID FixtureSurfaceID(IOSurfaceRef surface){return (IOSurfaceID)[[(__bridge NSDictionary *)surface objectForKey:@"id"] unsignedIntValue];}
static CFTypeRef FixtureSurfaceValue(IOSurfaceRef surface,CFStringRef key){
    id value=[(__bridge NSDictionary *)surface objectForKey:(__bridge NSString *)key];
    return value?CFRetain((__bridge CFTypeRef)value):NULL;
}
@class RDNA4MTLDevice,RDNA4MTLCommandQueue,RDNA4MTLCommandBuffer;
@interface RDNA4MTLBuffer : NSObject
@property NSUInteger length;
@property MTLStorageMode storageMode;
@property unsigned notifications;
@property NSRange lastRange;
- (void)didModifyRange:(NSRange)range;
@end
@implementation RDNA4MTLBuffer
- (void)didModifyRange:(NSRange)range{assert(range.location<=self.length&&range.length<=self.length-range.location);++_notifications;_lastRange=range;}
@end
@interface FixtureTexture : NSObject
@property NSUInteger width,height;
@property MTLPixelFormat pixelFormat;
@property MTLTextureUsage usage;
@property(nonatomic,retain) NSDictionary *surface;
@property NSUInteger protectionOptions;
- (IOSurfaceRef)iosurface;
- (MTLTextureType)textureType;
@end
@implementation FixtureTexture
- (IOSurfaceRef)iosurface{return (__bridge IOSurfaceRef)_surface;}
- (MTLTextureType)textureType{return MTLTextureType2D;}
- (MTLStorageMode)storageMode{return MTLStorageModeShared;}
- (BOOL)isFramebufferOnly{return NO;}
@end
@interface FixtureFunction : NSObject
@property(nonatomic,copy) NSString *name;
@end
@implementation FixtureFunction
- (MTLFunctionType)functionType{return [_name isEqualToString:@"rs_vs"]?MTLFunctionTypeVertex:MTLFunctionTypeFragment;}
@end
@interface FixtureLibrary : NSObject
- (id)newFunctionWithName:(NSString *)name;
@end
@implementation FixtureLibrary
- (id)newFunctionWithName:(NSString *)name{FixtureFunction *f=[FixtureFunction new];f.name=name;return f;}
@end
@interface RDNA4MTLRenderEncoder : NSObject
- (void)setFragmentBuffer:(id)b offset:(NSUInteger)off atIndex:(NSUInteger)index;
- (void)setVertexBuffer:(id)b offset:(NSUInteger)off atIndex:(NSUInteger)index;
- (void)setRenderPipelineState:(id)p;
- (void)setFragmentTexture:(id)t atIndex:(NSUInteger)index;
- (void)drawPrimitives:(MTLPrimitiveType)type vertexStart:(NSUInteger)start vertexCount:(NSUInteger)count;
- (void)endEncoding;
@end
@implementation RDNA4MTLRenderEncoder
- (void)setFragmentBuffer:(id)b offset:(NSUInteger)off atIndex:(NSUInteger)index{(void)b;(void)off;(void)index;}
- (void)setVertexBuffer:(id)b offset:(NSUInteger)off atIndex:(NSUInteger)index{(void)b;(void)off;(void)index;}
- (void)setRenderPipelineState:(id)p{assert(p);}
- (void)setFragmentTexture:(id)t atIndex:(NSUInteger)index{assert(t);(void)index;}
- (void)drawPrimitives:(MTLPrimitiveType)type vertexStart:(NSUInteger)start vertexCount:(NSUInteger)count{assert(type==MTLPrimitiveTypeTriangle&&start==0&&count==3);++fixtureDraws;}
- (void)endEncoding{}
@end
@interface RDNA4MTLComputeEncoder : NSObject
- (void)setBuffer:(id)b offset:(NSUInteger)off atIndex:(NSUInteger)index;
- (void)endEncoding;
@end
@implementation RDNA4MTLComputeEncoder
- (void)setBuffer:(id)b offset:(NSUInteger)off atIndex:(NSUInteger)index{(void)b;(void)off;(void)index;}
- (void)endEncoding{}
@end
@interface RDNA4MTLCommandBuffer : NSObject
@property(nonatomic,assign) id device,commandQueue;
@property MTLCommandBufferStatus status;
@property unsigned delayUS;
@property NSUInteger protectionOptions;
@property(nonatomic,retain) NSMutableArray *completed,*scheduled;
- (void)addCompletedHandler:(MTLCommandBufferHandler)block;
- (void)addScheduledHandler:(MTLCommandBufferHandler)block;
- (void)commit;
- (void)waitUntilCompleted;
- (id)renderCommandEncoderWithDescriptor:(id)pass;
- (id)computeCommandEncoder;
- (id)computeCommandEncoderWithDispatchType:(MTLDispatchType)type;
- (id)blitCommandEncoder;
@end
@implementation RDNA4MTLCommandBuffer
- (instancetype)init{self=[super init];if(self){_completed=[NSMutableArray new];_scheduled=[NSMutableArray new];}return self;}
- (void)addCompletedHandler:(MTLCommandBufferHandler)block{if(block){id b=Block_copy(block);[_completed addObject:b];Block_release(b);}}
- (void)addScheduledHandler:(MTLCommandBufferHandler)block{if(block){id b=Block_copy(block);[_scheduled addObject:b];Block_release(b);}}
- (void)finish{self.status=MTLCommandBufferStatusScheduled;for(id b in _scheduled)((MTLCommandBufferHandler)b)((id)self);self.status=MTLCommandBufferStatusCompleted;for(id b in _completed)((MTLCommandBufferHandler)b)((id)self);}
- (void)commit{
    self.status=MTLCommandBufferStatusCommitted;
    if(_delayUS){[self retain];unsigned delay=_delayUS;dispatch_async(dispatch_get_global_queue(0,0),^{usleep(delay);[self finish];[self release];});}
    else [self finish];
}
- (void)waitUntilCompleted{while(self.status<MTLCommandBufferStatusCompleted)usleep(100);}
- (id)renderCommandEncoderWithDescriptor:(id)pass{(void)pass;return [[[RDNA4MTLRenderEncoder alloc]init]autorelease];}
- (id)computeCommandEncoder{return [[[RDNA4MTLComputeEncoder alloc]init]autorelease];}
- (id)computeCommandEncoderWithDispatchType:(MTLDispatchType)type{(void)type;return [self computeCommandEncoder];}
- (id)blitCommandEncoder{return [NSObject new];}
- (NSError *)error{return nil;}
- (void)setProtectionOptions:(NSUInteger)value{++fixtureFlagWrites;_protectionOptions=value;}
@end
@interface RDNA4MTLCommandQueue : NSObject
@property(nonatomic,assign) id device;
- (id)commandBuffer;
@end
@implementation RDNA4MTLCommandQueue
- (id)commandBuffer{RDNA4MTLCommandBuffer *cb=[[[RDNA4MTLCommandBuffer alloc]init]autorelease];cb.device=_device;cb.commandQueue=self;return cb;}
@end
@interface RDNA4MTLDevice : NSObject
@property uint64_t registryID;
- (id)newCommandQueue;
- (id)newCommandQueueWithMaxCommandBufferCount:(NSUInteger)count;
- (id)newCommandQueueWithDescriptor:(id)descriptor;
- (id)newLibraryWithData:(dispatch_data_t)data error:(NSError **)error;
- (id)newRenderPipelineStateWithDescriptor:(MTLRenderPipelineDescriptor *)descriptor error:(NSError **)error;
@end
@implementation RDNA4MTLDevice
- (id)newCommandQueue{++fixtureFactories;RDNA4MTLCommandQueue *q=[RDNA4MTLCommandQueue new];q.device=self;return q;}
- (id)newCommandQueueWithMaxCommandBufferCount:(NSUInteger)count{(void)count;return [self newCommandQueue];}
- (id)newCommandQueueWithDescriptor:(id)descriptor{(void)descriptor;return [self newCommandQueue];}
- (id)newLibraryWithData:(dispatch_data_t)data error:(NSError **)error{(void)data;(void)error;return [FixtureLibrary new];}
- (id)newRenderPipelineStateWithDescriptor:(MTLRenderPipelineDescriptor *)descriptor error:(NSError **)error{
    assert(descriptor.vertexFunction&&descriptor.fragmentFunction);(void)error;++fixturePipelineBuilds;return [NSObject new];
}
@end
@interface OtherGPU : NSObject
@property uint64_t registryID;
@end
@implementation OtherGPU
@end
static FixtureTexture *makeTexture(NSString *name,MTLPixelFormat format,NSUInteger width){
    FixtureTexture *t=[FixtureTexture new];t.width=width;t.height=16;t.pixelFormat=format;
    t.usage=MTLTextureUsageRenderTarget|MTLTextureUsageShaderRead;
    t.surface=@{@"IOSurfaceName":name,@"id":@(fixtureSurfaceSerial++)};return t;
}
static MTLRenderPassDescriptor *passFor(FixtureTexture *t,MTLLoadAction action,double alpha){
    MTLRenderPassDescriptor *p=[MTLRenderPassDescriptor renderPassDescriptor];p.colorAttachments[0].texture=(id)t;
    p.colorAttachments[0].loadAction=action;p.colorAttachments[0].storeAction=MTLStoreActionStore;
    p.colorAttachments[0].clearColor=MTLClearColorMake(0,0,0,alpha);return p;
}
static double nowSeconds(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC_RAW,&t);return t.tv_sec+t.tv_nsec/1e9;}
