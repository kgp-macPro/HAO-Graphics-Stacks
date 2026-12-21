#!/usr/bin/env python3
"""Stage a three-file update from a built card candidate and the booted framework.

This writes a new local HAO overlay only. It does not patch the System volume,
select a snapshot, or change the candidate's GPU guard.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

FRAMEWORK = Path('/System/Library/PrivateFrameworks/RenderBox.framework')
VERSION = Path('Versions/A')
PREFIX = Path('System/Library/PrivateFrameworks/RenderBox.framework') / VERSION
CHANGED = {'RenderBox', 'rbfix.dylib', '_CodeSignature/CodeResources'}
FOUR = CHANGED | {'Resources/default.metallib'}
VARIANTS = {'rx6800xt', 'shared-navi21', 'navi23-73ff', 'polaris-67xx', 'vega10-687f'}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(*argv):
    return subprocess.run(argv, check=True, capture_output=True, text=True).stdout


def files(root):
    return {str(p.relative_to(root)): sha(p) for p in root.rglob('*')
            if p.is_file() and not p.is_symlink()}


def copy_framework(source, destination):
    destination.mkdir()
    for path in sorted(source.rglob('*')):
        target = destination / path.relative_to(source)
        if path.is_symlink():
            target.symlink_to(os.readlink(path))
        elif path.is_dir():
            target.mkdir(exist_ok=True)
        elif path.is_file():
            shutil.copyfile(path, target)
            target.chmod(path.stat().st_mode & 0o777)
        else:
            raise ValueError(f'Unexpected framework item: {path}')


def stage(candidate, variant, output):
    if output.exists() or output.is_symlink():
        raise ValueError('Choose a new, nonexistent output directory')
    if run('/usr/bin/sw_vers', '-buildVersion').strip() != '26B131':
        raise ValueError('Boot the Golden Gate 26B131 test installation first')
    record = json.loads((candidate / 'source-record.json').read_text())
    if record.get('variant') != variant or record.get('profile') != 'status':
        raise ValueError('Candidate variant/profile does not match this update')
    if record.get('x299_status_profile_sha256') != (
            'd7ae907b2e1f17e2a7312f106f48a2dd47e3f72330c59eac81c71c9825ee239b'):
        raise ValueError('Candidate was not built from the reviewed scoped profile')
    manifest = json.loads((candidate / 'overlay/manifest.json').read_text())
    entries = manifest.get('files', {})
    if set(entries) != {str(PREFIX / name) for name in FOUR}:
        raise ValueError('Expected exactly four RenderBox candidate files')
    for relative, entry in entries.items():
        if sha(candidate / 'overlay/files' / relative) != entry['sha256']:
            raise ValueError(f'Candidate file hash changed: {relative}')
    helper = candidate / 'overlay/files' / PREFIX / 'rbfix.dylib'
    run('/usr/bin/codesign', '--verify', '--strict', helper)
    current = FRAMEWORK / VERSION
    if not (current / 'rbfix.dylib').is_file():
        raise ValueError('Installed RenderBox helper missing; use the full candidate first')
    if '@loader_path/rbfix.dylib' not in run('/usr/bin/otool', '-L', current / 'RenderBox'):
        raise ValueError('Installed RenderBox does not load rbfix.dylib')
    run('/usr/bin/codesign', '--verify', '--strict', '--deep', FRAMEWORK)
    if sha(current / 'Resources/default.metallib') != entries[str(PREFIX / 'Resources/default.metallib')]['sha256']:
        raise ValueError('Installed shader resource differs from the built candidate')
    before = files(current)
    with tempfile.TemporaryDirectory(prefix='.renderbox-postinstall-', dir=output.parent) as tmp:
        temp = Path(tmp)
        copied = temp / 'RenderBox.framework'
        copy_framework(FRAMEWORK, copied)
        staged = copied / VERSION
        shutil.copyfile(helper, staged / 'rbfix.dylib')
        (staged / 'rbfix.dylib').chmod(0o755)
        run('/usr/bin/codesign', '--force', '--sign', '-', '--timestamp=none', copied)
        run('/usr/bin/codesign', '--verify', '--strict', '--deep', copied)
        after = files(staged)
        if before.keys() != after.keys():
            raise ValueError('Framework file list changed unexpectedly')
        changed = {p for p in before if before[p] != after[p]}
        if not changed <= CHANGED or 'rbfix.dylib' not in changed:
            raise ValueError(f'Unexpected framework changes: {sorted(changed)}')
        overlay = temp / 'overlay'
        output_manifest = {
            'format': 1, 'pack': f'{variant}-scoped-renderbox-26b131-candidate',
            'phase': 'live-capable', 'files': {},
        }
        for name in sorted(CHANGED):
            source = staged / name
            relative = str(PREFIX / name)
            destination = overlay / 'files' / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, destination)
            mode = '0644' if name == '_CodeSignature/CodeResources' else '0755'
            destination.chmod(int(mode, 8))
            output_manifest['files'][relative] = {
                'sha256': sha(source), 'mode': mode,
                'owner': 'root:wheel', 'flags': ['restricted'],
            }
        (overlay / 'manifest.json').write_text(json.dumps(output_manifest, indent=2) + '\n')
        (temp / 'before-sha256.json').write_text(
            json.dumps({p: before[p] for p in sorted(CHANGED)}, indent=2) + '\n')
        shutil.move(str(overlay), str(output))
        shutil.copyfile(temp / 'before-sha256.json', output / 'before-sha256.json')
    print(f'Staged three-file {variant} update: {output}')
    print('No System file or boot snapshot changed')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--candidate', type=Path, required=True, help='built output of stage_navi21_renderbox.py')
    parser.add_argument('--variant', choices=sorted(VARIANTS), required=True)
    parser.add_argument('--output', type=Path, required=True, help='new local overlay directory')
    args = parser.parse_args()
    try:
        stage(args.candidate, args.variant, args.output)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
