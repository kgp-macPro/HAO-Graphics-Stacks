import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from environment import *
import os,subprocess,shutil,plistlib,json,hashlib
proof=w/'kc-proof';proof.mkdir()
root=proof/'root';sle=root/'System/Library/Extensions';sle.mkdir(parents=True,exist_ok=True)
src=Path(cfg['native_root'])/'System/Library/Extensions'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def info(p):
 for q in (p/'Contents/Info.plist',p/'Info.plist'):
  if q.is_file():return q,plistlib.loads(q.read_bytes())
 raise ValueError('Missing Info.plist '+str(p))
index={}
for p in src.rglob('*.kext'):
 try:index[info(p)[1]['CFBundleIdentifier']]=p
 except (OSError,ValueError,KeyError):pass
payload=w/'candidate/payload'
if payload.exists():
 local={p.name:p for folder in ('kernel','optional-panel') for p in (payload/folder).glob('*.kext')}
else:
 local={'XeGfx.kext':w/'source/out/XeGfx.kext',
 'XeGfxAccel.kext':w/'out/kexts/XeGfxAccel/26/XeGfxAccel.kext',
 'XeGfxAGDC.kext':w/'out/kexts/XeGfxAGDC/XeGfxAGDC.kext',
 'XeGfxIntelFB.kext':w/'out/kexts/XeGfxIntelFB/XeGfxIntelFB.kext',
 'NMIntelFB.kext':w/'out/kexts/NMIntelFB/NMIntelFB.kext'}
if len(local)!=5:raise ValueError('five actual candidate kernel modules required')
pending=[]
for p in local.values():pending+=list(info(p)[1].get('OSBundleLibraries',{}))
providers={}
while pending:
 bid=pending.pop()
 if bid in providers:continue
 if bid=='com.apple.kernel':continue
 if bid not in index:raise ValueError('Actual native provider missing '+bid)
 p=index[bid];providers[bid]=p
 pending+=list(info(p)[1].get('OSBundleLibraries',{}))
copied=set()
for p in providers.values():
 # Copy a whole outer kext when its selected dependency is a nested plugin.
 top=src/p.relative_to(src).parts[0]
 if top in copied:continue
 copied.add(top);subprocess.run(['/bin/cp','-cR',str(top),str(sle/top.name)],check=True)
for name,p in local.items():
 subprocess.run(['/usr/bin/codesign','--verify','--deep','--strict',str(p)],check=True)
 subprocess.run(['/bin/cp','-cR',str(p),str(sle/name)],check=True)
k=root/'System/Library/Kernels/kernel';k.parent.mkdir(parents=True,exist_ok=True)
shutil.copyfile(Path(cfg['native_root'])/'System/Library/Kernels/kernel',k)
if sha(k)!='3c9317518535791503970fbec322b9bba70e91f3a233536205ccd77b047ffc83':raise ValueError('native 26B131 kernel differs')
for name in ('kmutil','kcbuilder.dylib'):shutil.copyfile(Path(cfg['kc_tools'])/name,proof/name)
shutil.copyfile(HERE/'macho.py',proof/'macho.py')
shutil.copyfile(HERE/'private_kc.py',proof/'CHECK-PRIVATE-KC.py')
(proof/'kmutil').chmod(0o755)
sv=root/'System/Library/CoreServices/SystemVersion.plist';sv.parent.mkdir(parents=True,exist_ok=True)
shutil.copyfile(Path(cfg['native_root'])/'System/Library/CoreServices/SystemVersion.plist',sv)
sys.path.insert(0,str(proof));from macho import uuid
expected={info(p)[1]['CFBundleIdentifier']:uuid((p/'Contents/MacOS'/info(p)[1]['CFBundleExecutable']).read_bytes()) for p in local.values()}
(proof/'expected-members.json').write_text(json.dumps(expected,indent=2)+'\n')
explicit=[str(p.relative_to(src)) for bid,p in providers.items() if not bid.startswith('com.apple.kpi.')]
(proof/'providers.json').write_text(json.dumps(sorted(explicit),indent=2)+'\n')
pins={str(p.relative_to(proof)):sha(p) for p in sorted(proof.rglob('*')) if p.is_file() and not p.is_symlink() and p.name not in ('pins.json',)}
(proof/'pins.json').write_text(json.dumps(pins,indent=2)+'\n')
print('Prepared private native 26B131 fixture:',len(providers),'declared provider IDs,',len(local),'exact experimental modules')
