import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from environment import *
"""Build Mesa's real CPU shader tools using private pinned dependencies."""
from pathlib import Path
import os,subprocess,tempfile,json,sys

llvm=w/'inputs/macports-root/opt/local/libexec/llvm-20'
record=w/'out/llvm-tool-alias.json'
if record.exists():
 alias=Path(json.loads(record.read_text())['path'])
 if not alias.is_symlink() or alias.resolve()!=llvm.resolve():raise ValueError('private LLVM alias differs')
else:
 base=Path(tempfile.mkdtemp(prefix='hao-wtl-tools-',dir='/private/tmp'))
 alias=base/'llvm20';alias.symlink_to(llvm,target_is_directory=True)
 record.write_text(json.dumps({'path':str(alias),'target':str(llvm)},indent=2)+'\n')
for name,target in [('spirv',w/'out/spirv-prefix'),('spirvtools',w/'out/spirv-tools-prefix'),('drm',w/'out/prefix')]:
 link=alias.parent/name
 if not link.exists():link.symlink_to(target,target_is_directory=True)
 if not link.is_symlink() or link.resolve()!=target.resolve():raise ValueError('private tool alias differs')
 for pc in (target/'lib/pkgconfig').glob('*.pc'):
  pc.write_text(pc.read_text().replace('prefix='+str(target),'prefix='+str(link)))
wrapper=w/'out/toolprefix/bin/llvm-config'
wrapper.write_text('#!'+sys.executable+'\nimport subprocess,sys\nr=subprocess.run('+repr([str(llvm/'bin/llvm-config')])+'+sys.argv[1:],stdout=subprocess.PIPE,text=True)\nprint(r.stdout.replace('+repr(str(llvm))+','+repr(str(alias))+'),end="")\nsys.exit(r.returncode)\n')
wrapper.chmod(0o755)
native=w/'out/native-llvm.ini'
native.write_text("[binaries]\nllvm-config = "+repr(str(wrapper))+"\ncmake = 'false'\n")
env.pop('MACOSX_DEPLOYMENT_TARGET',None)
env['CC']='/usr/bin/clang';env['CXX']='/usr/bin/clang++'
env['PKG_CONFIG_PATH']=':'.join(str(p) for p in (w/'out/spirv-prefix/lib/pkgconfig',w/'out/spirv-tools-prefix/lib/pkgconfig'))
env['PKG_CONFIG_LIBDIR']=str(w/'out/prefix/lib/pkgconfig')
args=['meson','setup',str(w/'out/build-mesa-host'),str(w/'inputs/mesa'),'--native-file',str(native),'--prefix='+str(w/'out/mesa-host'),
 '-Dbuildtype=release','-Dmesa-clc=enabled','-Dinstall-mesa-clc=true','-Dllvm=enabled','-Dshared-llvm=enabled',
 '-Dc_link_args=-Wl,-rpath,'+str(alias/'lib'),'-Dcpp_link_args=-Wl,-rpath,'+str(alias/'lib')]
for n,v in {'vulkan-drivers':'','gallium-drivers':'','platforms':'','opengl':'false','gles1':'disabled','gles2':'disabled',
 'egl':'disabled','glx':'disabled','glvnd':'disabled','vulkan-layers':'','tools':'','build-tests':'false','expat':'disabled',
 'zstd':'disabled','libunwind':'disabled','lmsensors':'disabled','valgrind':'disabled','xlib-lease':'disabled','gallium-rusticl':'false'}.items():args+=['-D'+n+'='+v]
for cmd in (args,['ninja','-j8','-C',str(w/'out/build-mesa-host')],['meson','install','-C',str(w/'out/build-mesa-host')]):
 subprocess.run(cmd,env=env,check=True)
tool=w/'out/mesa-host/bin/mesa_clc'
rpath=str(alias.parent/'spirv/lib')
load=subprocess.check_output(['otool','-l',str(tool)],text=True)
if rpath not in load:subprocess.run(['install_name_tool','-add_rpath',rpath,str(tool)],check=True)
subprocess.run(['codesign','-f','-s','-',str(tool)],check=True)
subprocess.run([str(tool),'--help'],env=env,check=True)
