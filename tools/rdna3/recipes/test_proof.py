import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from environment import *
"""Actual proof predicate and mode-profile bodies, no kernel calls or GPU."""
import subprocess,json
from pathlib import Path
o=b/'checks/boot-proof';o.mkdir()
trial=(s/'src/trial.cpp').read_text();trial=trial[trial.index('static bool builtIn('):]
prefix=r'''#include <cassert>
#include <cstdio>
#include <cstring>
#include <cstdint>
#include <cstdlib>
#include "hao_rdna3_contract.hpp"
#include "rdna3/backend-proof.hpp"
#define AMDRadeonRDNA4_GEN 3
static unsigned mode;static bool gLoaded,gArmed;static char gText[8];
static bool setting(const char *,uint32_t &){abort();}
static bool find(const char *,const char *,uint32_t &){abort();}
static void load(){abort();}
static bool PE_parse_boot_argn(const char *key,void *out,int length){assert(!strcmp(key,"rdna3-bringup")&&length==sizeof(uint32_t));*(uint32_t*)out=mode;return mode!=0;}
namespace Trial {bool bootArg(const char *,uint32_t &);bool option(const char *,uint32_t &);}
'''
main=r'''int main(){unsigned checks=0;
for(unsigned mask=0;mask<32;++mask)for(unsigned state=0;state<64;++state){bool runtime=state&1,dma=state&2,vm=state&4,wedged=state&8,sleep=state&16,shutdown=state&32;
assert(HaoRdna3Proof::usable(mask,runtime,dma,vm,wedged,sleep,shutdown)==(mask==15&&state==7));++checks;}
for(unsigned bits=0;bits<16;++bits){assert(HaoRdna3Proof::evidence(bits&1,bits&2,bits&4,bits&8)==bits);++checks;}
for(mode=0;mode<4;++mode){for(unsigned stage=0;stage<4;++stage)for(unsigned opt=0;opt<2;++opt){assert(HaoRdna3Contract::kernelAllowed(27,2,0,opt,stage)==(opt&&(stage==1||stage==2)));++checks;}
unsigned value=99;assert(Trial::option("rdna4-compute",value)&&value==(mode==2?7:1));assert(Trial::option("rdna4-accel",value)&&value==(mode==2?4:0));
assert(Trial::bootArg("rdna4-gfx",value)&&value==(mode==2?2:0));assert(Trial::bootArg("rdna4-vm",value)&&value==(mode==2?1:0));
assert(Trial::option("rdna4-vcn",value)&&value==0);assert(Trial::option("rdna4-hdr",value)&&value==0);assert(Trial::option("rdna4-gfxoff",value)&&value==0);
assert(!Trial::option("unrecognized-register-write",value));checks+=8;}
printf("PASS: %u exact boot-proof/profile cases; no readiness on missing proof, wedge, sleep or shutdown\n",checks);}
'''
(o/'proof.cpp').write_text(prefix+trial+main)
subprocess.run([str(x) for x in [tc/'clang++','-std=c++17','-O1','-fsanitize=address,undefined','-isysroot',sdk,'-I',s/'src',o/'proof.cpp','-o',o/'proof']],check=True)
r=subprocess.check_output([str(o/'proof')],text=True);print(r,end='');(o/'result.json').write_text(json.dumps({'status':'PASS','output':r,'actual_code':'production proof header and Trial bodies','hardware_execution':False},indent=2)+'\n')
