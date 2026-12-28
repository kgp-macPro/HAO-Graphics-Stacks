#!/usr/bin/env python3
"""Link the exact local trial into private native 26B131 kernel collections only."""
from pathlib import Path
import os,sys,json,subprocess,hashlib,stat
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base))
from macho import sha,members

def main():
 user=sys.argv[1:]==['--user-link']
 if sys.argv[1:] and not user:raise ValueError('only --user-link is supported')
 if os.geteuid()!=0 and not user:raise ValueError('Use --user-link for an unprivileged attempt; native ownership verification otherwise needs sudo')
 root=base/'root'
 if root.is_symlink() or root.resolve()!=root:raise ValueError('private root changed')
 pins=json.loads((base/'pins.json').read_text())
 actual={str(p.relative_to(base)) for p in root.rglob('*') if p.is_file() and not p.is_symlink() and not p.relative_to(root).parts[0].startswith('.wtl-')}
 if actual!={p for p in pins if p.startswith('root/')}:raise ValueError('private input set differs')
 for name,want in pins.items():
  p=base/name
  if not p.is_file() or p.is_symlink() or p.stat().st_nlink!=1 or sha(p)!=want:raise ValueError('private input differs: '+name)
 for p in (root,*root.rglob('*')):
  if p.is_symlink():
   if not p.resolve().is_relative_to(root):raise ValueError('escaping private link')
  elif not p.is_dir() and not p.is_file():raise ValueError('private special file')
  if os.geteuid()==0:os.chown(p,0,0,follow_symlinks=False)
 expected=json.loads((base/'expected-members.json').read_text())
 providers=json.loads((base/'providers.json').read_text())
 env=dict(os.environ);env.update(PATH='/usr/bin:/bin:/usr/sbin:/sbin',LANG='C',TMPDIR='/private/tmp')
 reports={}
 for label,fb,fbid in [('firmware','XeGfxIntelFB.kext','org.watchthelight.XeGfxIntelFB'),('panel','NMIntelFB.kext','com.nullmoth.NMIntelFB')]:
  name='.wtl-'+label+('-user-proof' if user else '-proof')
  dest=root/name
  if dest.exists():raise ValueError('preserve existing proof; prepare a new private fixture')
  dest.mkdir(mode=0o755)
  cmd=[str(base/'kmutil'),'create','-a','x86_64','--allow-missing-kdk','--no-authorization','--verbose',
   '-R',str(root),'-k',str(root/'System/Library/Kernels/kernel'),'-V','release',
   '-B','/'+name+'/BootKernelExtensions.kc','--repository',str(root/'System/Library/Extensions'),'--explicit-only']
  for rel in providers+['XeGfx.kext','XeGfxAccel.kext','XeGfxAGDC.kext',fb]:cmd+=['--bundle-path',str(root/'System/Library/Extensions'/rel)]
  p=subprocess.run(cmd+['-n','boot'],env=env,cwd=base,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
  (base/(label+('-user.log' if user else '-root.log'))).write_text(p.stdout)
  print(label,'native collection exit',p.returncode,flush=True)
  if p.returncode:raise ValueError(p.stdout[-3000:])
  kc=dest/'BootKernelExtensions.kc';found=members(kc)
  want={k:v for k,v in expected.items() if k not in ('org.watchthelight.XeGfxIntelFB','com.nullmoth.NMIntelFB') or k==fbid}
  for bid,uuid in want.items():
   if found.get(bid)!=uuid:raise ValueError('exact member absent/different: '+bid)
  reports[label]={'expected':want,'members':found,'collection_sha256':sha(kc)}
  print('PASS: exact',label,'member UUIDs linked; no driver loaded',flush=True)
 (base/('exact-kc-user.json' if user else 'exact-kc-root.json')).write_text(json.dumps({'status':'PASS','reports':reports,
  'scope':'offline native 26B131 link only; hardware untested; no installed System, EFI, Data, snapshots, security settings, boot selection or reboot changed'},indent=2)+'\n')
 print('PASS: both private link variants. No system or boot changes; no reboot.')
if __name__=='__main__':
 try:main()
 except (OSError,ValueError,KeyError) as e:sys.exit('STOP: '+str(e))
