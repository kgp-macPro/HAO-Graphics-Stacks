import os
from pathlib import Path
import argparse,json,os,subprocess,sys
W=Path(os.environ['HAO_NAVI10_WORK']);T=W/'source/tools';c=json.loads((W/'config.json').read_text());py=c['python']
p=argparse.ArgumentParser();p.add_argument('--tag',choices=['a','b'],required=True);a=p.parse_args();out=W/('run-'+a.tag);out.mkdir(exist_ok=True)
env=dict(os.environ,DEVELOPER_DIR=c['developer'],SDKROOT=c['sdk'],CODESIGN_ALLOCATE=str(Path(c['clang']).parent/'codesign_allocate'))
def run(cmd,name):
 with (W/'logs'/('run-'+a.tag+'-'+name+'.log')).open('w') as f:r=subprocess.run(list(map(str,cmd)),env=env,stdout=f,stderr=subprocess.STDOUT)
 if r.returncode:raise SystemExit('STOP: '+name+'; see '+str(W/'logs'/('run-'+a.tag+'-'+name+'.log')))
 print('PASS:',a.tag,name,flush=True)
if not (out/'userspace/manifest.json').exists():run([py,'-I','-B',T/'navi21_overlay.py','--gpu','navi10-731f','--donor-extensions',c['donor_extensions'],'--cache',c['donor_cache'],'--extractor',Path(c['hao'])/'tools/cache-dylib/cache_dylib.py','--python',py,'--out',out/'userspace'],'userspace')
if not (out/'role/manifest.json').exists():run([py,'-B',T/'build_offline_extensions_role.py','--family','navi10-731f','--stock-role',c['stock_role'],'--input',out/'userspace','--hao',c['hao'],'--kdk',c['kdk'],'--out',out/'role'],'role')
if not (out/'renderbox/overlay/manifest.json').exists():run([py,'-B',T/'stage_amd_family_renderbox.py','--x299',c['x299'],'--variant','navi10-731f','--profile','status','--output',out/'renderbox','--build','--hao',c['hao'],'--cache',c['native_cache'],'--resources',c['native_resources']],'scoped-renderbox')
