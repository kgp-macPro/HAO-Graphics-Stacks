#!/usr/bin/env python3
"""Verify two independent complete candidate builds, then compare payloads."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from check import check


def compare(a,b):
    left,right=check(a.resolve()),check(b.resolve())
    for key in ('candidate','family','pci_id','golden_build','darwin','pins','wex_patch_sha256'):
        if left[key]!=right[key]:raise ValueError('input or target identity differs: '+key)
    mismatches=[]
    for scope,rows in left['payloads'].items():
        other=right['payloads'][scope]
        mismatches += [scope+'/'+p for p in sorted(set(rows)|set(other)) if rows.get(p)!=other.get(p)]
    if mismatches:raise ValueError('independent outputs differ: '+', '.join(mismatches[:20]))
    result={'family':left['family'],'status':'PASS','scopes':list(left['payloads']),
            'entries':sum(len(v) for v in left['payloads'].values()),
            'comparison':'complete file SHA256, file mode and symlink target; both strict signature checks passed',
            'hardware_result':False}
    print(json.dumps(result,indent=2));return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run-a',type=Path,required=True);p.add_argument('--run-b',type=Path,required=True)
    try:compare(p.parse_args().run_a,p.parse_args().run_b)
    except (OSError,ValueError,KeyError) as e:p.exit(1,'STOP: '+str(e)+'\n')
