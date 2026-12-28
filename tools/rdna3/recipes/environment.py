import json,os
from pathlib import Path
cfg=json.loads(Path(os.environ['HAO_RDNA3_BUILD_CONFIG']).read_text())
b=w=Path(cfg['work'])
s=Path(cfg['source'])
dev=Path(cfg['developer'])
tc=dev/'Toolchains/XcodeDefault.xctoolchain/usr/bin'
sdk=Path(cfg['sdk'])
llvm_source=Path(cfg['llvm_source'])
llvm_build=Path(cfg['llvm_build'])
env=dict(os.environ,DEVELOPER_DIR=str(dev),SDKROOT=str(sdk),PATH=str(tc)+':'+os.environ['PATH'],CODESIGN_ALLOCATE=str(tc/'codesign_allocate'),GEN='3')
