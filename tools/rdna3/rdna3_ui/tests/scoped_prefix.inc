#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include <limits.h>
#include <pthread.h>
#include <assert.h>
#include <string.h>
#include <stdlib.h>
static const char *fixturePath,*fixtureName,*fixturePoint;
static unsigned fixtureMetalCalls,fixtureInstalled,fixtureWorkers,fixtureBundleQueries;
static BOOL fixtureBuildAllowed=YES,fixtureGPUAllowed=YES,rbLiveProfile;
static id fixtureGPU;
@interface FixtureGPUClass : NSObject
- (NSString *)name;
@end
@implementation FixtureGPUClass
- (NSString *)name{return @"fixture RDNA4";}
@end
static BOOL HAORDNA3BuildAllowed(void){return fixtureBuildAllowed;}
static BOOL HAORDNA3DeviceAllowed(id device){return device&&fixtureGPUAllowed;}
static void RBEnableLiveFallback(void){}
static NSUInteger RBCompletedDestinationReads(void){return 0;}
static BOOL installRenderBoxSpecialization(id device){assert(device);++fixtureInstalled;return YES;}
static id<MTLDevice> FixtureCreateDevice(void){++fixtureMetalCalls;return fixtureGPU;}
static const char *FixtureProgramName(void){return fixtureName;}
static int FixtureExecutablePath(char *buffer,uint32_t *size){assert(strlen(fixturePath)+1<=*size);strcpy(buffer,fixturePath);return 0;}
static char *FixtureRealpath(const char *path,char *resolved){strcpy(resolved,path);return resolved;}
static unsigned FixtureSleep(unsigned n){(void)n;return 0;}
static int FixtureThreadCreate(pthread_t *thread,const pthread_attr_t *attr,void *(*function)(void *),void *arg){
    (void)attr;*thread=(pthread_t)1;++fixtureWorkers;function(arg);return 0;
}
static int FixtureThreadDetach(pthread_t thread){(void)thread;return 0;}
@interface FixtureBundle : NSObject
+ (id)mainBundle;
- (id)objectForInfoDictionaryKey:(id)key;
- (id)infoDictionary;
@end
@implementation FixtureBundle
+ (id)mainBundle{return [FixtureBundle new];}
- (id)objectForInfoDictionaryKey:(id)key{(void)key;++fixtureBundleQueries;return @{@"EXExtensionPointIdentifier":@(fixturePoint)};}
- (id)infoDictionary{++fixtureBundleQueries;return @{@"EXAppExtensionAttributes":@{@"EXExtensionPointIdentifier":@(fixturePoint)}};}
@end
#define NSBundle FixtureBundle
#define MTLCreateSystemDefaultDevice FixtureCreateDevice
#define getprogname FixtureProgramName
#define _NSGetExecutablePath FixtureExecutablePath
#define realpath FixtureRealpath
#define pthread_create FixtureThreadCreate
#define pthread_detach FixtureThreadDetach
#define sleep FixtureSleep
