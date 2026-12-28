int main(int argc,char **argv){@autoreleasepool{
    assert(argc==10);
    fixturePath=argv[1];fixtureName=argv[2];fixturePoint=argv[3];
    fixtureBuildAllowed=atoi(argv[4]);fixtureGPUAllowed=atoi(argv[5]);
    fixtureGPU=[FixtureGPUClass new];
    assert(!HAOInstallStatusRenderBox());assert(!fixtureMetalCalls&&!fixtureInstalled);
    activateForStatusHosts();
    assert(fixtureInstalled==(unsigned)atoi(argv[6]));
    assert(fixtureWorkers==(unsigned)atoi(argv[7]));
    if(atoi(argv[8]))assert(!fixtureMetalCalls);
    if(atoi(argv[9]))assert(!fixtureBundleQueries);
    printf("PASS: scope %s installed=%u workers=%u device_calls=%u bundle_queries=%u\n",
        fixtureName,fixtureInstalled,fixtureWorkers,fixtureMetalCalls,fixtureBundleQueries);
}}
