// Original HAO integration tests, MIT. Exercise the exact headers used in production.
#include <cstdio>
#include <cstdlib>
#include "hao_contract.hpp"
#include "hao_user_contract.h"
static unsigned checks;
static void check(bool actual, bool expected) {
    ++checks;
    if (actual != expected) { std::fprintf(stderr, "FAIL: case %u\n", checks); std::exit(1); }
}
int main() {
    using namespace HaoRdna4Contract;
    for (int major=20; major<=30; ++major)
      for (int minor=0; minor<10; ++minor)
        for (int revision=0; revision<10; ++revision)
          for (int opt=0; opt<2; ++opt)
            check(kernelAllowed(major, minor, revision, opt),
                  major==27 && minor==2 && revision==0 && opt);
    const unsigned vendors[]={0,0x1002,0x8086,0x10de,0xffff};
    const unsigned devices[]={0,0x7550,0x7551,0x7590,0x73bf,0x73ff,0x66af,0xffff};
    for (auto v:vendors) for (auto d:devices) for (unsigned r=0;r<256;++r)
      check(deviceAllowed(v,d,r),v==0x1002 && r!=0xc8 && (d==0x7550 || d==0x7551 || d==0x7590));
    const char *args[]={nullptr,"","-v","-rdna4-haogg","-v -rdna4-haogg -lilubetaall",
                       "\t-rdna4-haogg\t","x-rdna4-haogg","-rdna4-haogg=1","-rdna4-haogg-more"};
    const char *releases[]={nullptr,"26.2.0","27.2.0","27.2.1","27.3.0","27.2.0x"};
    const char *builds[]={nullptr,"26B131","26B123","26C62","26C91","26B131x"};
    for (unsigned a=0;a<9;++a) {
      check(hao_rdna4_has_optin(args[a]),a>=3 && a<=5);
      for (unsigned r=0;r<6;++r) for(unsigned b=0;b<6;++b) for(int service=0;service<2;++service)
        check(hao_rdna4_user_target(releases[r],builds[b],args[a],service),
              r==2 && b==1 && a>=3 && a<=5 && service);
    }
    std::printf("PASS: %u exact kernel, device/firmware and user-helper boundary cases\n",checks);
}
