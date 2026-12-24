#!/usr/bin/env python3
"""Read-only full inventory, mode, symlink, hash and signature check."""
import argparse
import importlib.util
import json
from pathlib import Path

here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('hao_sync_upgrade', here / 'stage_metal_sync_upgrade.py')
assert spec and spec.loader
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--record', type=Path, required=True)
p.add_argument('--container', type=Path, required=True)
p.add_argument('--which', choices=('input', 'output'), required=True)
a = p.parse_args()
record = json.loads(a.record.read_text())
expected = record[a.which + '_inventory']
found = tool.inventory(a.container)
different = [name for name in sorted(expected.keys() | found.keys())
             if expected.get(name) != found.get(name)]
for name in different:
    print('DIFF', name, 'expected', expected.get(name), 'found', found.get(name))
if different:
    raise SystemExit('STOP: complete ' + a.which + ' inventory differs')
tool.run('/usr/bin/codesign', '--verify', '--deep', '--strict', a.container)
count = sum(row['kind'] == 'file' for row in expected.values())
print('PASS:', record['target'], a.which, str(count) + '/' + str(count),
      'files; modes, symlinks and strict signature')
