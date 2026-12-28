#!/usr/bin/env python3
"""Read-only validation of the local Navi 10 component candidate; no driver load."""
from pathlib import Path
import difflib
import hashlib
import json
import os
import plistlib
import stat
import subprocess
import sys

import argparse
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--work', type=Path, required=True)
W = p.parse_args().work.resolve()
C = json.loads((W / 'config.json').read_text())
T = W / 'source/tools'
sys.path.insert(0, str(T))
import build_offline_extensions_role as role
import metal_sync_engine as engine
import verify_metal_sync_upgrades as sync_verifier

EXT = Path('System/Library/Extensions')
MTL = EXT / 'AMDRadeonX6000MTLDriver.bundle'
checks = {}


def sha(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def need(condition, message):
    if not condition:
        raise ValueError(message)


def run(*cmd):
    return subprocess.run(list(map(str, cmd)), check=True, text=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout


def tree(root):
    root = Path(root)
    result = {}
    for p in sorted(root.rglob('*')):
        rel = str(p.relative_to(root))
        item = {'mode': stat.S_IMODE(p.lstat().st_mode)}
        if p.is_symlink():
            item.update(kind='symlink', link=os.readlink(p))
        elif p.is_dir():
            item.update(kind='directory')
        else:
            item.update(kind='file', size=p.stat().st_size, sha256=sha(p))
        result[rel] = item
    return result


def overlay(root, count):
    manifest = json.loads((root / 'manifest.json').read_text())
    need(len(manifest['files']) == count, 'unexpected overlay file count')
    payload = tree(root / 'files')
    files = {p for p, r in payload.items() if r['kind'] == 'file'}
    need(files == set(manifest['files']), 'overlay has extra or missing files')
    for p, expected in manifest['files'].items():
        need(sha(root / 'files' / p) == expected['sha256'], 'overlay hash: ' + p)
        need(format(payload[p]['mode'], '04o') == expected['mode'], 'overlay mode: ' + p)
        need(expected['owner'] == 'root:wheel', 'overlay install owner: ' + p)
    return {'file_count': count, 'manifest_sha256': sha(root / 'manifest.json')}


def main():
    lock = role.lock_module(Path(C['hao']))
    role.verify_stock(Path(C['stock_role']), lock)
    need(run('git', '-C', C['hao'], 'rev-parse', 'HEAD').strip() ==
         'b3367205d7244fb4289a186cb487fea3f3a40235', 'HAO source pin differs')
    checks['stock_role'] = {'status': 'PASS', 'hao_sha256': role.STOCK_ROLE_HASH}

    # Independent extraction, signing and assembly, rather than a copied second result.
    for label in ('userspace', 'role', 'final-role'):
        need(tree(W / 'run-a' / label) == tree(W / 'run-b' / label),
             'independent trees differ: ' + label)
    for label in ('renderbox/overlay', 'full-sync/overlay'):
        need(tree(W / 'run-a' / label) == tree(W / 'run-b' / label),
             'independent overlays differ: ' + label)
    checks['independent_builds'] = {'status': 'PASS', 'matching':
        ['five-bundle userspace', 'base extensions role', 'Full-Sync extensions role',
         'four-file Scoped RenderBox overlay', 'three-file Full-Sync overlay'],
        'comparison': 'every byte, file mode, directory and symlink'}
    print('PASS: independent component trees, role trees and overlays match', flush=True)

    a = sync_verifier.verify(W / 'run-a/full-sync', 'navi10-731f')
    b = sync_verifier.verify(W / 'run-b/full-sync', 'navi10-731f')
    need(a == b, 'complete synchronization verification differs')
    checks['full_sync'] = a
    checks['full_sync']['status'] = 'PASS'

    pkg = W / 'candidate'
    for source, target in [('final-role', 'extensions-role'),
                           ('renderbox/overlay', 'scoped-renderbox-overlay'),
                           ('full-sync/overlay', 'metal-full-sync-overlay')]:
        need(tree(W / 'run-a' / source) == tree(pkg / target), 'package copy differs: ' + target)
    rb = overlay(pkg / 'scoped-renderbox-overlay', 4)
    fs = overlay(pkg / 'metal-full-sync-overlay', 3)
    rb_root = pkg / 'complete-renderbox-framework/RenderBox.framework'
    for obj in (rb_root, rb_root / 'Versions/A/rbfix.dylib'):
        run('/usr/bin/codesign', '--verify', '--strict', '--deep', obj)
    need('@loader_path/rbfix.dylib' in run('/usr/bin/otool', '-L', rb_root / 'Versions/A/RenderBox'),
         'RenderBox helper dependency absent')
    for path in json.loads((pkg / 'scoped-renderbox-overlay/manifest.json').read_text())['files']:
        name = Path(path).relative_to('System/Library/PrivateFrameworks/RenderBox.framework')
        need(sha(rb_root / name) == sha(pkg / 'scoped-renderbox-overlay/files' / path),
             'complete framework differs from overlay: ' + path)
    checks['scoped_renderbox'] = dict(status='PASS', **rb, allowlist=['1002:731f'],
        profile='corrected scoped status/FileProvider profile',
        default_metallib_sha256=sha(rb_root / 'Versions/A/Resources/default.metallib'))
    checks['packaging'] = dict(status='PASS', full_sync_overlay=fs)

    final = pkg / 'extensions-role'
    build = json.loads((final / 'build.json').read_text())
    need(sha(final / 'manifest.json') == build['manifest_sha256'], 'final manifest digest differs')
    need(lock.row_sha256(str(final), without=('build.json',)) == build['hao_role_sha256'],
         'final HAO role digest differs')
    m = json.loads((final / 'manifest.json').read_text())
    records = {r['path']: r for r in m['entries']}
    actual = role.inventory(final / 'payload/extensions' / EXT, str(EXT))
    need(len(records) == len(m['entries']) and records.keys() == actual.keys(),
         'final role entry set differs')
    staged_modes = {'files_0600': 0, 'userspace_directories_0700': 0}
    for path, observed in actual.items():
        need(all(records[path].get(k) == observed.get(k)
                 for k in ('kind', 'size', 'sha256', 'link_target')), 'role entry: ' + path)
        if records[path]['mode'] != observed['mode']:
            if (observed['kind'] == 'file' and observed['mode'] == '600' and
                    records[path]['mode'] in ('644', '755')):
                staged_modes['files_0600'] += 1
            else:
                user_roots = [str(EXT / name) for name in m['offline_gpu_role']['source_extension_roots']]
                need(observed['kind'] == 'directory' and observed['mode'] == '700' and
                     records[path]['mode'] == '755' and
                     any(path == r or path.startswith(r + '/') for r in user_roots),
                     'unexpected staging mode: ' + path)
                staged_modes['userspace_directories_0700'] += 1
    need(not m['offline_gpu_role']['removed_paths'], 'unexpected removed stock files')
    base = role.inventory(W / 'run-a/role/payload/extensions' / EXT, str(EXT))
    diffs = sorted(p for p in actual if base.get(p) != actual[p])
    content_diffs = sorted(p for p in actual if p not in base or
        any(base[p].get(k) != actual[p].get(k) for k in ('kind', 'size', 'sha256', 'link_target')))
    need(content_diffs == m['navi10_full_sync']['changed_paths'], 'Full-Sync content diff differs')
    need(all(p == str(MTL) or p.startswith(str(MTL) + '/') for p in diffs), 'unrelated role changes')
    checks['extensions_role'] = dict(status='PASS', entry_count=len(records),
        hao_role_sha256=build['hao_role_sha256'], manifest_sha256=build['manifest_sha256'],
        totals=m['totals']['extensions'], removed_paths=0, full_sync_changed_paths=content_diffs,
        full_sync_metadata_only_paths=sorted(set(diffs) - set(content_diffs)),
        staged_permissions_with_manifest_install_modes=staged_modes)

    # Check all introduced roots, not all unrelated stock extension payloads.
    roots = list(m['offline_gpu_role']['source_extension_roots']) + list(m['offline_gpu_role']['kernel_kexts'])
    strict = []
    xroot = final / 'payload/extensions' / EXT
    for name in roots:
        run('/usr/bin/codesign', '--verify', '--deep', '--strict', xroot / name)
        strict.append(name)
    for name, rec in m['offline_gpu_role']['kernel_kexts'].items():
        info_path = xroot / name / 'Contents/Info.plist'
        info = plistlib.loads(info_path.read_bytes())
        need(sha(info_path) == rec['info_sha256_before'] == rec['info_sha256_after'],
             'donor personality metadata changed: ' + name)
        need(engine.text_hash(xroot / name / 'Contents/MacOS' / info['CFBundleExecutable']) ==
             engine.text_hash(Path(C['kdk']) / EXT / name / 'Contents/MacOS' / info['CFBundleExecutable']),
             'kernel machine code changed: ' + name)
        for key in rec['personalities']:
            personality = key.split(':', 1)[1]
            need('0x731f1002' in info['IOKitPersonalities'][personality]['IOPCIMatch'].lower().split(),
                 '731f binding absent: ' + name)
    driver = xroot / 'AMDRadeonX6000MTLDriver.bundle/Contents/MacOS/AMDRadeonX6000MTLDriver'
    original = W / 'run-a/role/payload/extensions' / MTL / 'Contents/MacOS/AMDRadeonX6000MTLDriver'
    need(engine.text_hash(driver) == engine.text_hash(original), 'Metal machine code changed')
    lines = run('/usr/bin/otool', '-L', driver).splitlines()[1:]
    need(sum('@loader_path/../Frameworks/libHAORingSync.dylib' in line for line in lines) == 1,
         'Full-Sync dependency absent or duplicated')
    checks['signatures_and_donor_integrity'] = dict(status='PASS', strict_roots=strict,
        additional_renderbox_code_objects=2, kernel_personalities_unmodified=True,
        kernel_text_unmodified=True, metal_text_unmodified=True,
        metal_bundle_regular_files=len(a['output_hashes']), sync_dependency_count=1)

    for name in ('guard-result.json', 'inactive-a.json', 'inactive-b.json'):
        result = json.loads((W / 'tests' / name).read_text())
        need(result['status'] == 'PASS', 'CPU/helper test failed: ' + name)
        checks[name] = result

    checks['build_provenance'] = dict(status='PASS',
        hao_commit=run('git', '-C', C['hao'], 'rev-parse', 'HEAD').strip(),
        source_copy='source/tools', target='navi10-731f')
    report = dict(status='PASS', target_build='26B131', target='Navi 10 RX 5700 / RX 5700 XT',
        pci_id='1002:731f', donor='Tahoe 25G342', checks=checks,
        hardware_status='OPEN: no RX 5700/5700 XT tested',
        bootkc_status='No board-specific BootKC built or native kernel-link proof claimed',
        scope='offline component package; no installed System, EFI, Data, snapshots, security settings, boot selection or reboot changed; no publication by the builder')
    (W / 'offline-verification.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    print('PASS: independent final roles, Scoped RenderBox, Full-Sync, signatures, manifests, donor integrity, CPU guards and inactive helper loads')
    print(f'PASS: {len(records)} final role entries; physical hardware tests OPEN')


if __name__ == '__main__':
    main()
