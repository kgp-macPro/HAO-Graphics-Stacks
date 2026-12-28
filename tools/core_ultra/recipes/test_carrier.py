import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from environment import *

import subprocess,json
b=w/'candidate/payload/data/Library/GPUBundles/HAOWTLMetal.bundle/Contents/MacOS/HAOWTLMetal'
o=w/'out/inactive-carrier'
subprocess.run([str(cc),'-arch','x86_64','-isysroot',str(sdk),'-fobjc-arc','-fblocks',str(HERE/'test-inactive-carrier.m'),'-framework','Foundation','-framework','Metal','-framework','IOKit','-o',str(o)],env=env,check=True)
p=subprocess.run([str(o),str(b),str(w/'candidate/payload/system/System/Library/PrivateFrameworks/RenderBox.framework/Versions/A/rbfix.dylib')],env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
print(p.stdout)
if p.returncode:raise ValueError('inactive carrier test failed')
