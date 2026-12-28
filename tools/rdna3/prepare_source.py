#!/usr/bin/env python3
"""Apply the reviewed common RDNA3 source delta to a fresh pinned checkout."""
import argparse, hashlib, json, subprocess
from pathlib import Path
KIT = Path(__file__).resolve().parent

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def verify(source):
    record = json.loads((KIT / 'source-identities.json').read_text())
    head = subprocess.check_output(['git', '-C', str(source), 'rev-parse', 'HEAD'], text=True).strip()
    if head != record['base']: raise ValueError('RX4Darwin source commit differs')
    for row in record['files']:
        path = source / row['path']
        if not path.is_file() or sha(path) != row['sha256']:
            raise ValueError('reviewed source differs: ' + row['path'])
    return record

def main(args):
    source = args.source.resolve()
    record = json.loads((KIT / 'source-identities.json').read_text())
    head = subprocess.check_output(['git', '-C', str(source), 'rev-parse', 'HEAD'], text=True).strip()
    if head != record['base']: raise ValueError('RX4Darwin source commit differs')
    if args.check:
        verify(source); print('PASS: all reviewed common RDNA3 source identities'); return
    for row in record['files']:
        path = source / row['path']
        if row['base_sha256'] is None:
            if path.exists() or path.is_symlink(): raise ValueError('new source path already exists: ' + row['path'])
        elif not path.is_file() or sha(path) != row['base_sha256']:
            raise ValueError('base source differs: ' + row['path'])
    patch = KIT / 'patches/0001-common-rdna3-26b131.patch'
    subprocess.run(['git', '-C', str(source), 'apply', '--check', str(patch)], check=True)
    subprocess.run(['git', '-C', str(source), 'apply', str(patch)], check=True)
    for row in record['files']: (source / row['path']).chmod(int(row['mode'], 8))
    verify(source)
    print('PASS: exact common RDNA3 source prepared; no build, install or driver load')

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source', type=Path, required=True)
    p.add_argument('--check', action='store_true')
    try: main(p.parse_args())
    except (OSError, ValueError, subprocess.CalledProcessError) as e: p.exit(1, 'STOP: ' + str(e) + '\n')
