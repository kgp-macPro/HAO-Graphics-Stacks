static void frame(id q,FixtureTexture *t,MTLLoadAction action,double alpha){
    id cb=[q commandBuffer];id enc=[cb renderCommandEncoderWithDescriptor:passFor(t,action,alpha)];[enc endEncoding];[cb commit];
}
int main(void){@autoreleasepool{
    RDNA4MTLDevice *device=[RDNA4MTLDevice new];device.registryID=1234;fixtureDevice=device;
    IMP queueBefore=method_getImplementation(class_getInstanceMethod([RDNA4MTLDevice class],@selector(newCommandQueue)));
    IMP commitBefore=method_getImplementation(class_getInstanceMethod([RDNA4MTLCommandBuffer class],@selector(commit)));
    fixtureProcess="fileproviderd";setenv("HAO_V20_METAL_CONTROL","1",1);hao_rdna3_sync_init();
    assert(!fixtureThreads&&!fixtureMetalCalls&&hao_rdna3_install_checked()==-1);unsetenv("HAO_V20_METAL_CONTROL");
    fixtureProcess="WindowServer";fixtureRelease="27.3.0";hao_rdna3_sync_init();assert(!fixtureThreads&&!fixtureMetalCalls);
    fixtureRelease="27.2.0";fixtureBuild="26C62";assert(hao_rdna3_install_checked()==-1);fixtureBuild="26B131";
    hao_rdna3_sync_init();assert(fixtureThreads==1&&!fixtureMetalCalls); /* constructor defers Metal work */
    fixtureVendor=0x8086;assert(hao_rdna3_install_checked()==0);fixtureVendor=0x1002;
    fixtureRevision=0xc8;assert(hao_rdna3_install_checked()==0);fixtureRevision=0xc0;
    fixtureMissing=3;assert(hao_rdna3_install_checked()==0);fixtureMissing=0;
    OtherGPU *other=[OtherGPU new];other.registryID=1234;fixtureDevice=other;
    assert(hao_rdna3_install_checked()==0);fixtureDevice=device;
    assert(queueBefore==method_getImplementation(class_getInstanceMethod([RDNA4MTLDevice class],@selector(newCommandQueue))));
    assert(commitBefore==method_getImplementation(class_getInstanceMethod([RDNA4MTLCommandBuffer class],@selector(commit))));
    fixtureDevice=other;fixtureExtraDevice=device;
    assert(!hao_rdna3_sync_ready());assert(hao_rdna3_install_checked()==1);assert(hao_rdna3_sync_ready());
    fixtureDevice=device;fixtureExtraDevice=nil;
    IMP after=method_getImplementation(class_getInstanceMethod([RDNA4MTLDevice class],@selector(newCommandQueue)));
    assert(hao_rdna3_install_checked()==1);assert(after==method_getImplementation(class_getInstanceMethod([RDNA4MTLDevice class],@selector(newCommandQueue))));
    assert(!g_is_gfx10&&!g_finalize_layout_ok&&!g_finalize_vec_off&&g_dmfix_on);
    id q=[device newCommandQueue],q2=[device newCommandQueueWithMaxCommandBufferCount:2],q3=[device newCommandQueueWithDescriptor:nil];
    assert(q==q2&&q==q3&&fixtureFactories==1);
    RDNA4MTLDevice *second=[RDNA4MTLDevice new];second.registryID=1235;id otherQueue=[second newCommandQueue];
    assert(otherQueue!=q&&fixtureFactories==2);
    for(unsigned mode=0;mode<3;mode++){
        RDNA4MTLBuffer *b=[RDNA4MTLBuffer new];b.length=1024;b.storageMode=(MTLStorageMode)mode;
        RDNA4MTLCommandBuffer *cb=[q commandBuffer];id enc=[cb renderCommandEncoderWithDescriptor:[MTLRenderPassDescriptor renderPassDescriptor]];
        [enc setFragmentBuffer:b offset:64 atIndex:0];[enc endEncoding];[cb commit];
        assert(b.notifications==(mode==MTLStorageModeManaged));
        if(mode==MTLStorageModeManaged)assert(b.lastRange.location==0&&b.lastRange.length==1024);
    }
    RDNA4MTLBuffer *large=[RDNA4MTLBuffer new];large.length=1024*1024;large.storageMode=MTLStorageModeManaged;
    id computeCB=[q commandBuffer];id compute=[computeCB computeCommandEncoder];[compute setBuffer:large offset:131072 atIndex:0];
    [compute endEncoding];[computeCB commit];assert(large.notifications==1&&large.lastRange.location==131072&&large.lastRange.length==65536);
    assert(hao_rdna3_sync_flushes()==2);
    FixtureTexture *sdr1=makeTexture(@"CoreDisplay Scanout",MTLPixelFormatBGRA8Unorm,16);
    FixtureTexture *sdr2=makeTexture(@"CoreDisplay Scanout",MTLPixelFormatBGRA8Unorm,16);
    frame(q,sdr1,MTLLoadActionClear,1);frame(q,sdr2,MTLLoadActionLoad,1);
    assert(hao_rdna3_sync_scanout_copies()==1&&fixtureDraws==1);
    frame(q,sdr2,MTLLoadActionLoad,1);assert(hao_rdna3_sync_scanout_copies()==1);
    FixtureTexture *hdr1=makeTexture(@"CoreDisplay Assembly",MTLPixelFormatRGBA16Float,16);
    FixtureTexture *hdr2=makeTexture(@"CoreDisplay Assembly",MTLPixelFormatRGBA16Float,16);
    frame(q,hdr1,MTLLoadActionClear,1);frame(q,hdr2,MTLLoadActionLoad,1);
    assert(hao_rdna3_sync_assembly_copies()==1&&fixtureDraws==2&&fixturePipelineBuilds==2);
    FixtureTexture *overlay=makeTexture(@"CoreDisplay Scanout",MTLPixelFormatBGRA8Unorm,16);
    frame(q,overlay,MTLLoadActionClear,0);frame(q,overlay,MTLLoadActionLoad,0);assert(hao_rdna3_sync_scanout_copies()==1);
    FixtureTexture *protected=makeTexture(@"CoreDisplay Scanout",MTLPixelFormatBGRA8Unorm,16);protected.protectionOptions=1;
    frame(q,protected,MTLLoadActionLoad,1);assert(hao_rdna3_sync_scanout_copies()==1&&!fixtureFlagWrites);
    __block unsigned callbacks=0;id inner=[q commandBuffer];id outer=[q commandBuffer];
    [outer addCompletedHandler:^(id completed){(void)completed;assert(in_handler);[inner commit];++callbacks;}];
    [outer commit];assert(callbacks==1);
    RDNA4MTLCommandBuffer *slow=[q commandBuffer];slow.delayUS=80000;
    double start=nowSeconds();[slow commit];double elapsed=nowSeconds()-start;
    assert(g_wait_mode==2&&sched_polls==500&&elapsed>=0.015&&elapsed<0.25);
    [slow waitUntilCompleted];
    printf("PASS: full-sync model: process/build/device negatives, deferred constructor, idempotent install, queue factories/per-device split, Managed render+compute ranges, Scanout BGRA8/Assembly RGBA16 copies, overlay/protection skips, callback reentrancy, completed wait cap (%.3f ms)\n",elapsed*1000);
}}
