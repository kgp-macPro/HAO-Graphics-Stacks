#!/usr/bin/env python3
"""Read-only GPU inventory/signature check, including the explicit compiler variant."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from finalize_kaby_gpu import verify


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--role',type=Path,required=True)
    p.add_argument('--system',type=Path,default=Path('/'))
    p.add_argument('--require-compiler-fix',action='store_true',
                   help='require the pre-KC compiler/LLVM correction for a fresh image')
    a=p.parse_args()
    try:
        report=verify(a.role.resolve(),a.system.resolve(),a.require_compiler_fix)
        report['scope']='on-disk GPU only; loaded collections and hardware require separate checks'
        print(json.dumps(report,indent=2))
    except (OSError,ValueError,KeyError,subprocess.CalledProcessError) as e:
        p.exit(1,'STOP: '+str(e)+'\n')
