#!/usr/bin/env python3
"""Verify offline GPU payloads and optionally compare an independent build."""
import argparse,importlib.util,json,sys
from pathlib import Path
from assemble_intel_family import tree,digest,sha,KEXTS,RBA


def verify(root,reference=None,hao=None,families=None):
 result={}
 row_lock=None
 if hao:
  spec=importlib.util.spec_from_file_location('hao_verify_lock',hao/'pipeline/lock.py')
  row_lock=importlib.util.module_from_spec(spec);spec.loader.exec_module(row_lock)
 for family in (families or KEXTS):
  candidate=root/family;m=json.loads((candidate/'manifest.json').read_text())
  actual=tree(candidate/'payload/gpu')
  if m['family']!=family or actual!=m['entries'] or digest(actual)!=m['payload_sha256']:
   raise ValueError('payload inventory differs: '+family)
  if row_lock and m.get('hao_row_sha256')!=row_lock.row_sha256(str(candidate/'payload/gpu')):
   raise ValueError('HAO payload row hash differs: '+family)
  overlay=candidate/'renderbox-overlay'
  if sha(overlay/'manifest.json')!=m['renderbox_manifest_sha256']:raise ValueError('RenderBox manifest differs: '+family)
  rb=json.loads((overlay/'manifest.json').read_text())
  if len(rb['files'])!=4:raise ValueError('RenderBox file count differs')
  for relative,item in rb['files'].items():
   if sha(overlay/'files'/relative)!=item['sha256'] or sha(candidate/'payload/gpu'/relative)!=item['sha256']:
    raise ValueError('RenderBox overlay and GPU payload differ: '+family)
  if m.get('renderbox_shader_entries')!=109 or m['relative_load_path_errors']:
   raise ValueError('RenderBox entry count or Metal load paths differ')
  if set(m['renderbox_pci_ids'])&{'8086:1902','8086:1906','8086:190b','8086:190e','8086:5902','8086:5906',
                                 '8086:8a5b','8086:8a5d','8086:8a70','8086:8a71'}:
   raise ValueError('unsupported GT1 device in helper allowlist')
  for name,kext in m['kernel_kexts'].items():
   if not kext['binary_sha256']:raise ValueError('missing kernel program: '+name)
  if reference:
   before=json.loads((reference/family/'manifest.json').read_text())
   if before['entries']!=actual:raise ValueError('independent rebuild differs: '+family)
   if before['renderbox_manifest_sha256']!=m['renderbox_manifest_sha256']:raise ValueError('independent RenderBox rebuild differs: '+family)
  result[family]={'payload_sha256':m['payload_sha256'],'renderbox_manifest_sha256':m['renderbox_manifest_sha256'],
                  'hao_row_sha256':m.get('hao_row_sha256'),
                  'entries':len(actual),'mach_o_files':m['signatures']['mach_o_files'],
                  'verified_code_objects':m['signatures']['complete_code_objects'],
                  'independent_rebuild_matches':bool(reference)}
 return result

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True)
 p.add_argument('--reference',type=Path);p.add_argument('--report',type=Path);p.add_argument('--hao',type=Path)
 p.add_argument('--family',choices=tuple(KEXTS),action='append');a=p.parse_args()
 try:
  result=verify(a.root,a.reference,a.hao,a.family);text=json.dumps(result,indent=2,sort_keys=True)+'\n'
  if a.report:a.report.write_text(text)
  print(text,end='')
 except (OSError,ValueError,KeyError) as e:sys.exit(str(e))
