import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from environment import *

import subprocess,json,re

def run(cmd):subprocess.run(list(map(str,cmd)),env=env,check=True)
def cmake(n,s,opts):
 b=w/'out'/('build-'+n)
 run(['cmake','-S',s,'-B',b,'-G','Ninja','-DCMAKE_BUILD_TYPE=Release','-DCMAKE_INSTALL_PREFIX='+str(w/'out/vulkan-prefix'),*opts]);run(['cmake','--build',b,'--parallel','8']);run(['cmake','--install',b])
cmake('vulkan-headers',w/'inputs/Vulkan-Headers',[])
cmake('vulkan-loader',w/'inputs/Vulkan-Loader',['-DVULKAN_HEADERS_INSTALL_DIR='+str(w/'out/vulkan-prefix'),'-DBUILD_TESTS=OFF','-DBUILD_WERROR=OFF'])
run([w/'out/rust/bin/cargo','build','--release','--locked','--manifest-path',w/'source/translator/wrapper/Cargo.toml','--target-dir',w/'out/xlate-target'])
p=w/'out/xlate-target/release/libnvmtl_translate.dylib'
exports=subprocess.check_output(['nm','-gU',str(p)],text=True)
required=sorted(set(re.findall(r'dlsym\(h, \"(nvmtl_[^\"]+)\"', (w/'source/plugin/NVMTLLibraryLoad.m').read_text())))
if len(required)!=17:raise ValueError('carrier translator API set changed')
if any('_'+n+'\n' not in exports for n in required):raise ValueError('translator C API missing')
(w/'out/translator-api-check.json').write_text(json.dumps({'status':'PASS','required':required})+'\n')
