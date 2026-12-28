#!/usr/bin/env python3
"""Portable checks of the exact published kernel admission contract and recipes."""
import ast,json,re,subprocess,tempfile,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent

def main():
 for p in HERE.rglob('*.py'):ast.parse(p.read_text(),filename=str(p))
 sources=json.loads((HERE/'sources.json').read_text())
 for name,spec in sources['sources'].items():
  assert spec['url'].startswith('https://'),name
  assert re.fullmatch('[0-9a-f]{40}',spec['commit']),name
 archives=json.loads((HERE/'archives.json').read_text())['archives']
 assert len({a['filename'] for a in archives})==len(archives)==13
 assert all(re.fullmatch('[0-9a-f]{64}',a['sha256']) for a in archives)
 driver=ast.parse((HERE/'build.py').read_text())
 for node in ast.walk(driver):
  if isinstance(node,ast.Constant) and isinstance(node.value,str) and re.fullmatch(r'[a-z_]+\.py',node.value):
   assert (HERE/node.value).exists() or (HERE/'recipes'/node.value).exists(),node.value
 patch=(HERE/'patches/0001-haowtl-26b131.patch').read_text()
 part=patch.split('+++ b/shim/include/hao_wtl_contract.hpp\n',1)[1].split('diff --git ',1)[0]
 header='\n'.join(l[1:] for l in part.splitlines() if l.startswith('+'))
 assert 'native' not in header.lower() or 'Darwin Kernel Version' in header
 code=header+"""
#include <cassert>
int main(){unsigned checks=0;
const char *v="Darwin Kernel Version 27.2.0: Wed Oct 14 23:40:09 PDT 2026; root:xnu-13432.41.4~25/RELEASE_X86_64";
for(int a=25;a<=28;a++)for(int b=0;b<=5;b++)for(int c=0;c<=2;c++)for(bool opt:{false,true}){
 assert(HaoWtl::kernelAllowed(a,b,c,v,opt)==(a==27&&b==2&&c==0&&opt));checks++;
}
assert(!HaoWtl::kernelAllowed(27,2,0,"different native build",true));
assert(HaoWtl::deviceAllowed(0x8086,0x7d67));assert(!HaoWtl::deviceAllowed(0x8086,0xa780));
for(int gt=0;gt<=1;gt++)for(int ex=0;ex<=1;ex++)for(int st=0;st<=1;st++)assert(HaoWtl::proofAllowed(gt,ex,st)==bool(gt&&ex&&st));
return checks==144?0:1;}
"""
 code='#include <initializer_list>\n'+code
 with tempfile.TemporaryDirectory(prefix='hao-wtl-contract-') as d:
  d=Path(d);(d/'test.cpp').write_text(code)
  subprocess.run([shutil.which('c++') or 'clang++','-std=c++17',str(d/'test.cpp'),'-o',str(d/'test')],check=True)
  subprocess.run([str(d/'test')],check=True)
 print('PASS: Python recipes, exact source/archive pins and 144 native kernel admission combinations plus device/probe checks')
if __name__=='__main__':main()
