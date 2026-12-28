@interface RDNA4MTLDevice : NSObject
@property uint64_t registryID;
@end
@implementation RDNA4MTLDevice
@end
@interface OtherGPU : NSObject
@property uint64_t registryID;
@end
@implementation OtherGPU
@end

int main(void){@autoreleasepool{
    unsigned checks=0;
    RDNA4MTLDevice *device=[RDNA4MTLDevice new];device.registryID=1234;
    uint32_t vendors[]={0,0x1002,0x8086,0x10de};
    uint32_t products[]={0,0x744c,0x747e,0x7480,0x7499,0x7550,0x73ff,0xffff};
    for(unsigned v=0;v<4;v++)for(unsigned d=0;d<8;d++)for(unsigned r=0;r<256;r++){
        fixtureVendor=vendors[v];fixtureProduct=products[d];fixtureRevision=r;
        fixtureReleases=fixtureParents=0;
        BOOL expected=fixtureVendor==0x1002 &&
            ((fixtureProduct==0x744c&&(r==0xc8||r==0xcc)) ||
             (fixtureProduct==0x747e&&(r==0xc8||r==0xff)) ||
             (fixtureProduct==0x7480&&(r==0xc0||r==0xc2||r==0xcf)) ||
             (fixtureProduct==0x7499&&(r==0xc0||r==0xc1)));
        assert(HAORDNA3DeviceAllowed((id)device)==expected);
        assert(fixtureReleases==3&&fixtureParents==2);++checks;
    }
    fixtureVendor=0x1002;fixtureProduct=0x7480;fixtureRevision=0xc0;
    for(int mode=1;mode<=6;mode++) {
        fixtureBackendMode=mode;fixtureReleases=fixtureParents=0;
        assert(!HAORDNA3DeviceAllowed((id)device));assert(fixtureReleases==1&&!fixtureParents);++checks;
    }
    fixtureBackendMode=0;
    for(int missing=1;missing<=3;missing++){fixtureMissing=missing;assert(!HAORDNA3DeviceAllowed((id)device));++checks;}fixtureMissing=0;
    for(int n=0;n<4;n++){fixtureBytes=n;assert(!HAORDNA3DeviceAllowed((id)device));++checks;}fixtureBytes=4;
    fixtureRevision=0x1c0;assert(!HAORDNA3DeviceAllowed((id)device));++checks;fixtureRevision=0xc0;
    fixtureNeverPCI=1;fixtureReleases=fixtureParents=0;
    assert(!HAORDNA3DeviceAllowed((id)device));assert(fixtureReleases==33&&fixtureParents==32);++checks;fixtureNeverPCI=0;
    fixtureMatchMissing=1;assert(!HAORDNA3DeviceAllowed((id)device));++checks;fixtureMatchMissing=0;
    fixtureRootMissing=1;assert(!HAORDNA3DeviceAllowed((id)device));++checks;fixtureRootMissing=0;
    device.registryID=0;assert(!HAORDNA3DeviceAllowed((id)device));++checks;device.registryID=1234;
    OtherGPU *other=[OtherGPU new];other.registryID=1234;fixtureQueries=0;
    assert(!HAORDNA3DeviceAllowed((id)other));assert(fixtureQueries==0);++checks;
    assert(!HAORDNA3DeviceAllowed(nil));++checks;
    const char *releases[]={"27.2.0","26.2.0","27.2.1","27.3.0","27.2.0x"};
    const char *builds[]={"26B131","26B123","26C62","26C91","26B131x"};
    for(unsigned r=0;r<5;r++)for(unsigned b=0;b<5;b++){
        fixtureRelease=releases[r];fixtureBuild=builds[b];assert(HAORDNA3BuildAllowed()==(r==0&&b==0));++checks;
    }
    fixtureRelease="27.2.0";fixtureBuild="26B131";fixtureSysctlFail=1;assert(!HAORDNA3BuildAllowed());++checks;fixtureSysctlFail=0;
    fixtureUnameFail=1;assert(!HAORDNA3BuildAllowed());++checks;
    printf("PASS: %u RDNA3 preparatory class/tuple/backend-token/ownership/build cases\n",checks);
}}
