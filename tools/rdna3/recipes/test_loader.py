"""Exercise the actual production code-object reader without opening a GPU."""
import sys, subprocess, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from environment import *
out=b/'checks/loader';out.mkdir()
source=Path(__file__).resolve().parents[1]/'check_loader.cpp'
subprocess.run([str(x) for x in [tc/'clang++','-std=c++17','-O1','-DAMDRadeonRDNA4_GEN=3',
    '-fsanitize=address,undefined','-isysroot',sdk,'-I',s/'src',source,s/'src/codeobj.cpp','-o',out/'loader']],check=True,env=env)
result=subprocess.check_output([str(out/'loader')],text=True,env=env)
(out/'result.json').write_text(json.dumps({'status':'PASS','actual_code_object_reader':True,
    'output':result,'hardware_execution':False},indent=2)+'\n')
print(result,end='')
