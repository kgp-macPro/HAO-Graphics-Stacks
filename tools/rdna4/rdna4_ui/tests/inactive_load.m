#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include <assert.h>
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
static unsigned gpuCalls;
static id<MTLDevice> interceptedFactory(void){++gpuCalls;return nil;}
__attribute__((used)) static struct {const void *replacement,*original;} interpose
__attribute__((section("__DATA,__interpose"))) = {(const void *)&interceptedFactory,(const void *)&MTLCreateSystemDefaultDevice};
int main(int argc,char **argv){@autoreleasepool{
    assert(argc==3);
    setenv("HAO_V20_METAL_CONTROL","1",1);setenv("AMD_ONEQUEUE_TEST","1",1);
    void *sync=dlopen(argv[1],RTLD_NOW|RTLD_LOCAL);
    if(!sync){fprintf(stderr,"sync dlopen: %s\n",dlerror());return 1;}
    int (*ready)(void)=dlsym(sync,"hao_rdna4_sync_ready");assert(ready&&ready()==0);
    void *scoped=dlopen(argv[2],RTLD_NOW|RTLD_LOCAL);
    if(!scoped){fprintf(stderr,"scoped dlopen: %s\n",dlerror());return 1;}
    BOOL (*install)(void)=dlsym(scoped,"HAOInstallStatusRenderBox");assert(install&&!install());
    assert(!gpuCalls);
    printf("PASS: actual signed sync/scoped dylibs loaded off-scope, old test bypass ignored, ready=0, manual scoped install=0, Metal factory calls=0\n");
}}
