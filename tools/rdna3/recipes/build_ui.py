import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from environment import *
"""Build the actual common proof-gated RenderBox and Full-Sync. No load or installation."""
import sys,subprocess,os,json,hashlib
from pathlib import Path
ui=b/'ui'
def run(args):return subprocess.check_output([str(x) for x in args],stderr=subprocess.STDOUT,env=env,text=True)
def sign(p):run(['/usr/bin/codesign','--force','--sign','-','--signature-size','8','--timestamp=none',p]);run(['/usr/bin/codesign','--verify','--deep','--strict',p])
common=[tc/'clang','-arch','x86_64','-isysroot',sdk,'-mmacosx-version-min=26.0','-O2','-fblocks','-dynamiclib','-framework','Foundation','-framework','Metal','-framework','CoreFoundation','-framework','IOKit']
src=ui/'sync-source';helper=ui/'libHAORingSync.dylib'
(ui/'sync-build.log').write_text(run([*common,'-fno-objc-arc','-Wno-deprecated-declarations','-framework','IOSurface','-I',src,'-Wl,-install_name,@loader_path/../Frameworks/libHAORingSync.dylib',src/'rdna4-full-sync.m',src/'RDNA3DeviceGuard.m','-o',helper]));sign(helper)
src=ui/'scoped-source/source';rb=ui/'scoped/RenderBox.framework';adapter=rb/'Versions/A/rbfix.dylib'
(ui/'scoped-build.log').write_text(run([*common,'-fobjc-arc','-I',src,'-install_name','@loader_path/rbfix.dylib',src/'profiles/ScopedRenderBoxFix-FileProvider-20261220.m',src/'DestinationRead.m',src/'RDNA3DeviceGuard.m','-o',adapter]));sign(adapter);sign(rb)
(ui/'component-record.json').write_text(json.dumps({'status':'BUILT_KERNEL_PROOF_GATED','full_sync_sha256':hashlib.sha256(helper.read_bytes()).hexdigest(),'rbfix_sha256':hashlib.sha256(adapter.read_bytes()).hexdigest(),'source':'common RDNA3 producer protocol 1; four actual boot proofs required','hardware_execution':False},indent=2)+'\n')
print('PASS: common Scoped RenderBox and Full-Sync built and strictly signed; actual kernel boot-proof gate retained.')
