#!/usr/bin/env python3
"""Differential execution of the bounded original/new compiler-route functions.

The locked original bytes are read locally and never distributed in this source.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parent))
from macho_read import Image
from stage_userspace import ADAPTER,INPUTS,sha

def main(a):
 old=a.original/ADAPTER;new=a.candidate/ADAPTER
 if sha(old)!=INPUTS[ADAPTER]:raise ValueError('original compiler adapter differs')
 record=json.loads((a.candidate/'userspace-record.json').read_text())
 if sha(new)!=record['output_sha256'][str(ADAPTER)]:raise ValueError('candidate adapter differs')
 arrays=[]
 for name,p in [('before',old),('after',new)]:
  _,code=Image(p.read_bytes()).function('_xe_compiler_route')
  arrays.append('unsigned char '+name+'[]={'+','.join(str(b) for b in code)+'};')
 source=r'''
#include <sys/mman.h>
#include <cassert>
#include <cstring>
#include <string>
#include <cstdio>
ARRAYS
using F=int(*)(const char*);
F copy(unsigned char *code,size_t n){auto p=mmap(nullptr,4096,PROT_READ|PROT_WRITE,MAP_ANON|MAP_PRIVATE,-1,0);assert(p!=MAP_FAILED&&n<4096);memcpy(p,code,n);assert(!mprotect(p,4096,PROT_READ|PROT_EXEC));return(F)p;}
int main(){auto old=copy(before,sizeof before),now=copy(after,sizeof after);unsigned count=0;
for(unsigned major=0;major<40;major++)for(unsigned minor=0;minor<12;minor++)for(unsigned patch=0;patch<10;patch++){
 auto s=std::to_string(major)+"."+std::to_string(minor)+"."+std::to_string(patch);int expected=old(s.c_str());if(s=="27.2.0")expected=2;assert(now(s.c_str())==expected);count++;
 for(auto suffix:{"x","."," ",".0"}){auto bad=s+suffix;assert(now(bad.c_str())==old(bad.c_str()));count++;}}
for(auto s:{"","27","27.2","27.2.1","27.3.0","26.2.0","270.2.0","27.2000.0","+27.2.0","27.2.-0"}){assert(!now(s));count++;}
printf("PASS: %u compiler-route comparisons; old routes preserved, native Darwin27.2.0 added\n",count);}
'''.replace('ARRAYS','\n'.join(arrays))
 with tempfile.TemporaryDirectory(prefix='xe-compiler-route-') as name:
  d=Path(name);(d/'test.cpp').write_text(source)
  subprocess.run(['clang++','-std=c++17','-fsanitize=address,undefined',str(d/'test.cpp'),'-o',str(d/'test')],check=True)
  subprocess.run([str(d/'test')],check=True)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--original',type=Path,required=True);p.add_argument('--candidate',type=Path,required=True)
 try:main(p.parse_args())
 except (OSError,ValueError,KeyError,subprocess.CalledProcessError) as e:p.exit(1,'STOP: '+str(e)+'\n')
