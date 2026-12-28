import os
from pathlib import Path
import json,subprocess,sys,os
W=Path(os.environ['HAO_NAVI10_WORK']);T=W/'source/tools';c=json.loads((W/'config.json').read_text());py=c['python']
def run(cmd,name):
 with (W/'logs'/(name+'.log')).open('w') as f:r=subprocess.run(list(map(str,cmd)),env=dict(os.environ,DEVELOPER_DIR=c['developer'],SDKROOT=c['sdk']),stdout=f,stderr=subprocess.STDOUT)
 if r.returncode:raise SystemExit('STOP: '+name+'; see '+str(W/'logs'/(name+'.log')))
 print('PASS:',name,flush=True)
a=json.loads((W/'run-a/role/build.json').read_text());b=json.loads((W/'run-b/role/build.json').read_text());assert a['hao_role_sha256']==b['hao_role_sha256'];assert a['manifest_sha256']==b['manifest_sha256']
e={'navi10-731f':{'matching':True,'differences':[],'run_a_hash':a['hao_role_sha256'],'manifest_sha256':a['manifest_sha256']}}
(W/'source/evidence/offline-extensions-roles-26b131.json').write_text(json.dumps(e,indent=2)+'\n')
for tag in ('a','b'):
 out=W/('run-'+tag)
 run([py,'-B',T/'stage_family_ringsync_trial.py','--family','navi10-731f','--role',out/'role','--kit',c['base_kit'],'--hao',c['hao'],'--clang',c['clang'],'--sdk',c['sdk'],'--out',out/'ring-intermediate'],'run-'+tag+'-ring-intermediate')
ra=json.loads((W/'run-a/ring-intermediate/source-record.json').read_text());rb=json.loads((W/'run-b/ring-intermediate/source-record.json').read_text());assert ra['output_hashes']==rb['output_hashes'];assert ra['input_hashes']==rb['input_hashes']
p=T/'metal_sync_inputs.json';d=json.loads(p.read_text());ref=d['targets']['navi23-73ff'].copy();ref.update(baseline='fresh independent offline Navi 10 731f role and non-installed ring carrier',input_hashes=ra['output_hashes'],role_sha256=a['hao_role_sha256']);d['targets']['navi10-731f']=ref;p.write_text(json.dumps(d,indent=2,sort_keys=True)+'\n')
for tag in ('a','b'):
 out=W/('run-'+tag)
 run([py,'-B',T/'stage_metal_sync_upgrade.py','--target','navi10-731f','--input',out/'ring-intermediate/complete-bundle'/ref['container'],'--kit',c['kit'],'--clang',c['clang'],'--sdk',c['sdk'],'--out',out/'full-sync'],'run-'+tag+'-full-sync')
ra=json.loads((W/'run-a/full-sync/source-record.json').read_text());rb=json.loads((W/'run-b/full-sync/source-record.json').read_text())
for field in ('output_hashes','output_inventory','overlay_manifest_sha256','derived_source_sha256'):assert ra[field]==rb[field],field
print('PASS: independent Navi 10 Full-Sync outputs match exactly; no deployment')
