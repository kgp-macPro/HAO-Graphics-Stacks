#!/usr/bin/env python3
"""Check the 25G342 stock role; optionally correct payload modes in a new copy.

This never changes the source role or installation modes in its manifest.
It accepts the pinned manifest, exact payload contents and directory/link
metadata only. A corrected copy must reproduce the existing HAO reference.
"""
import argparse
import json
from pathlib import Path
import stat
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_offline_extensions_role import EXT, STOCK_ROLE_HASH, inventory, lock_module, sha, verify_stock
from reconcile_kaby_staging import inside, require

MANIFEST_SHA = '052099cb216bd262d5a63572e05d08aff281d4ae261ba86857624b7775d829a4'
FILE_COUNT = 3699


def reconcile(a):
    source = a.stock_role.resolve()
    report_path = a.report.absolute()
    require(not report_path.exists() and not report_path.is_symlink(), 'report must be a new file')
    require(not inside(report_path.resolve(), source), 'report must be outside source role')
    require(not any((source / rel).is_symlink() for rel in
                    ('payload', 'payload/extensions', 'payload/extensions/System',
                     'payload/extensions/System/Library', 'payload/extensions/System/Library/Extensions')),
            'stock payload roots must be real offline directories')
    manifest_path = source / 'manifest.json'
    require(sha(manifest_path) == MANIFEST_SHA, 'stock manifest differs from the pinned 25G342 manifest')
    manifest = json.loads(manifest_path.read_text())
    rows = {item['path']: item for item in manifest['entries']}
    observed = inventory(source / 'payload/extensions' / EXT, str(EXT))
    differences = []
    modes = []
    for relative in sorted(rows.keys() | observed.keys()):
        expected, actual = rows.get(relative), observed.get(relative)
        if expected is None or actual is None:
            differences.append({'path': relative, 'reason': 'path missing or extra'})
            continue
        fields = [key for key in ('kind', 'size', 'sha256', 'link_target')
                  if expected.get(key) != actual.get(key)]
        if fields:
            differences.append({'path': relative, 'reason': 'content/kind/link differs', 'fields': fields})
        if actual['kind'] == 'file':
            if actual['mode'] != '600':
                modes.append({'path': relative, 'actual': actual['mode'], 'expected_staging_mode': '600'})
        elif actual['mode'] != expected['mode']:
            differences.append({'path': relative, 'reason': 'directory/link mode differs',
                                'expected': expected['mode'], 'actual': actual['mode']})
    count = sum(item['kind'] == 'file' for item in observed.values())
    if count != FILE_COUNT:
        differences.append({'reason': 'regular-file count differs', 'actual': count, 'expected': FILE_COUNT})
    # These are outside the installed-entry manifest but are inside HAO's row.
    # Refuse to broaden the approved 3,699-payload-file correction to them.
    for relative, expected in (('manifest.json', 0o644), ('payload', 0o755),
                               ('payload/extensions', 0o755), ('payload/extensions/System', 0o755),
                               ('payload/extensions/System/Library', 0o755)):
        actual = stat.S_IMODE((source / relative).lstat().st_mode)
        if actual != expected:
            differences.append({'path': relative, 'reason': 'non-payload staging mode differs',
                                'expected': f'{expected:04o}', 'actual': f'{actual:04o}'})
    expected_paths = {'manifest.json', 'payload', 'payload/extensions',
                      'payload/extensions/System', 'payload/extensions/System/Library'}
    expected_paths.update('payload/extensions/' + relative for relative in rows)
    for path in source.rglob('*'):
        relative = str(path.relative_to(source))
        if relative not in expected_paths and relative != 'build.json':
            differences.append({'path': relative, 'reason': 'unexpected entry in HAO hash scope'})
    lock = lock_module(a.hao.resolve())
    before = lock.row_sha256(str(source), without=('build.json',))
    result = {
        'target': 'stock Tahoe 25G342 HAO extensions role',
        'stock_manifest_sha256': MANIFEST_SHA,
        'expected_hao_role_sha256': STOCK_ROLE_HASH, 'actual_hao_role_sha256': before,
        'regular_payload_files': count, 'non_mode_differences': differences,
        'payload_mode_differences': modes,
        'mode_only_reconciliation_allowed': not differences,
        'source_role_modified': False, 'installation_manifest_modified': False,
        'installed_system_efi_snapshot_changed': False,
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(result, indent=2) + '\n')
    print('Stock payload mode differences:', len(modes), '; other differences:', len(differences))
    print('Mode-only reconciliation allowed:', 'no' if differences else 'yes')
    print('Report:', report_path)
    if a.out is None:
        print('READ-ONLY: source role and installation manifest unchanged')
        return int(bool(differences or before != STOCK_ROLE_HASH))
    require(not differences, 'stock contents or metadata differ; do not normalize; send the report')
    out = a.out.absolute()
    require(not out.exists() and not out.is_symlink(), 'output must be a new offline directory')
    require(not inside(out.resolve(), source) and not inside(source, out.resolve()),
            'output must be separate from source')
    require(not inside(report_path.resolve(), out.resolve()), 'report must be outside output')
    require(not any(inside(out.resolve(), p) for p in
                    (Path('/System'), Path('/Library'), Path('/usr'), Path('/bin'), Path('/sbin'), Path('/private/var'))),
            'offline output directory required')
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(['/usr/bin/ditto', '--rsrc', '--extattr', '--acl', str(source), str(out)],
                   check=True, capture_output=True)
    for relative, item in observed.items():
        if item['kind'] == 'file':
            (out / 'payload/extensions' / relative).chmod(0o600)
    verify_stock(out, lock)
    require(sha(out / 'manifest.json') == MANIFEST_SHA, 'installation manifest was altered')
    result.update(output_role=str(out), corrected_hao_role_sha256=STOCK_ROLE_HASH,
                  result='PASS: exact stock role hash; only regular payload staging modes corrected in separate copy')
    report_path.write_text(json.dumps(result, indent=2) + '\n')
    print(result['result'])
    return 0


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--stock-role', type=Path, required=True)
    p.add_argument('--hao', type=Path, required=True)
    p.add_argument('--report', type=Path, required=True)
    p.add_argument('--out', type=Path, help='optional new offline copy; never edit the input')
    try:
        raise SystemExit(reconcile(p.parse_args()))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        raise SystemExit('STOP: ' + str(error))
