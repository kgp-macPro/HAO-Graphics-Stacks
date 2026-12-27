#!/usr/bin/env python3
"""Register a prepared offline GPU role/assembly; reuse identical registrations.

Never builds an image or writes EFI, a hardware disk, a snapshot or boot state.
All existing destinations are checked before any registration write.
"""
import argparse
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prepare_assembly as prepare


def register(a):
    hao, role, review = (p.expanduser().resolve() for p in (a.hao, a.gpu_role, a.review))
    require = prepare.require
    pin = subprocess.check_output(['git', '-C', str(hao), 'rev-parse', 'HEAD'], text=True).strip()
    require(pin == prepare.PIN, 'HAO source revision differs')
    record = json.loads((review / 'review.json').read_text())
    for key in ('target_name', 'patch_set'):
        require(re.fullmatch(r'[A-Za-z0-9_-]+', record.get(key, '')) is not None,
                'invalid prepared recipe label: ' + key)
    name = record['new_assembly']
    require(re.fullmatch(r'[A-Za-z0-9_-]+-uhd630-26B131\.json', name) is not None,
            'unexpected prepared assembly name')
    require(record['role_row'] == prepare.ROW and record['role_hash'] == prepare.ROLE_HASH,
            'prepared GPU role identity differs')
    spec = importlib.util.spec_from_file_location('zbook_registration_lock', hao / 'pipeline/lock.py')
    lock = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lock)
    require(lock.row_sha256(str(role), without=('build.json',)) == prepare.ROLE_HASH,
            'source GPU role content hash differs')
    for path, key in ((hao / 'pipeline/targets' / (record['target_name'] + '.json'), 'target_sha256'),
                      (hao / 'pipeline/sets' / (record['patch_set'] + '.txt'), 'patch_set_sha256')):
        require(prepare.sha(path) == record[key], 'original recipe changed since preparation: ' + str(path))
    source_assembly = review / name
    derived = json.loads(source_assembly.read_text())
    require(derived['target'] == record['target_name'] and derived['patch_set'] == record['patch_set']
            and derived['golden_build'] == '26B131' and derived['donor_build'] == '25G342'
            and derived['inputs']['extensions'] == prepare.ROW,
            'prepared assembly selection differs')
    if 'prepared_assembly_sha256' in record:
        require(prepare.sha(source_assembly) == record['prepared_assembly_sha256'],
                'prepared assembly changed since review')
    if 'prepared_role_row_sha256' in record:
        require(prepare.sha(review / prepare.ROW) == record['prepared_role_row_sha256'],
                'prepared role row changed since review')
    if 'base_assembly' in record:
        require(prepare.sha(record['base_assembly']) == record['base_assembly_sha256'],
                'original assembly changed since preparation')
    efi = Path(record['efi_reference']) if 'efi_reference' in record else None
    if efi:
        require(prepare.digest(prepare.efi_inventory(efi)) == record['efi_inventory_sha256_after'],
                'working EFI reference changed since preparation')

    artifact = hao / 'store/artifacts/zbook-uhd630-extensions'
    row = hao / 'pipeline/inputs/golden/26B131' / prepare.ROW
    assembly = hao / 'pipeline/assemblies' / name
    destinations = ((artifact, 'role'), (row, 'row'), (assembly, 'assembly'))
    actions = []
    for path, kind in destinations:
        require(not path.is_symlink(), 'registration destination is a symlink: ' + str(path))
        if not path.exists():
            actions.append((path, kind, 'create'))
            continue
        if kind == 'role':
            require(path.is_dir() and lock.row_sha256(str(path), without=('build.json',)) == prepare.ROLE_HASH,
                    'existing GPU role differs; preserved: ' + str(path))
        elif kind == 'assembly':
            require(json.loads(path.read_text()) == derived,
                    'existing assembly differs; preserved: ' + str(path))
        else:
            lines = [line.split('#', 1)[0].split() for line in path.read_text().splitlines()
                     if line.strip() and not line.lstrip().startswith('#')]
            require(len(lines) == 1 and len(lines[0]) == 2, 'existing row has an unexpected format')
            value, stored = lines[0]
            stored = Path(stored).expanduser()
            if not stored.is_absolute():
                stored = hao / stored
            require(value == prepare.ROLE_HASH and stored.resolve() == artifact
                    and tuple(lock.without(str(row.parent), row.name)) == ('build.json',),
                    'existing role row differs; preserved: ' + str(path))
        actions.append((path, kind, 'reuse'))

    for path, kind, action in actions:
        print(action.upper() + ':', path)
    if a.dry_run:
        print('PASS: registration check only; no files written')
        return
    for path, kind, action in actions:
        if action == 'reuse':
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        if kind == 'role':
            with tempfile.TemporaryDirectory(prefix='.zbook-role-', dir=path.parent) as temp:
                staged = Path(temp) / 'role'
                subprocess.run(['/usr/bin/ditto', str(role), str(staged)], check=True, capture_output=True)
                require(lock.row_sha256(str(staged), without=('build.json',)) == prepare.ROLE_HASH,
                        'copied GPU role hash differs')
                require(not path.exists(), 'registration appeared concurrently; rerun to inspect it')
                staged.rename(path)
        else:
            source = review / prepare.ROW if kind == 'row' else source_assembly
            with path.open('xb') as stream:
                stream.write(source.read_bytes())
    subprocess.run([sys.executable, '-I', '-B', str(hao / 'pipeline/lock.py'), 'path',
                    str(row.parent), prepare.ROW], check=True, capture_output=True)
    if efi:
        require(prepare.digest(prepare.efi_inventory(efi)) == record['efi_inventory_sha256_after'],
                'working EFI changed during registration')
    print('PASS: GPU role/row/assembly registered or identically reused; EFI unchanged')
    print('Assembly:', assembly)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('hao', 'gpu-role', 'review'):
        parser.add_argument('--' + key, type=Path, required=True)
    parser.add_argument('--dry-run', action='store_true')
    try:
        register(parser.parse_args())
    except (OSError, ValueError, RuntimeError, KeyError, subprocess.CalledProcessError) as error:
        raise SystemExit('STOP: ' + str(error))
