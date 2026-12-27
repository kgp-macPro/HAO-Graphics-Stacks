#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#import <objc/runtime.h>
#include <dlfcn.h>
#include <stdio.h>

int main(void) { @autoreleasepool {
    // Load ordinary native descriptors, without loading Xe drivers or hooks.
    (void)[MTLRenderPassDescriptor renderPassDescriptor];
    (void)[[MTLRenderPipelineDescriptor alloc] init];
    NSArray *names=@[@"MTLRenderPassDescriptorInternal",@"MTLRenderPipelineDescriptorInternal",
                     @"MTLRenderPipelineColorAttachmentDescriptorInternal"];
    for (NSString *name in names) {
        Class cls=objc_lookUpClass(name.UTF8String);
        Method method=class_getInstanceMethod(cls,sel_registerName("_descriptorPrivate"));
        printf("TYPE %s %s\n",name.UTF8String,method?method_getTypeEncoding(method):"missing");
        if(method && [name isEqualToString:@"MTLRenderPassDescriptorInternal"]) {
            NSString *actual=[NSString stringWithUTF8String:method_getTypeEncoding(method)];
            NSString *prior=[actual stringByReplacingOccurrencesOfString:@"Q@@cqcc}" withString:@"Q@@cqc}"];
            NSUInteger size=0,alignment=0,oldSize=0,oldAlignment=0;
            NSGetSizeAndAlignment(actual.UTF8String+2,&size,&alignment);
            NSGetSizeAndAlignment(prior.UTF8String+2,&oldSize,&oldAlignment);
            printf("LAYOUT RenderPass actual=%lu/%lu prior=%lu/%lu\n",size,alignment,oldSize,oldAlignment);
            if(size!=208 || oldSize!=208 || alignment!=8 || oldAlignment!=8)return 3;
        }
    }
    const char *paths[]={
      "/System/Library/PrivateFrameworks/GPUCompiler.framework/Versions/32023/Libraries/libLLVM.dylib",
      "/System/Library/PrivateFrameworks/GPUCompiler.framework/Versions/32023/Libraries/libGPUCompiler.dylib"};
    for (unsigned i=0;i<2;++i) {
        void *h=dlopen(paths[i],RTLD_NOW|RTLD_LOCAL);
        printf("LIB %s %s\n",paths[i],h?"loaded":dlerror());
        if(h) {
            const char *symbols[]={"LLVMContextCreate","MTLWriteAIRBitcodeToMemoryBuffer","LLVMParseBitcodeInContext2"};
            for(unsigned j=0;j<3;++j) {
                void *p=dlsym(h,symbols[j]);Dl_info info={0};
                printf("API %s %s %s\n",symbols[j],p?"present":"absent",
                       p&&dladdr(p,&info)&&info.dli_fname?info.dli_fname:"unresolved");
            }
        }
    }
    return 0;
} }
