import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from environment import *
"""Relocate the downloaded tools inside this private workspace only."""
from pathlib import Path
import subprocess,re,json,os
root=w/'inputs/macports-root/opt/local'
llvm=root/'libexec/llvm-20'
changed=[]
for p in root.rglob('*'):
 if p.is_symlink() or not p.is_file():continue
 if p.suffix in ('.pc','.cmake'):
  t=p.read_text();p.write_text(t.replace('/opt/local',str(root)));continue
 with p.open('rb') as f:magic=f.read(4)
 if magic!=b'\xcf\xfa\xed\xfe':continue
 if p.parent.name=='bin' and p.name not in ('llvm-config','opt','clang','clang-20','llvm-as','llvm-dis'):continue
 deps=subprocess.check_output(['otool','-L',str(p)],text=True)
 args=['install_name_tool']
 for dep in re.findall(r'^\s+(/[^\n]+?) \(compatibility',deps,re.M):
  if dep.startswith('/opt/local/'):
   target=str(root)+dep[len('/opt/local'):]
  elif dep.startswith(str(root)+'/'):
   target=dep
  else:continue
  if not Path(target).exists():raise ValueError('Missing actual dependency: '+target)
  args+=['-change',dep,'@loader_path/'+os.path.relpath(target,p.parent)]
 if len(args)==1:continue
 subprocess.run([*args,str(p)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
 subprocess.run(['codesign','-f','-s','-',str(p)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
 changed.append(str(p.relative_to(w)))
(w/'out/build-tool-relocation.json').write_text(json.dumps(changed,indent=2)+'\n')
print('Relocated',len(changed),'private build tools/libraries')
print(subprocess.check_output([str(llvm/'bin/llvm-config'),'--version','--prefix','--libdir'],text=True))
