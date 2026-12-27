#!/usr/bin/env python3
"""CPU replay of the actual released/patched OS predicates, never a GPU driver.

Only the bounded, hash-checked predicate spans are copied; their original
success/failure destinations become recording returns. W^X is maintained.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from macho_read import Image
from stage_userspace import INPUTS,IMPOSTOR,VA,PASS_NEW,sha

def build(a):
    roots={'original':{},'candidate':{}}
    for label,base in [('original',a.original),('candidate',a.candidate)]:
        for path in (IMPOSTOR,VA):
            full=base/path
            if label=='original' and sha(full)!=INPUTS[path]:raise ValueError('original input hash differs')
            if label=='candidate':
                record=json.loads((base/'userspace-record.json').read_text())
                if sha(full)!=record['output_sha256'][str(path)]:raise ValueError('candidate hash differs')
            roots[label][path]=Image(full.read_bytes())
    cases=[('archive',IMPOSTOR,0xba1,0xbcd,0xad0,bytes.fromhex('4189c889d189f889f289ce4489c7')),
           ('descriptor',IMPOSTOR,0x1206,0x1221,0x1128,bytes.fromhex('4189c889d089f989f289c64489c7')),
           ('va',VA,0x3048,0x3062,0x31e1,bytes.fromhex('4189c889d189f889f24489c7'))]
    emitted=[]
    for label,images in roots.items():
        for name,path,start,end,fail,prefix in cases:
            code=images[path].read(start,end-start)
            emitted.append('{'+','.join((str(int(label=='candidate')),str(int(name=='archive')),
                str(start),str(end),str(fail),'{'+','.join(str(x) for x in prefix)+'}',
                '{'+','.join(str(x) for x in code)+'}'))+'}')
    cpp=r'''
#include <sys/mman.h>
#include <cassert>
#include <cstring>
#include <cstdio>
#include <vector>
#include <cstdint>
struct Input {bool candidate,archive;unsigned start,end,fail;std::vector<uint8_t> prefix,code;};
int main(){Input inputs[]={INPUTS};unsigned count=0;
for(auto &input:inputs){auto mem=(uint8_t*)mmap(0,0x4000,PROT_READ|PROT_WRITE,MAP_ANON|MAP_PRIVATE,-1,0);assert(mem!=MAP_FAILED);memset(mem,0xcc,0x4000);
memcpy(mem+input.start,input.code.data(),input.code.size());mem[input.fail]=0x31;mem[input.fail+1]=0xc0;mem[input.fail+2]=0xc3;
uint8_t success[]={0xb8,1,0,0,0,0xc3};memcpy(mem+input.end,success,6);
memcpy(mem+0x100,input.prefix.data(),input.prefix.size());unsigned at=0x100+input.prefix.size();mem[at]=0xe9;int32_t delta=input.start-(at+5);memcpy(mem+at+1,&delta,4);
assert(!mprotect(mem,0x4000,PROT_READ|PROT_EXEC));auto function=(int(*)(unsigned,unsigned,unsigned,unsigned))(mem+0x100);
for(unsigned major=18;major<30;major++)for(unsigned minor=0;minor<12;minor++)for(unsigned term:{0U,1U})for(unsigned patch:{0U,1U,7U,999U}){
bool expected=term==0&&(input.candidate?(major==27&&minor==2&&patch==0):((major==25&&minor>=6)||(input.archive&&major==24&&minor==6)));
assert(function(major,minor,term,patch)==int(expected));count++;}
munmap(mem,0x4000);}
printf("PASS: %u actual OS predicate replays; Darwin 27.2.0 accepted, old/future/unterminated rejected in the GG-only companions\n",count);}
'''.replace('INPUTS',',\n'.join(emitted))
    # The new exact type string is reached by the original RIP-relative LEA.
    image=roots['candidate'][IMPOSTOR];fn,body=image.function('_installTahoeDescriptorCompatibility')
    import struct
    found=0
    for at in range(len(body)-6):
        if body[at:at+3]==b'\x48\x8d\x35':
            target=fn+at+7+struct.unpack_from('<i',body,at+3)[0]
            try:found+=image.read(target,len(PASS_NEW)+1)==PASS_NEW+b'\0'
            except ValueError:pass
    if found!=1:raise ValueError('new exact RenderPass type reference missing')
    with tempfile.TemporaryDirectory(prefix='xe-os-guards-') as name:
        p=Path(name);(p/'test.cpp').write_text(cpp)
        subprocess.run(['clang++','-std=c++17','-fsanitize=address,undefined',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
        subprocess.run([str(p/'test')],check=True)
    print('PASS: new exact RenderPass type pointer retained; native size check is a separate host API probe')

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--original',type=Path,required=True)
    cli.add_argument('--candidate',type=Path,required=True)
    try:build(cli.parse_args())
    except (OSError,ValueError) as error:cli.exit(1,f'STOP: {error}\n')
