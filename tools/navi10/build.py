#!/usr/bin/env python3
"""Build and check a two-run Navi 10 component candidate. Never install or deploy."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    paths = ('hao', 'x299', 'stock-role', 'donor-extensions', 'donor-cache',
             'native-cache', 'native-resources', 'kdk', 'base-kit', 'kit',
             'clang', 'sdk', 'developer')
    for name in paths:
        p.add_argument('--' + name, type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    out = a.out.expanduser().resolve()
    if out.exists():
        p.error('output exists; choose a fresh private output directory')
    c = {name.replace('-', '_'): str(getattr(a, name.replace('-', '_')).expanduser().resolve())
         for name in paths}
    for name, value in c.items():
        if not Path(value).exists():
            p.error('missing input: ' + name)
    if out.is_relative_to(ROOT):
        p.error('keep Apple-derived output outside the public source checkout')
    c.update(work=str(out), python=sys.executable, graphics_source=str(ROOT))
    out.mkdir(parents=True)
    (out / 'logs').mkdir()
    (out / 'source').mkdir()
    shutil.copytree(ROOT / 'tools', out / 'source/tools',
                    ignore=shutil.ignore_patterns('__pycache__'))
    shutil.copytree(ROOT / 'evidence', out / 'source/evidence')
    (out / 'config.json').write_text(json.dumps(c, indent=2, sort_keys=True) + '\n')
    env = dict(os.environ, HAO_NAVI10_WORK=str(out), DEVELOPER_DIR=c['developer'],
               SDKROOT=c['sdk'], CODESIGN_ALLOCATE=str(Path(c['clang']).parent / 'codesign_allocate'))
    scripts = out / 'source/tools/navi10'
    steps = [('build_components.py', '--tag', 'a'), ('build_components.py', '--tag', 'b'),
             ('build_full_sync.py',), ('assemble_candidate.py',), ('complete_renderbox.py',),
             ('test_helpers.py',), ('verify_candidate.py', '--work', str(out))]
    for script, *args in steps:
        subprocess.run([sys.executable, '-B', str(scripts / script), *args], env=env, check=True)
    print('PASS: complete offline Navi 10 candidate. All hardware tests OPEN.')
    print('No driver installed or loaded; no EFI, snapshot, security or boot changes.')


if __name__ == '__main__':
    main()
