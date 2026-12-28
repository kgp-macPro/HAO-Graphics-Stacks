import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from environment import *

import subprocess,tarfile,shutil,json

def run(cmd):subprocess.run(list(map(str,cmd)),env=env,check=True)
def cmake(name,source,options):
 b=w/'out'/('build-'+name)
 run(['cmake','-S',source,'-B',b,'-G','Ninja','-DCMAKE_BUILD_TYPE=Release','-DCMAKE_C_COMPILER='+str(cc),'-DCMAKE_CXX_COMPILER='+str(cc)+'++',*options])
 run(['cmake','--build',b,'--parallel','8']);run(['cmake','--install',b])
py=w/'out/python'
if not py.exists():run([cfg['python'],'-m','venv',py])
run([py/'bin/python','-m','pip','install','meson==1.9.1','packaging==26.3','Mako==1.4.3','PyYAML==6.0.3','MarkupSafe==3.0.4','cmake==4.1.3','ninja==1.13.0'])
archives=json.loads((HERE/'archives.json').read_text())['archives']
for spec in archives:
 archive=w/'downloads'/spec['filename']
 if spec['filename'].endswith('.tbz2'):
  dest=w/'inputs/macports-root';dest.mkdir(exist_ok=True)
  run(['/usr/bin/tar','-xf',archive,'-C',dest])
 else:
  dest=w/'inputs/rust-archives';dest.mkdir(exist_ok=True)
  run(['/usr/bin/tar','-xf',archive,'-C',dest])
  folder=dest/spec['filename'].removesuffix('.tar.xz')
  component=next(x for x in folder.iterdir() if x.is_dir() and x.name.startswith(('rustc','rust-std','cargo')))
  shutil.copytree(component,w/'out/rust',dirs_exist_ok=True)
run([cfg['python'],'-I','-B',HERE/'recipes/relocate_build_tools.py'])
run(['meson','setup',*(['--reconfigure'] if (w/'out/build-pkgconf/meson-private/coredata.dat').exists() else []),w/'out/build-pkgconf',w/'inputs/pkgconf','--prefix='+str(w/'out/toolprefix'),'-Dbuildtype=release'])
run(['ninja','-j8','-C',w/'out/build-pkgconf']);run(['meson','install','-C',w/'out/build-pkgconf'])
link=w/'out/toolprefix/bin/pkg-config'
if not link.exists():link.symlink_to('pkgconf')
llvm=w/'inputs/macports-root/opt/local/libexec/llvm-20'
cmake('glslang',w/'inputs/glslang',['-DCMAKE_INSTALL_PREFIX='+str(w/'out/glslang-prefix'),'-DENABLE_OPT=OFF','-DBUILD_TESTING=OFF','-DGLSLANG_TESTS=OFF'])
cmake('spirv-llvm',w/'inputs/SPIRV-LLVM-Translator',['-DCMAKE_INSTALL_PREFIX='+str(w/'out/spirv-prefix'),'-DLLVM_DIR='+str(llvm/'lib/cmake/llvm'),'-DLLVM_EXTERNAL_SPIRV_HEADERS_SOURCE_DIR='+str(w/'inputs/SPIRV-Headers'),'-DLLVM_SPIRV_INCLUDE_TESTS=OFF','-DLLVM_SPIRV_INCLUDE_LIBSPIRV_DIS=OFF','-DBUILD_SHARED_LIBS=ON','-DLLVM_LINK_LLVM_DYLIB=ON','-DCMAKE_INSTALL_RPATH='+str(llvm/'lib')])
cmake('spirv-tools',w/'inputs/SPIRV-Tools',['-DCMAKE_INSTALL_PREFIX='+str(w/'out/spirv-tools-prefix'),'-DSPIRV-Headers_SOURCE_DIR='+str(w/'inputs/SPIRV-Tools-Headers'),'-DSPIRV_SKIP_TESTS=ON','-DSPIRV_WERROR=OFF'])
opts={k:'disabled' for k in ('intel','amdgpu','radeon','nouveau','vmwgfx','omap','exynos','tegra','vc4','etnaviv','cairo-tests','man-pages','valgrind')}
opts.update(tests='false',**{'install-test-programs':'false'})
run(['meson','setup',*(['--reconfigure'] if (w/'out/build-drm/meson-private/coredata.dat').exists() else []),w/'out/build-drm',w/'inputs/drm','--prefix='+str(w/'out/prefix'),'--libdir=lib','-Dbuildtype=release',*['-D'+k+'='+v for k,v in opts.items()]])
run(['ninja','-j8','-C',w/'out/build-drm']);run(['meson','install','-C',w/'out/build-drm'])
