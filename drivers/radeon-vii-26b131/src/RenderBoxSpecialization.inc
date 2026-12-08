#import "DestinationRead.h"
#include "ShaderDestinations.inc"

static BOOL rbAdapt, rbTrace, rbLiveProfile;
static char rbWordsKey, rbDescriptorKey, rbFunctionKey, rbNativeFunctionKey;
static _Atomic NSUInteger rbRequests, rbChanged;

static BOOL fromRenderBox(const void *pc) {
    Dl_info info={0};
    return dladdr(pc,&info) && info.dli_fname &&
        strstr(info.dli_fname,"/RenderBox.framework/") != NULL;
}

static void rbRecord(id object, const void *data, MTLDataType type, NSUInteger index) {
    if (data && type == MTLDataTypeUInt4 && index == 0) {
        NSData *words=[NSData dataWithBytes:data length:4*sizeof(uint32_t)];
        objc_setAssociatedObject(object,&rbWordsKey,words,OBJC_ASSOCIATION_RETAIN_NONATOMIC);
    }
}

static MTLFunctionDescriptor *rbSpecialize(MTLFunctionDescriptor *source, RBDestinationRead *read) {
    NSData *bytes=objc_getAssociatedObject(source,&rbDescriptorKey);
    if (!bytes || ![source.name containsString:@"fragment"]) return source;
    uint32_t w[4];
    [bytes getBytes:w length:sizeof(w)];
    BOOL fetch=(w[2] & 0x8000) != 0;
    for (NSUInteger i=0;i<sizeof(shaderDestinations)/sizeof(shaderDestinations[0]);i++) {
        if (strcmp(source.name.UTF8String,shaderDestinations[i].name) != 0) continue;
        read->color=fetch && shaderDestinations[i].color && ((w[3] & 0x20) != 0);
        read->coverage=fetch && shaderDestinations[i].coverage && ((w[3] & 0x40) != 0);
        break;
    }
    read->colorAttachment=(w[1] & 0x8000) ? 2 : 0;
    BOOL changes = rbAdapt && (read->color || read->coverage);
    atomic_fetch_add(&rbRequests,1);
    if (rbTrace || changes)
        fprintf(stderr,"RB_SHADER name=%s specialized=%s words=%08x,%08x,%08x,%08x fetch=%d color=%d coverage=%d adapt=%d\n",
                source.name.UTF8String,source.specializedName.UTF8String ?: "-",w[0],w[1],w[2],w[3],fetch,read->color,read->coverage,changes);
    if (!changes) {
        *read=(RBDestinationRead){0};
        return source;
    }
    MTLFunctionDescriptor *updated=[source copy];
    MTLFunctionConstantValues *constants=[source.constantValues copy];
    w[2] &= ~0x8000u;
    [constants setConstantValue:w type:MTLDataTypeUInt4 atIndex:0];
    updated.constantValues=constants;
    updated.specializedName=[(source.specializedName ?: source.name) stringByAppendingString:@"_x299_explicit"];
    updated.binaryArchives=@[];
    updated.options &= ~MTLFunctionOptionFailOnBinaryArchiveMiss;
    atomic_fetch_add(&rbChanged,1);
    return updated;
}

static void rbMark(id function, RBDestinationRead read, NSError *error) {
    if (!(read.color || read.coverage)) return;
    if (!function) {
        fprintf(stderr,"RB_SHADER replacement specialization failed: %s\n",error.localizedDescription.UTF8String ?: "-");
        return;
    }
    objc_setAssociatedObject(function,&rbFunctionKey,
        [NSValue valueWithBytes:&read objCType:@encode(RBDestinationRead)],OBJC_ASSOCIATION_RETAIN_NONATOMIC);
}

static BOOL rbPipeline(id state, MTLRenderPipelineDescriptor *desc, MTLRenderPipelineReflection *reflection) {
    NSValue *value=objc_getAssociatedObject(desc.fragmentFunction,&rbFunctionKey);
    if (value) {
        RBDestinationRead read={0};
        [value getValue:&read size:sizeof(read)];
        BOOL colorFound=NO,coverageFound=NO;
        for (id<MTLBinding> binding in reflection.fragmentBindings) {
            if (binding.type != MTLBindingTypeTexture || !binding.used) continue;
            if ([binding.name isEqualToString:@"dest_tex"]) {
                colorFound=YES;
                read.colorSlot=binding.index;
            }
            if ([binding.name isEqualToString:@"coverage_tex"]) {
                coverageFound=YES;
                read.coverageSlot=binding.index;
            }
        }
        if ((read.color && !colorFound) || (read.coverage && !coverageFound) ||
            (read.color && read.coverage && read.colorSlot==read.coverageSlot)) {
            fprintf(stderr,"RB_SHADER missing or overlapping reflected texture binding for %s\n",
                    desc.fragmentFunction.name.UTF8String);
            if (!rbLiveProfile) _Exit(77);
            return NO;
        }
        RBTagPipeline(state,read);
    }
    return YES;
}

static BOOL installRenderBoxSpecialization(id<MTLDevice> dev) {
    rbTrace=getenv("HAO_RB_TRACE_FETCH") != NULL;
    rbAdapt=rbLiveProfile || getenv("HAO_RB_EXPLICIT_DEST") != NULL;
    if (!(rbTrace || rbAdapt)) return YES;
    if (![dev.name isEqualToString:@"AMD Radeon VII"]) return NO;

    Class constantsClass=object_getClass([MTLFunctionConstantValues new]);
    SEL setter=@selector(setConstantValue:type:atIndex:);
    Method m=class_getInstanceMethod(constantsClass,setter);
    if (!m) return NO;
    void (*oldConstant)(id,SEL,const void *,MTLDataType,NSUInteger)=(void *)method_getImplementation(m);
    class_replaceMethod(constantsClass,setter,imp_implementationWithBlock(^(id obj,const void *data,MTLDataType type,NSUInteger index){
        if (fromRenderBox(__builtin_return_address(0))) rbRecord(obj,data,type,index);
        oldConstant(obj,setter,data,type,index);
    }),method_getTypeEncoding(m));

    Class descriptorClass=object_getClass([MTLFunctionDescriptor functionDescriptor]);
    SEL setValues=@selector(setConstantValues:);
    m=class_getInstanceMethod(descriptorClass,setValues);
    if (!m) return NO;
    void (*oldValues)(id,SEL,id)=(void *)method_getImplementation(m);
    class_replaceMethod(descriptorClass,setValues,imp_implementationWithBlock(^(id obj,id values){
        NSData *words=objc_getAssociatedObject(values,&rbWordsKey);
        objc_setAssociatedObject(obj,&rbDescriptorKey,words,OBJC_ASSOCIATION_RETAIN_NONATOMIC);
        oldValues(obj,setValues,values);
    }),method_getTypeEncoding(m));

    id<MTLLibrary> sample=[dev newLibraryWithSource:@"#include <metal_stdlib>\nkernel void choose_class() {}"
                                              options:nil error:nil];
    if (!sample) return NO;
    Class libraryClass=object_getClass(sample);
    SEL sync=@selector(newFunctionWithDescriptor:error:);
    m=class_getInstanceMethod(libraryClass,sync);
    if (!m) return NO;
    id (*oldSync)(id,SEL,MTLFunctionDescriptor *,NSError **)=(void *)method_getImplementation(m);
    class_replaceMethod(libraryClass,sync,imp_implementationWithBlock(^id(id lib,MTLFunctionDescriptor *source,NSError **error){
        RBDestinationRead read={0};
        MTLFunctionDescriptor *updated=rbSpecialize(source,&read);
        id function=oldSync(lib,sync,updated,error);
        if(rbLiveProfile && updated!=source){
            id native=oldSync(lib,sync,source,function?NULL:error);
            if(!native || !function)return native;
            objc_setAssociatedObject(function,&rbNativeFunctionKey,native,OBJC_ASSOCIATION_RETAIN_NONATOMIC);
        }
        rbMark(function,read, (!function && error) ? *error : nil);
        return function;
    }),method_getTypeEncoding(m));

    SEL archive=sel_registerName("newFunctionWithDescriptor:destinationArchive:error:");
    m=class_getInstanceMethod(libraryClass,archive);
    if (m) {
        id (*oldArchive)(id,SEL,MTLFunctionDescriptor *,id,NSError **)=(void *)method_getImplementation(m);
        class_replaceMethod(libraryClass,archive,imp_implementationWithBlock(^id(id lib,MTLFunctionDescriptor *source,id destination,NSError **error){
            RBDestinationRead read={0};
            MTLFunctionDescriptor *updated=rbSpecialize(source,&read);
            id function=oldArchive(lib,archive,updated,updated == source ? destination : nil,error);
            if(rbLiveProfile && updated!=source){
                id native=oldArchive(lib,archive,source,destination,function?NULL:error);
                if(!native || !function)return native;
                objc_setAssociatedObject(function,&rbNativeFunctionKey,native,OBJC_ASSOCIATION_RETAIN_NONATOMIC);
            }
            rbMark(function,read,(!function && error) ? *error : nil);
            return function;
        }),method_getTypeEncoding(m));
    }

    SEL async=@selector(newFunctionWithDescriptor:completionHandler:);
    m=class_getInstanceMethod(libraryClass,async);
    if (m) {
        void (*oldAsync)(id,SEL,MTLFunctionDescriptor *,void (^)(id,NSError *))=(void *)method_getImplementation(m);
        class_replaceMethod(libraryClass,async,imp_implementationWithBlock(^(id lib,MTLFunctionDescriptor *source,void (^reply)(id,NSError *)){
            RBDestinationRead read={0};
            MTLFunctionDescriptor *updated=rbSpecialize(source,&read);
            oldAsync(lib,async,updated,^(id function,NSError *error){
                if(rbLiveProfile && updated!=source){
                    oldAsync(lib,async,source,^(id native,NSError *nativeError){
                        if(!native || !function){reply(native,nativeError);return;}
                        objc_setAssociatedObject(function,&rbNativeFunctionKey,native,OBJC_ASSOCIATION_RETAIN_NONATOMIC);
                        rbMark(function,read,error);
                        reply(function,error);
                    });
                    return;
                }
                rbMark(function,read,error);
                reply(function,error);
            });
        }),method_getTypeEncoding(m));
    }
    if (!rbAdapt) return YES;

    Class deviceClass=object_getClass(dev);
    SEL pipeline=@selector(newRenderPipelineStateWithDescriptor:options:reflection:error:);
    m=class_getInstanceMethod(deviceClass,pipeline);
    if (!m) return NO;
    id (*oldPipeline)(id,SEL,MTLRenderPipelineDescriptor *,MTLPipelineOption,MTLAutoreleasedRenderPipelineReflection *,NSError **)=(void *)method_getImplementation(m);
    class_replaceMethod(deviceClass,pipeline,imp_implementationWithBlock(^id(id obj,MTLRenderPipelineDescriptor *source,MTLPipelineOption opts,MTLAutoreleasedRenderPipelineReflection *reflect,NSError **error){
        MTLRenderPipelineDescriptor *updated=source;
        BOOL changed=objc_getAssociatedObject(source.fragmentFunction,&rbFunctionKey)!=nil;
        MTLAutoreleasedRenderPipelineReflection localReflect=nil;
        MTLAutoreleasedRenderPipelineReflection nativeReflect=nil;
        id nativeState=nil;
        if(changed && rbLiveProfile){
            id nativeFunction=objc_getAssociatedObject(source.fragmentFunction,&rbNativeFunctionKey);
            if(!nativeFunction)return nil;
            MTLRenderPipelineDescriptor *native=[source copy];
            native.fragmentFunction=nativeFunction;
            nativeState=oldPipeline(obj,pipeline,native,opts,reflect?&nativeReflect:NULL,error);
            if(!nativeState)return nil;
        }
        if (changed) {
            updated=[source copy];
            updated.binaryArchives=@[];
            opts &= ~MTLPipelineOptionFailOnBinaryArchiveMiss;
            opts |= MTLPipelineOptionBindingInfo;
        }
        id pipelineState=oldPipeline(obj,pipeline,updated,opts,changed ? &localReflect : reflect,nativeState?NULL:error);
        if(changed && (!pipelineState || !rbPipeline(pipelineState,updated,localReflect))){
            if(nativeState && reflect)*reflect=nativeReflect;
            return nativeState;
        }
        if (changed && pipelineState) {
            if(nativeState)RBTagFallbackPipeline(pipelineState,nativeState);
            if(reflect)*reflect=localReflect;
        }
        return pipelineState;
    }),method_getTypeEncoding(m));

    id<MTLCommandQueue> queue=[dev newCommandQueue];
    id<MTLCommandBuffer> command=[queue commandBuffer];
    MTLTextureDescriptor *sampleTexture = [MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatBGRA8Unorm
        width:1 height:1 mipmapped:NO];
    sampleTexture.storageMode=MTLStorageModePrivate;
    sampleTexture.usage=MTLTextureUsageRenderTarget;
    MTLRenderPassDescriptor *samplePass=[MTLRenderPassDescriptor renderPassDescriptor];
    samplePass.colorAttachments[0].texture=[dev newTextureWithDescriptor:sampleTexture];
    id<MTLRenderCommandEncoder> sampleEncoder=[command renderCommandEncoderWithDescriptor:samplePass];
    Class encoderClass=object_getClass(sampleEncoder);
    [sampleEncoder endEncoding];
    if (!RBInstallConcreteEncoderHooks(encoderClass)) return NO;
    Class commandClass=object_getClass(command);
    SEL render=@selector(renderCommandEncoderWithDescriptor:);
    m=class_getInstanceMethod(commandClass,render);
    if (!m) return NO;
    id (*oldRender)(id,SEL,MTLRenderPassDescriptor *)=(void *)method_getImplementation(m);
    class_replaceMethod(commandClass,render,imp_implementationWithBlock(^id(id cmd,MTLRenderPassDescriptor *pass){
        id encoder=oldRender(cmd,render,pass);
        if (object_getClass(encoder) == encoderClass)
            RBAttachConcreteEncoder(cmd,pass,encoder);
        return encoder;
    }),method_getTypeEncoding(m));
    return YES;
}
