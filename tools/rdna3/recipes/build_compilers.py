import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from environment import *
"""Build real per-chip GFX11 compilers and ISA evidence, never install them."""
import hashlib, json, os, pathlib, re, shlex, struct, subprocess
from environment import *
base=b
tool=llvm_source.parent
llvm=llvm_build
out=b/'shaders';out.mkdir()
apple=tc
def run(args,**kw):return subprocess.run(list(map(str,args)),check=True,env=env,**kw)
llvm_config=llvm/'bin/llvm-config'
assert llvm_config.is_file(), 'Finish pinned LLVM bootstrap first'
def flags(*args):
 text=subprocess.check_output([str(llvm_config),*args],text=True)
 if args==('--cxxflags',):
  # llvm-config prints unquoted include paths. Preserve workspace spaces as
  # arguments; the remaining pinned configuration flags start at -std=.
  return ['-I'+str(llvm_source/'llvm/include'),
          '-I'+str(llvm/'include'),*shlex.split(text[text.index('-std='):])]
 return shlex.split(text)
libs='amdgpu bitreader irreader passes option lto dtlto debuginfodwarf object'.split()
common=[str(apple/'clang++'),'-arch','x86_64','-mmacosx-version-min=11.0','-isysroot',str(sdk),
        '-Os',*flags('--cxxflags'),'-I'+str(llvm_source/'lld/include'),
        '-I'+str(llvm/'tools/lld/include')]
links=['-L'+str(llvm/'lib'),'-llldELF','-llldCommon',*flags('--link-static','--libs',*libs),
       *flags('--link-static','--system-libs',*libs),'-framework','IOKit']
# Only ELF LLD is needed for AMDGPU; do not build unrelated platform linkers.
driver=out/'elf-link.cpp'
driver.write_text('''#include "lld/Common/Driver.h"
#include "llvm/Support/raw_ostream.h"
LLD_HAS_DRIVER(elf)
int main(int argc,char **argv){return lld::lldMain({argv,(size_t)argc},llvm::outs(),llvm::errs(),{{lld::Gnu,&lld::elf::link}}).retCode;}
''')
linker=out/'ld.lld'
run([*common,driver,*links,'-o',linker])
metal=out/'abi.metal'
metal.write_text('''#include <metal_stdlib>
using namespace metal;
kernel void hao_add(device float *a [[buffer(0)]],device const float *b [[buffer(1)]],uint i [[thread_position_in_grid]]) {a[i]+=b[i];}
kernel void hao_tex(texture2d<float, access::read> src [[texture(0)]],texture2d<float, access::write> dst [[texture(1)]],uint2 p [[thread_position_in_grid]]) {if(p.x<src.get_width()&&p.y<src.get_height())dst.write(src.read(p),p);}
struct V {float4 p [[position]];float4 c;};
vertex V hao_vs(uint v [[vertex_id]],uint instance [[instance_id]]) {V o;o.p=float4(float(v&1),float((v>>1)&1),0,1);o.c=float4(float(instance),0.5,0.25,1);return o;}
fragment float4 hao_ps(V v [[stage_in]]) {return v.c;}
''')
# The host has Xcode's launcher but no optional Metal Toolchain. Retained
# source/release libraries provide real Apple AIR without installing a component.
release=Path(cfg['release_resources'])
native_lib=release/'rdna4.metallib';fsr_lib=release/'fsr3.metallib'
assert hashlib.sha256(native_lib.read_bytes()).hexdigest()=='df28eeb7d84d0fee2588ead2aba33fb24996bbe46fd04289e291084bdd03dfe2'
assert hashlib.sha256(fsr_lib.read_bytes()).hexdigest()=='95b86cb95baf3cf1e7212eca04501fad702b1e9be7ee04ff81ec1308616a0f3e'
copy_header=b/'ui/sync-source/rs_copy_metallib.h'
assert hashlib.sha256(copy_header.read_bytes()).hexdigest()=='f16072ed0b5e514152f57c61828914af06eb3efcc493e6b54b1ad14272284285'
copy_lib=out/'full-sync-copy.metallib'
copy_lib.write_bytes(bytes(int(b,16) for b in re.findall(r'0x([0-9a-fA-F]{2})\b',copy_header.read_text())))
records=[]
for cpu,mach in [('gfx1100',0x41),('gfx1101',0x46),('gfx1102',0x47)]:
 d=out/cpu;d.mkdir(exist_ok=True)
 rt=d/'rtlib.bc';run([llvm/'bin/clang','-x','c','-target','amdgcn-amd-amdhsa','-mcpu='+cpu,
  '-O2','-nogpulib','-ffreestanding','-emit-llvm','-c',s/'tools/metal/m3/rtlib.c','-o',rt])
 data=rt.read_bytes();hdr=d/'rtlib.h'
 hdr.write_text('#pragma once\nstatic const unsigned char kRtlib[]={\n'+
  '\n'.join(','.join(str(b) for b in data[i:i+32])+',' for i in range(0,len(data),32))+'\n};\n')
 helper=d/'air2amdgpu'
 run([*common,'-DAMDRadeonRDNA4_GEN=3',f'-DAIR2AMDGPU_DEFAULT_MCPU="{cpu}"',
  f'-DHAO_RTLIB_HEADER="{hdr}"',s/'tools/metal/m3/air2amdgpu.cpp',*links,'-o',helper])
 report=subprocess.check_output([str(helper),'--hao-target'],env=env,text=True).strip()
 assert f'generation=3 target={cpu}' in report
 run(['/usr/bin/codesign','--force','--sign','-','--signature-size','8','--timestamp=none',helper])
 run(['/usr/bin/codesign','--verify','--strict',helper])
 generated=[]
 # Compile the actual reviewed GC11 shader sources, including the WMMA port; no GPU execution.
 for shader in [s/'src/shaders'/name for name in ['vadd.cl','scale.cl','fsr1.cl','bench.cl']]:
  obj=d/(shader.stem+'.o');elf=d/(shader.stem+'.hsaco')
  run([llvm/'bin/clang','-target','amdgcn-amd-amdhsa','-mcpu='+cpu,'-x','cl','-cl-std=CL2.0',
   '-O2','-nogpulib','-c',shader,'-o',obj])
  run([linker,'-shared',obj,'-o',elf]);b=elf.read_bytes()
  assert b[:4]==b'\x7fELF' and struct.unpack_from('<H',b,18)[0]==224 and b[48]==mach
  asm=subprocess.check_output([str(llvm/'bin/llvm-objdump'),'-d','--mcpu='+cpu,str(elf)],text=True)
  assert '<unknown>' not in asm
  (d/(shader.stem+'.disasm')).write_text(asm)
  generated.append({'shader':shader.name,'machine':mach,'sha256':hashlib.sha256(b).hexdigest()})
 for name,lib,compute in [('fsr3_clear_words',fsr_lib,True),('fsr3_clear_texture',fsr_lib,True),
                          ('rdna4_clear_vertex',native_lib,False),('rdna4_clear_fragment0',native_lib,False)]:
  file=d/(name+'.bin');run([helper,lib,name,file]);b=file.read_bytes()
  if compute:
   assert b[:4]==b'\x7fELF' and b[48]==mach
  else:assert b[:4]==b'RGFX' and len(b)>32
  generated.append({'shader':name,'source_sha256':hashlib.sha256(lib.read_bytes()).hexdigest(),
    'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)})
 for name in ['rs_vs','rs_fs']:
  file=d/(name+'.bin');run([helper,copy_lib,name,file]);b=file.read_bytes()
  assert b[:4]==b'RGFX' and len(b)>32
  generated.append({'shader':name,'source':'retained Full-Sync copy library',
   'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)})
 records.append({'target':cpu,'helper_sha256':hashlib.sha256(helper.read_bytes()).hexdigest(),
  'identity':report,'outputs':generated,'physical_execution':'NOT_TESTED'})
(out/'result.json').write_text(json.dumps({'status':'PASS_OFFLINE_TRANSLATION_ONLY',
 'llvm_source_sha256':'ebe9be46fe8756d58c5b198ffad0fa2a766257add81a4dc52179bfacc7888ee6',
 'targets':records,'unported_shaders':[],
 'fresh_msl_compile':'NOT_RUN in this translator recipe: digest-pinned real AIR libraries tested',
 'hardware_draw_validated':False,'complete_display_modeset_validated':False},indent=2)+'\n')
print('PASS: real per-chip GFX11 OpenCL and Metal/AIR translation; no GPU execution or installation')
