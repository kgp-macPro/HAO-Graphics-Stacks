import os
from pathlib import Path
import copy,json,os,shutil,hashlib,subprocess,sys,importlib.util
W=Path(os.environ['HAO_NAVI10_WORK']);T=W/'source/tools';c=json.loads((W/'config.json').read_text());sys.path.insert(0,str(T));import build_offline_extensions_role as role
lock=role.lock_module(Path(c['hao']));EXT=Path('System/Library/Extensions')
for tag in ('a','b'):
 run=W/('run-'+tag);base=run/'role';out=run/'final-role'
 if out.exists():raise ValueError('preserve existing final role')
 subprocess.run(['/usr/bin/ditto',str(base),str(out)],check=True)
 metal=EXT/'AMDRadeonX6000MTLDriver.bundle';dest=out/'payload/extensions'/metal
 shutil.rmtree(dest);shutil.copytree(run/'full-sync/complete-bundle'/metal,dest)
 old=json.loads((base/'manifest.json').read_text());rows={r['path']:r for r in old['entries']};actual=role.inventory(out/'payload/extensions'/EXT,str(EXT));new=[]
 for name,found in sorted(actual.items()):
  prev=rows.get(name)
  if prev and all(prev.get(k)==found.get(k) for k in ('kind','size','sha256','link_target')):new.append(copy.deepcopy(prev));continue
  entry=copy.deepcopy(prev) if prev else {'role':'extensions','uid':0,'gid':0,'mtime_ns':None,'xattrs':{},'flags':'80020' if found['kind']=='file' else '80000'}
  for k in ('kind','mode','size','sha256','link_target'):entry.pop(k,None)
  entry.update(found);entry.update(metadata_source='Navi 10 Full-Sync candidate',source='navi10-731f-full-sync/'+name,transformation='private offline Full-Sync role integration');new.append(entry)
 assert rows.keys()<=actual.keys()
 m=copy.deepcopy(old);m['entries']=new;m['totals']['extensions']={'files':sum(x['kind']=='file' for x in new),'directories':sum(x['kind']=='directory' for x in new),'symlinks':sum(x['kind']=='symlink' for x in new),'regular_bytes':sum(x['size'] for x in new if x['kind']=='file')}
 changed=[name for name,found in actual.items() if not rows.get(name) or any(rows[name].get(k)!=found.get(k) for k in ('kind','size','sha256','link_target'))]
 m['navi10_full_sync']={'target_build':'26B131','pci_id':'1002:731f','base_role_sha256':json.loads((base/'build.json').read_text())['hao_role_sha256'],'source_record_sha256':role.sha(run/'full-sync/source-record.json'),'changed_paths':sorted(changed),'scope':'offline candidate only; physical hardware tests OPEN'}
 m['offline_gpu_role']['components']=role.components(out/'payload/extensions'/EXT,m['offline_gpu_role']['source_extension_roots'])
 (out/'manifest.json').write_text(json.dumps(m,indent=2,sort_keys=True)+'\n')
 h=lock.row_sha256(str(out),without=('build.json',));(out/'build.json').write_text(json.dumps({'operation':'Navi 10 Full-Sync extensions role','family':'navi10-731f','hao_role_sha256':h,'hao_hash_scope':'without build.json','manifest_sha256':role.sha(out/'manifest.json'),'status':'offline only; hardware untested'},indent=2,sort_keys=True)+'\n')
 print('PASS final role',tag,h,len(new),'entries; changes',len(changed),flush=True)
# A complete local artifact keeps the fresh-build role and both later overlay phases reviewable.
pkg=W/'candidate';pkg.mkdir()
for tag in ('a',):
 run=W/('run-'+tag)
 shutil.copytree(run/'final-role',pkg/'extensions-role',symlinks=True)
 shutil.copytree(run/'renderbox/overlay',pkg/'scoped-renderbox-overlay',symlinks=True)
 shutil.copytree(run/'full-sync/overlay',pkg/'metal-full-sync-overlay',symlinks=True)
print('PASS: complete local component candidate assembled. Nothing installed or published.')
