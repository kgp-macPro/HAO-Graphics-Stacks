#include <cassert>
#include <cstdio>
#include <initializer_list>
#include "mtlkernels.h"
#include "codeobj.hpp"
#include "rdna3/gfx11-dispatch.hpp"
int main(){const char *targets[]={"gfx1100","gfx1101","gfx1102"};const unsigned revs[]={0,3,2};unsigned checks=0;
for(unsigned c=0;c<3;c++){auto t=HaoGfx11Builtins::table(targets[c]);assert(t);
for(unsigned i=0;i<kMtlKernelCount;i++){const auto &p=t[i];CodeObj::Kernel k{};CodeObj::Image image{};const char *why=nullptr;
if(!CodeObj::findKernel(p.elf,p.size,p.name,k,&why)){printf("FAIL %s %s: %s\n",targets[c],p.name,why);return 1;}
assert(CodeObj::parseImage(p.elf,p.size,image,&why));assert(Gfx11Dispatch::userSgprsFit(k,11,0,revs[c]));assert(k.privateSegmentSize<=32768 && k.groupSegmentSize<=65536);
for(unsigned j=0;j<3;j++){assert(CodeObj::matchesTarget(p.elf,p.size,targets[j],&why)==(c==j));++checks;}
printf("PASS %s %s: kernarg=%u userSGPR=%u scratch=%u\n",targets[c],p.name,k.kernargSize,k.userSgprCount(),k.privateSegmentSize);
}
for(bool fsr:{false,true}){uint32_t bytes=0;auto p=HaoGfx11Builtins::supplement(targets[c],fsr,bytes);assert(p&&bytes);CodeObj::Image image{};const char *why=nullptr;assert(CodeObj::parseImage(p,bytes,image,&why));for(const char *name:fsr?std::initializer_list<const char*>{"easu","rcas"}:std::initializer_list<const char*>{"scale"}){CodeObj::Kernel k{};assert(CodeObj::findKernel(p,bytes,name,k,&why));assert(Gfx11Dispatch::userSgprsFit(k,11,0,revs[c]));++checks;}}
}
assert(!HaoGfx11Builtins::table(nullptr)&&!HaoGfx11Builtins::table("gfx1201"));printf("PASS: %u exact loader/cross-ISA cases, no GPU execution\n",checks);}
