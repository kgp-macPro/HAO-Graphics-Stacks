#!/usr/bin/env python3
"""Read-only verification of the generated Xe payloads and strict signatures."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import inventory, sha
from targets import target
import plistlib

def check(root):
 record=json.loads((root/'candidate.json').read_text())
 selected=target(record.get('family'))
 if (record.get('candidate'),record.get('pci_id'),record.get('golden_build'),record.get('darwin'))!=(selected['candidate'],selected['pci_id'],'26B131','27.2.0'):
  raise ValueError('candidate identity differs')
 wanted={'kernel/extensions-role','kernel/efi-kexts','userspace/Library','renderbox'}
 if set(record['payloads'])!=wanted:raise ValueError('payload scope differs')
 for name,expected in record['payloads'].items():
  actual=inventory(root/name)
  if actual!=expected:
   different=[n for n in sorted(set(actual)|set(expected)) if actual.get(n)!=expected.get(n)]
   raise ValueError(f'payload differs in {name}: '+', '.join(different[:10]))
 component=json.loads((root/'renderbox/component-record.json').read_text())
 if component.get('pci_id')!=selected['pci_id']:raise ValueError('RenderBox component target differs')
 for rel in ('scoped-source/source/IntelPCIDeviceGuard.m','sync-source/IntelPCIDeviceGuard.m'):
  if 'return product == 0x'+selected['device']+';' not in (root/'renderbox'/rel).read_text():
   raise ValueError('generated independent UI device guard differs: '+rel)
 bundles=[root/'kernel/efi-kexts/WhateverXe.kext',root/'renderbox/RenderBox.framework',root/'renderbox/scoped-RenderBox.framework']
 ext=root/'kernel/extensions-role/payload/extensions/System/Library/Extensions'
 bundles += [ext/(n+'.kext') for n in ('AppleIntelTGLGraphics','AppleIntelTGLGraphicsFramebuffer','AppleIntelTGLCompat')]
 bundles += [p for p in (root/'userspace/Library/GPUBundles').iterdir() if (p/'Contents/Info.plist').is_file()]
 for name in ('AppleIntelTGLGraphics','AppleIntelTGLGraphicsFramebuffer'):
  info=plistlib.loads((ext/(name+'.kext')/'Contents/Info.plist').read_bytes())
  personalities=info.get('IOKitPersonalities',{})
  if len(personalities)!=1 or next(iter(personalities.values())).get('IOPCIPrimaryMatch','').lower()!='0x'+selected['device']+'8086':
   raise ValueError('kernel personality does not match exact target: '+name)
 for bundle in bundles:
  subprocess.run(['/usr/bin/codesign','--verify','--deep','--strict',str(bundle)],check=True,capture_output=True)
 files=record['payloads']['userspace/Library']
 if sum(v['kind']=='file' for v in files.values())!=81:raise ValueError('expected 81 userspace files')
 print('PASS: all generated payload inventories; 81 userspace files; strict code signatures')
 print('No target hardware or loaded-collection claim. No files changed.')
 return record

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--candidate',type=Path,required=True)
 try:check(p.parse_args().candidate.resolve())
 except (OSError,ValueError,KeyError,subprocess.CalledProcessError) as e:p.exit(1,'STOP: '+str(e)+'\n')
