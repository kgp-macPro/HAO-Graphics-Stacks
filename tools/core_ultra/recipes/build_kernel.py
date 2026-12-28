import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from environment import *

import subprocess,json,shutil
s=w/'source'
# Regenerate only this work tree's compiler outputs; never retain an older source selection.
if (s/'out/obj').exists():shutil.rmtree(s/'out/obj')
env.update(XEGFX_OVERLAY=str(s/'xkpi'),XEGFX_SOURCE_ROOT=str(w/'inputs'),HAO_TARGET_BUILD='26B131',HAO_KCABI=str(w/'inputs/kcabi'),HAO_PRIVATE_KC=cfg['native_kc'],XEGFX_KPI_CACHE=str(w/'out/kpi-cache'),OGKM=str(w/'inputs/open-gpu-615.78.08'),OUTROOT=str(w/'out/kexts'))
def run(cmd):subprocess.run(list(map(str,cmd)),env=env,cwd=s,check=True)
run([cfg['python'],s/'harness/score.py','--obj','--json',s/'out/score.json'])
score=json.loads((s/'out/score.json').read_text())
print('PASS: all',len(score),'kernel C compilation units recorded')
# score.py records compiler failures independently from its process exit status.
if len(score)!=422 or any(x.get('ok') is False for x in (score if isinstance(score,list) else score.values()) if isinstance(x,dict)):raise ValueError('kernel compiler failure in score.json')
if (s/'out/licence.txt').read_text().strip():raise ValueError('GPL-only source/header dependency')
fw=w/'inputs/firmware';fw.mkdir(exist_ok=True)
for src,name in [('i915/mtl_guc_70.bin','mtl_guc_70.bin'),('LICENSES/LICENSE.i915','LICENSE.i915')]:shutil.copyfile(w/'inputs/linux-firmware'/src,fw/name)
env['XEGFX_FW']=str(fw)
run([cfg['python'],s/'tools/kpi_split.py'])
env['NO_LINKCHECK']='1'
run(['/bin/bash',s/'tools/link.sh'])
stubs=(s/'shim/src/stubs/xg_stubs.c').read_text()
if 'panic(' in stubs or 'STUB(' in stubs:raise ValueError('generated panic stubs remain')
for n in ('xegfxaccel','xegfxagdc','xegfxintelfb','nmintelfb'):run(['/bin/bash',s/'build'/('build_'+n+'.sh')])
for p in [s/'out/XeGfx.kext',*list((w/'out/kexts').rglob('*.kext'))]:
 run(['codesign','-f','-s','-','--timestamp=none','--signature-size','8',p]);run(['codesign','--verify','--deep','--strict',p])
