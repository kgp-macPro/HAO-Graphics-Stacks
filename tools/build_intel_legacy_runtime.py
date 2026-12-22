#!/usr/bin/env python3
"""Build HAO's guarded legacy runtime repair for Ivy Bridge or Haswell."""
import argparse, json, subprocess, sys
from pathlib import Path
from build_hd4000_driver_core import HAO_COMMIT
from intel_hd4000_oclp_base import sha

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--family",choices=("ivybridge","haswell"),required=True)
    for name in ("hao","base","out"):p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args();a.hao=a.hao.resolve();a.base=a.base.resolve()
    if subprocess.check_output(["git","-C",str(a.hao),"rev-parse","HEAD"],text=True).strip()!=HAO_COMMIT:sys.exit("HAO source commit differs")
    sys.path.insert(0,str(a.hao/"cache/metallib/lib"))
    import quad_runtime,compiler_mask
    name="AppleIntelHD4000GraphicsGLDriver.bundle" if a.family=="ivybridge" else "AppleIntelHD5000GraphicsGLDriver.bundle"
    compiler_mask.RELATIVE="System/Library/Extensions/"+name+"/Contents/MacOS/iCBE.dylib"
    relative=Path(compiler_mask.RELATIVE)
    try:
        r=quad_runtime.build(a.base/quad_runtime.RELATIVE,
           a.base/"System/Library/PrivateFrameworks/GPUCompiler.framework/Versions/3802/Libraries/libLLVM.dylib",
           a.out,59,a.base/relative)
        print(json.dumps({"family":a.family,"runtime_sha256":r["output_sha256"],"compiler_sha256":sha(a.out/relative)},indent=2))
    except (OSError,ValueError,subprocess.CalledProcessError) as e:sys.exit(str(e))
