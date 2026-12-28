import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from environment import *
from pathlib import Path
import subprocess,re,os,json,hashlib
a=s/'lib/Mesa/src/amd/addrlib';o=b/'addrlib';o.mkdir(parents=True,exist_ok=True)
inc=[a/'inc',a/'src',a/'src/core',s/'src',s/'lib/Mesa/include',s/'lib/Mesa/src']+[a/'src/chip'/x for x in ['gfx9','r800','gfx10','gfx11','gfx12']]
flags=['-std=c++17','-O2','-fPIC','-fvisibility=hidden','-mmacosx-version-min=26.0','-DHAVE_TSERVER=1','-DADDR_FASTCALL=','-DLITTLEENDIAN_CPU','-DADDR_ALLOW_SIMD=1','-DDEBUG=0','-isysroot',str(sdk),*['-I'+str(p) for p in inc]]
sources=[a/f for f in re.findall(r"'([^']+\.cpp)'",(a/'meson.build').read_text())]+[s/'tools/metal/native/RDNA3Layout.cpp'];objects=[]
for src in sources:
 obj=o/(src.parent.name+'-'+src.stem+'.o');sig=obj.with_suffix('.sha256');h=hashlib.sha256(src.read_bytes()+repr(flags).encode()).hexdigest()
 if not obj.exists() or not sig.exists() or sig.read_text()!=h:
  subprocess.run([str(tc/'clang++'),*flags,'-c',str(src),'-o',str(obj)],check=True);sig.write_text(h)
 objects.append(obj)
lib=o/'libhaoGfx11Addr.a';subprocess.run(['/usr/bin/libtool','-static','-o',str(lib),*[str(p) for p in objects]],check=True)
(o/'build.json').write_text(json.dumps({'status':'BUILT_NATIVE_ADDRLIB2','mesa':'f5cb8ee032adabef599ae892ec4e42d796b84da9','source_count':len(sources),'library_sha256':hashlib.sha256(lib.read_bytes()).hexdigest()},indent=2)+'\n')
print('Built actual AMD AddrLib v2 and GFX11 adapter:',len(sources),'source files')
