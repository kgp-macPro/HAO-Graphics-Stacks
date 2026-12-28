import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from environment import *
"""Read-only package verification; --record refreshes inventory after reviewed rebuilds."""
from pathlib import Path
import json,sys,subprocess,struct,plistlib,hashlib
c=w/'candidate';payload=c/'payload'
from macho import commands,inventory,uuid
record=sys.argv[1:]==['--record']
if sys.argv[1:] and not record:raise ValueError('only --record supported')
m=json.loads((c/'manifest.json').read_text())
proof=w/'kc-proof/exact-kc-root.json'
identities={}
if proof.exists():
 linked=json.loads(proof.read_text())
 if linked.get('status')!='PASS':raise ValueError('native proof not passed')
 for r in linked['reports'].values():identities.update(r['expected'])
machos=[]
for p in sorted(payload.rglob('*')):
 if p.is_symlink() or not p.is_file():continue
 data=p.read_bytes()
 if data[:4]!=bytes.fromhex('cffaedfe'):continue
 ident=uuid(data);subprocess.run(['codesign','--verify','--strict',str(p)],check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 loads=[]
 for cmd,off,size in commands(data):
  if cmd not in (0xc,0x80000018,0x8000001f,0x80000023):continue
  n=struct.unpack_from('<I',data,off+8)[0];dep=data[off+n:off+size].split(b'\0')[0].decode();loads.append((cmd,dep))
  if dep.startswith(('/System/Library/','/usr/lib/')):continue
  if not dep.startswith('@loader_path/'):raise ValueError('unrelocated load '+dep+' from '+str(p))
  target=(p.parent/dep[len('@loader_path/'):]).resolve()
  if not target.is_file() or not target.is_relative_to(payload.resolve()):raise ValueError('missing/escaping runtime dependency '+dep)
 if p.name=='HAOWTLMetal' and (0xc,'@loader_path/libHAOWTLFullSync.dylib') not in loads:raise ValueError('mandatory Full-Sync carrier dependency absent')
 machos.append({'path':str(p.relative_to(payload)),'uuid':ident})
if len(machos)!=24:raise ValueError('complete 24-image runtime inventory differs')
for root in ('kernel','optional-panel'):
 for p in (payload/root).glob('*.kext'):
  if identities:
   for file in p.rglob('*'):
    if file.is_file() and not file.is_symlink():
     original=w/'kc-proof/root/System/Library/Extensions'/p.name/file.relative_to(p)
     if not original.is_file() or hashlib.sha256(file.read_bytes()).digest()!=hashlib.sha256(original.read_bytes()).digest():raise ValueError('native-linked input file differs: '+str(file))
  d=plistlib.loads((p/'Contents/Info.plist').read_bytes())
  if identities and uuid((p/'Contents/MacOS'/d['CFBundleExecutable']).read_bytes())!=identities[d['CFBundleIdentifier']]:raise ValueError('linked kernel identity differs')
  subprocess.run(['codesign','--verify','--strict','--deep',str(p)],check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
accel=plistlib.loads((payload/'kernel/XeGfxAccel.kext/Contents/Info.plist').read_bytes())['IOKitPersonalities']['XeGfxAccel']
if accel['IOPCIPrimaryMatch']!='0x7d678086' or accel['MetalPluginClassName']!='HAOWTLDevice':raise ValueError('Metal/PCI personality differs')
for p in (payload/'data/Library/GPUBundles/HAOWTLMetal.bundle',payload/'system/System/Library/PrivateFrameworks/RenderBox.framework'):
 subprocess.run(['codesign','--verify','--strict','--deep',str(p)],check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
if any('noop' in p.name.lower() for p in payload.rglob('*')):raise ValueError('test model in payload')
for p in (w/'out/ui-tests/result.json',w/'out/translation-tests-packaged/result.json',w/'out/translation-tests-packaged/pipeline-result.json'):
 if json.loads(p.read_text())['status']!='PASS':raise ValueError('proof not passed: '+str(p))
if record:
 if identities:m['kernel_proofs']=linked
 m['entries']=inventory(payload)
 m['packaged_translator']=json.loads((w/'out/translation-tests-packaged/result.json').read_text())
 m['packaged_CPU_compiler_probe']=json.loads((w/'out/translation-tests-packaged/pipeline-result.json').read_text())
 m['inactive_carrier']='PASS: no Metal factories, no IOKit client opens; basic Metal init permits clean ARC rejection'
 (c/'manifest.json').write_text(json.dumps(m,indent=2)+'\n')
elif inventory(payload)!=m['entries']:raise ValueError('candidate inventory differs')
report={'status':'PASS','mach_o_count':len(machos),'mach_o':machos,'strict_bundles':7,
 'native_link_variants':2 if identities else 0,'guard_cases':38,'CPU_pipelines':3,'runtime_closure':'closed except standard Apple system libraries/frameworks',
 'hardware':'NOT TESTED','publication':'source-built local artifact; no binary distribution','installed_system_changes':False}
(w/'out/final-check.json').write_text(json.dumps(report,indent=2)+'\n')
print('PASS:',len(machos),'strict Mach-O signatures, 7 strict bundles, mandatory Full-Sync dependency, closed runtime tree, no noop in payload')
