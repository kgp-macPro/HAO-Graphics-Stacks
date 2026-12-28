#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#import <IOKit/IOKitLib.h>
#import <objc/runtime.h>
#import <objc/message.h>
#include <dlfcn.h>
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static unsigned gpuCalls;
static id<MTLDevice> noDefault(void){++gpuCalls;return nil;}
static NSArray *noDevices(void){++gpuCalls;return [NSArray new];}
static kern_return_t noOpen(io_service_t s,task_port_t t,uint32_t k,io_connect_t*c){(void)s;(void)t;(void)k;(void)c;abort();}
#define INTERPOSE(a,b,n) __attribute__((used)) static struct{const void*replacement,*original;} n __attribute__((section("__DATA,__interpose")))={(const void*)&a,(const void*)&b}
INTERPOSE(noDefault,MTLCreateSystemDefaultDevice,d);
INTERPOSE(noDevices,MTLCopyAllDevices,e);
INTERPOSE(noOpen,IOServiceOpen,o);
int main(int argc,char**argv){@autoreleasepool{
 assert(argc==3);setenv("NVRM_HAO_SENTINEL","keep",1);setenv("NVK_HAO_SENTINEL","keep",1);setenv("HAOWTL_HAO_SENTINEL","keep",1);
 void*h=dlopen(argv[1],RTLD_NOW|RTLD_LOCAL);if(!h){fprintf(stderr,"carrier: %s\n",dlerror());return 1;}
 assert(!strcmp(getenv("NVRM_HAO_SENTINEL"),"keep")&&!strcmp(getenv("NVK_HAO_SENTINEL"),"keep")&&!strcmp(getenv("HAOWTL_HAO_SENTINEL"),"keep"));
 Class c=objc_lookUpClass("HAOWTLDevice");assert(c);
 id result=((id(*)(id,SEL,mach_port_t))objc_msgSend)([c alloc],sel_registerName("initWithAcceleratorPort:"),0);assert(!result);
 int(*ready)(void)=dlsym(h,"hao_wtl_sync_ready");assert(ready&&ready()==0);
 void*rb=dlopen(argv[2],RTLD_NOW|RTLD_LOCAL);if(!rb){fprintf(stderr,"scoped: %s\n",dlerror());return 1;}
 BOOL(*install)(void)=dlsym(rb,"HAOInstallStatusRenderBox");assert(install&&!install());assert(!gpuCalls);
 puts("PASS: actual packaged carrier/helper loads, absent backend declined without accelerator initialization, sync inactive, scope inactive, process variables retained, zero Metal factories or physical IOKit opens");
}}
