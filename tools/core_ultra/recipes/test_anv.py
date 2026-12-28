import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from environment import *
"""CPU compiler test through the isolated Darwin noop model; hardware opens abort."""
from pathlib import Path
import os,subprocess,json,sys,shutil

packaged=sys.argv[1:]==['--package']
if sys.argv[1:] and not packaged:raise ValueError('only --package is supported')
out=w/('out/translation-tests-packaged' if packaged else 'out/translation-tests');out.mkdir(exist_ok=True)
carrier=w/'candidate/payload/data/Library/GPUBundles/HAOWTLMetal.bundle/Contents/MacOS'
driver=carrier/'libvulkan_intel.dylib' if packaged else w/'out/prefix/lib/libvulkan_intel.dylib'
shim=w/'out/prefix/lib/libintel_noop_drm_shim.dylib'
if packaged:
 out.mkdir(exist_ok=True)
 shutil.copyfile(w/'out/translation-tests/fill.spv',out/'fill.spv')
 testshim=out/shim.name;shutil.copyfile(shim,testshim)
 subprocess.run(['install_name_tool','-change',str(w/'out/prefix/lib/libdrm.2.dylib'),str(carrier/'libdrm.2.dylib'),str(testshim)],check=True)
 subprocess.run(['codesign','-f','-s','-',str(testshim)],check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 shim=testshim
 buildenv=env.copy()
 subprocess.run(['xcrun','clang','-O2','-I',str(w/'inputs/Vulkan-Headers/include'),str(HERE/'probe-copy-pipelines.c'),
  '-L',str(carrier),'-lvulkan','-framework','IOKit','-Wl,-rpath,'+str(carrier),'-o',str(out/'probe-copy-pipelines')],env=buildenv,check=True)
if not packaged:
 (out/'fill.comp').write_text('#version 450\nlayout(local_size_x=1) in; layout(set=0,binding=0) buffer B {uint v[];} b; void main(){b.v[gl_GlobalInvocationID.x]=7;}\n')
 subprocess.run([str(w/'out/glslang-prefix/bin/glslangValidator'),'-V',str(out/'fill.comp'),'-o',str(out/'fill.spv')],env=env,check=True)
 subprocess.run([str(cc),'-O2','-I',str(w/'inputs/Vulkan-Headers/include'),str(HERE/'probe-copy-pipelines.c'),'-L',str(w/'out/vulkan-prefix/lib'),'-lvulkan','-framework','IOKit','-Wl,-rpath,'+str(w/'out/vulkan-prefix/lib'),'-o',str(out/'probe-copy-pipelines')],env=env,check=True)
for spv in out.glob('*.spv'):subprocess.run([str(w/'out/spirv-tools-prefix/bin/spirv-val'),str(spv)],env=env,check=True)
icd=out/'intel-noop-test.json'
icd.write_text(json.dumps({'file_format_version':'1.0.0','ICD':{'library_path':str(driver),'api_version':'1.4.363'}},indent=2)+'\n')
env=env.copy();env.update(DYLD_INSERT_LIBRARIES=str(shim),
 VK_DRIVER_FILES=str(icd),VK_ICD_FILENAMES=str(icd),MESA_SHADER_CACHE_DISABLE='true',INTEL_STUB_GPU_DEVICE_ID='0x7d67',VK_LOADER_DEBUG='error,warn')
cmd=[str(out/'probe-copy-pipelines'),str(out/'0-vertex.spv'),str(out/'1-fragment.spv'),str(out/'fill.spv')]
p=subprocess.run(cmd,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
(w/'logs'/('arl-noop-packaged.log' if packaged else 'arl-noop-pipelines-2.log')).write_text(p.stdout)
print(p.stdout)
if p.returncode:raise SystemExit(p.returncode)
(out/'pipeline-result.json').write_text(json.dumps({'status':'PASS','packaged_runtime':packaged,'device':'SIMULATED 8086:7d67',
 'pipelines':['compute fill','actual Full-Sync BGRA8Unorm','actual Full-Sync RGBA16Float'],
 'physical_GPU_test':False,'IOServiceOpen':'aborts if called','driver_submission':'none requested by probe','output':p.stdout},indent=2)+'\n')
