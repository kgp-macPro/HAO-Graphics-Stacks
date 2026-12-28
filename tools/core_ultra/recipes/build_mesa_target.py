import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from environment import *
"""Build the pinned Intel ANV target and a separate CPU-only test shim."""
from pathlib import Path
import os,subprocess,re

env.update(CC='/usr/bin/clang',CXX='/usr/bin/clang++',OBJC='/usr/bin/clang',MACOSX_DEPLOYMENT_TARGET='26.0')
pc=w/'out/sdk-pc';pc.mkdir(exist_ok=True)
header=(Path(env['SDKROOT'])/'usr/include/expat.h').read_text()
version='.'.join(re.search(r'#\s*define XML_'+n+r'_VERSION\s+(\d+)',header).group(1) for n in ('MAJOR','MINOR','MICRO'))
(pc/'expat.pc').write_text('Name: expat\nDescription: pinned Apple SDK Expat\nVersion: '+version+'\nLibs: -lexpat\nCflags:\n')
env['PKG_CONFIG_LIBDIR']=str(w/'out/prefix/lib/pkgconfig')+':'+str(pc)
native=w/'out/native-target.ini';native.write_text("[binaries]\ncmake = 'false'\nllvm-config = 'false'\n")
args=['meson','setup',str(w/'out/build-mesa-target'),str(w/'inputs/mesa'),'--native-file',str(native),'--prefix='+str(w/'out/prefix'),'--libdir=lib']
opts={'buildtype':'release','b_ndebug':'true','vulkan-drivers':'intel','gallium-drivers':'','platforms':'','tools':'drm-shim','llvm':'disabled',
 'mesa-clc':'system','precomp-compiler':'auto','opengl':'false','gles1':'disabled','gles2':'disabled','egl':'disabled','glx':'disabled',
 'glvnd':'disabled','gbm':'disabled','vulkan-layers':'','build-tests':'false','expat':'enabled','zstd':'disabled','libunwind':'disabled',
 'lmsensors':'disabled','valgrind':'disabled','xlib-lease':'disabled','gallium-rusticl':'false','video-codecs':''}
args+=['-D'+k+'='+v for k,v in opts.items()]
for cmd in (args,['ninja','-j12','-C',str(w/'out/build-mesa-target')],['meson','install','-C',str(w/'out/build-mesa-target')]):subprocess.run(cmd,env=env,check=True)
