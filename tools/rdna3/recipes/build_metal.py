import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from environment import *
"""Build the actual local GEN=3 Metal bundle; do not install or activate it."""
from pathlib import Path
import os,subprocess,shutil,re,json,hashlib
o=b/'checks/metal-build';o.mkdir(parents=True,exist_ok=True)
orig=(s/'tools/metal/native/build.sh').read_text()
orig=orig.replace('-mmacosx-version-min=13.0','-mmacosx-version-min=26.0')
orig=orig.replace('cd "$(dirname "$0")/../../.."','cd '+"'"+str(s).replace("'","'\\''")+"'")
orig=orig.replace('tools/metal/native/RDNA4JpegDecoder.mm -F', 'tools/metal/native/RDNA4JpegDecoder.mm '+"'"+str(b/'addrlib/libhaoGfx11Addr.a')+"' -F")
assert str(b/'addrlib/libhaoGfx11Addr.a') in orig
sync=b/'ui/libHAORingSync.dylib'
assert hashlib.sha256(sync.read_bytes()).hexdigest()==json.loads((b/'ui/component-record.json').read_text())['full_sync_sha256']
orig=orig.replace(' -F"$c/Frameworks"'," '-Wl,-needed_library,"+str(sync)+"' -F\"$c/Frameworks\"")
start=orig.index('xcrun -sdk macosx metal -c tools/metal/native/rdna4.metal')
end=orig.index('sh tools/package/licenses.sh bundle',start)
reference=Path(cfg['release_resources'])
expected={'rdna4.metallib':'df28eeb7d84d0fee2588ead2aba33fb24996bbe46fd04289e291084bdd03dfe2','fsr3.metallib':'95b86cb95baf3cf1e7212eca04501fad702b1e9be7ee04ff81ec1308616a0f3e'}
for name,h in expected.items():
 p=reference/name
 if not p.is_file():
  matches=list(reference.rglob(name));assert len(matches)==1,matches;p=matches[0]
 assert hashlib.sha256(p.read_bytes()).hexdigest()==h,name
 expected[name]={'path':str(p),'sha256':h}
copies='\n'.join('cp '+"'"+row['path']+"' "+'"$c/Resources/'+name+'"' for name,row in expected.items())+'\n'
copies+='cp '+"'"+str(sync)+"' "+'"$c/Frameworks/libHAORingSync.dylib"\n'
for chip in ['gfx1100','gfx1101','gfx1102']:
 helper=b/'shaders'/chip/'air2amdgpu';assert helper.is_file(),helper
 copies+='mkdir -p "$c/Helpers/'+chip+'"\ncp '+"'"+str(helper)+"' "+'"$c/Helpers/'+chip+'/air2amdgpu"\n'
orig=orig[:start]+copies+orig[end:]
license_source=reference/'Licenses/FidelityFX-SDK'
assert license_source.is_file()
license_lines='mkdir -p "$c/Resources/Licenses"\n'
for path,name in [(s/'LICENSE','LICENSE'),(s/'lib/Mesa/docs/license.rst','Mesa-license.rst'),(s/'lib/Mesa/licenses/MIT','Mesa-MIT'),(s/'lib/Mesa/src/amd/addrlib/src/addrinterface.cpp','AddrLib-source-notice.cpp'),(license_source,'FidelityFX-SDK'),(llvm_source/'llvm/LICENSE.TXT','LLVM'),(b/'ui/sync-source/UPSTREAM-LICENSE','Full-Sync-LICENSE'),(b/'ui/sync-source/UPSTREAM-NOTICE.md','Full-Sync-NOTICE.md')]:
 assert path.is_file(),path
 license_lines+='cp '+"'"+str(path)+"' "+'"$c/Resources/Licenses/'+name+'"\n'
orig=orig.replace('sh tools/package/licenses.sh bundle "$out"',license_lines)
start=orig.index('xcrun -sdk macosx metal -c tools/metal/native/probe.metal')
orig=orig[:start]+'echo "built actual local GEN=3 Metal bundle; retained hash-pinned AIR resources, no installation"\n'
# Use the explicit small deterministic signing allocation throughout this build.
orig=orig.replace('codesign -s - -f','codesign --signature-size 8 --timestamp=none -s - -f')
orig=orig.replace('for f in "$c/Frameworks/"* "$c/Helpers/"* "$c/PlugIns/"*; do','find "$c/Helpers" -type f -exec codesign --signature-size 8 --timestamp=none -s - -f {} \\;\nfor f in "$c/Frameworks/"* "$c/PlugIns/"*; do')
script=o/'build-local.sh';script.write_text(orig)
subprocess.run(['/bin/sh',str(script)],cwd=s,env=env,check=True)
bundle=s/'Build/AMDRadeonRDNA4-0.5.0-RELEASE-RDNA3/AMDRadeonRDNA4MTLDriver.bundle'
subprocess.run(['/usr/bin/codesign','--verify','--deep','--strict',str(bundle)],check=True)
loads=subprocess.check_output(['/usr/bin/otool','-L',str(bundle/'Contents/MacOS/AMDRadeonRDNA4MTLDriver')],text=True)
assert '@loader_path/../Frameworks/libHAORingSync.dylib' in loads
assert str(b) not in '\n'.join(loads.splitlines()[1:]),'No private build path may be an LC_LOAD_DYLIB dependency'
symbols=subprocess.check_output(['/usr/bin/nm','-uj',str(bundle/'Contents/MacOS/AMDRadeonRDNA4MTLDriver')],text=True)
assert '_haoGfx11Surface' not in symbols.splitlines() and '_AddrCreate' not in symbols.splitlines()
(o/'result.json').write_text(json.dumps({'status':'PASS_ACTUAL_GEN3_METAL_BUILD','bundle':str(bundle),'native_addrlib':'linked, no unresolved adapter/AddrCreate import','native_draw_lowering':'compiled in actual Metal draw method','Full_Sync':'LC_LOAD_DYLIB embedded; actual kernel boot proofs required before activation; hardware untested','per_ISA_helpers':['gfx1100','gfx1101','gfx1102'],'retained_AIR_resources':expected,'fresh_MSL_compilation':False,'installed':False,'hardware_execution':False},indent=2)+'\n')
