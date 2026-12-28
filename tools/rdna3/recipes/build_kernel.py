import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from environment import *
"""Compile/sign the common survey/native-trial kernel; no kmutil/load/install."""
from pathlib import Path
import os,subprocess,json,hashlib
subprocess.run(['/usr/bin/make','-j8','GEN=3','SDK='+str(sdk),'kext'],cwd=s,env=env,check=True)
kext=s/'Build/AMDRadeonRDNA4-0.5.0-RELEASE-RDNA3/AMDRadeonRDNA4.kext'
subprocess.run(['/usr/bin/codesign','--force','--sign','-','--signature-size','8','--timestamp=none',str(kext)],env=env,check=True)
subprocess.run(['/usr/bin/codesign','--verify','--deep','--strict',str(kext)],check=True)
exe=kext/'Contents/MacOS/AMDRadeonRDNA4'
(b/'checks/kernel-build-result.json').write_text(json.dumps({'status':'PASS_PRIVATE_KERNEL_BUILD','executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'strict_signature':'PASS','activation':'mode 1 survey; explicit mode 2 native boot trial gated by compute/VM/graphics/display proofs','draw_probe':'native GFX11 shaders and lowering compiled into actual gfxDrawRun; not hardware executed','collection_link':'REQUIRES_FINAL_EXACT_UUID_LINK','installed':False},indent=2)+'\n')
