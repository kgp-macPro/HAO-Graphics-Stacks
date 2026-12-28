#!/usr/bin/env python3
"""Verify private full-stack artifacts and an independent rebuild without loading them."""
import argparse
import hashlib
import json
import stat
import struct
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_candidate import check, commands, sha

BUNDLE = 'data/Library/GPUBundles/AMDRadeonRDNA4MTLDriver.bundle/Contents/'
MAIN = BUNDLE + 'MacOS/AMDRadeonRDNA4MTLDriver'
SIGNATURE = BUNDLE + '_CodeSignature/CodeResources'
HELPER = BUNDLE + 'Frameworks/libHAORingSync.dylib'
FRAMEWORK = 'system/System/Library/PrivateFrameworks/RenderBox.framework'
KERNEL = 'efi/OC/Kexts/AMDRadeonRDNA4.kext/Contents/MacOS/AMDRadeonRDNA4'
DEPENDENCY = '@loader_path/../Frameworks/libHAORingSync.dylib'


def load(path):
    return json.loads(path.read_text())


def require(condition, message):
    if not condition:
        raise ValueError(message)


def dependencies(data):
    result = []
    for cmd, off, size in commands(data):
        if cmd in (0xc, 0x80000018, 0x8000001f, 0x20, 0x80000023):
            nameoff = struct.unpack_from('<I', data, off + 8)[0]
            require(24 <= nameoff < size, 'invalid dependency field')
            raw = data[off + nameoff:off + size]
            require(b'\0' in raw, 'unterminated dependency')
            result.append((cmd, raw.split(b'\0', 1)[0].decode()))
    return result


def text_hash(data):
    sections = []
    for cmd, off, size in commands(data):
        if cmd != 0x19:
            continue
        count = struct.unpack_from('<I', data, off + 64)[0]
        require(72 + 80 * count <= size, 'truncated segment sections')
        for i in range(count):
            sec = off + 72 + 80 * i
            names = tuple(data[sec + j:sec + j + 16].split(b'\0', 1)[0] for j in (0, 16))
            if names != (b'__text', b'__TEXT'):
                continue
            length = struct.unpack_from('<Q', data, sec + 40)[0]
            start = struct.unpack_from('<I', data, sec + 48)[0]
            require(start + length <= len(data), 'text section out of bounds')
            sections.append(hashlib.sha256(data[start:start + length]).hexdigest())
    require(len(sections) == 1, 'exactly one executable text section required')
    return sections[0]


def verify_overlay(root, candidate, volume, expected):
    record = load(root / 'manifest.json')
    require(set(record['files']) == expected, 'overlay file set differs: ' + root.name)
    actual = {p.relative_to(root / 'files').as_posix() for p in (root / 'files').rglob('*') if p.is_file()}
    require(actual == expected, 'overlay contains unlisted/missing files: ' + root.name)
    for name, row in record['files'].items():
        source = candidate / 'payload' / volume / name
        target = root / 'files' / name
        require(not source.is_symlink() and not target.is_symlink(), 'overlay file is a symlink')
        require(sha(source) == row['sha256'] == sha(target), 'overlay content differs: ' + name)
        require(f'{stat.S_IMODE(source.stat().st_mode):04o}' == row['mode'] ==
                f'{stat.S_IMODE(target.stat().st_mode):04o}', 'overlay mode differs: ' + name)
        require(row['owner'] == 'root:wheel', 'overlay owner differs')
        require(row['flags'] == ([] if volume == 'data' else ['restricted']), 'overlay flags differ')
    return sha(root / 'manifest.json')


def main(args):
    require(not args.report.exists(), 'preserve existing qualification reports')
    core, full, rebuilt = args.core, args.components / 'candidate', args.rebuild / 'candidate'
    for candidate in (core, full, rebuilt):
        check(candidate)
    base = {r['path']: r for r in load(core / 'manifest.json')['entries']}
    final = {r['path']: r for r in load(full / 'manifest.json')['entries']}
    independent = load(rebuilt / 'manifest.json')
    require(load(full / 'manifest.json') == independent, 'independent payload manifests differ')
    require(set(base) <= set(final), 'base payload entries removed')
    changed = sorted(p for p in base if base[p] != final[p])
    require(changed == sorted((MAIN, SIGNATURE)), 'unexpected changes to base payload')
    added = sorted(set(final) - set(base))
    ancestors = {str(p) for p in Path(FRAMEWORK).parents if str(p) != '.'}
    require(all(p == HELPER or p == FRAMEWORK or p.startswith(FRAMEWORK + '/') or p in ancestors
                for p in added), 'unexpected added payload path')
    require(HELPER in added and FRAMEWORK in added, 'required components missing')
    old, new = (core / 'payload' / MAIN).read_bytes(), (full / 'payload' / MAIN).read_bytes()
    require(struct.unpack_from('<I', old, 12)[0] == struct.unpack_from('<I', new, 12)[0] == 8,
            'native Metal carrier must remain MH_BUNDLE')
    require(dependencies(new) == dependencies(old) + [(0x80000018, DEPENDENCY)],
            'dependency order/content changed beyond one Full-Sync weak load')
    require(text_hash(old) == text_hash(new), 'native Metal executable instructions changed')
    require(sha(core / 'payload' / KERNEL) == sha(full / 'payload' / KERNEL), 'linked kernel changed')
    require((core / 'kernel-link-proof.json').read_bytes() == (full / 'kernel-link-proof.json').read_bytes(),
            'native kernel proof changed')
    metadata = load(args.components / 'component-record.json')
    require(sha(core / 'manifest.json') == metadata['base_candidate_manifest_sha256'], 'base identity differs')
    require(sha(full / 'payload' / HELPER) == metadata['sync_helper_sha256'], 'sync helper identity differs')
    require(sha(full / 'payload' / FRAMEWORK / 'Versions/A/rbfix.dylib') == metadata['scoped_helper_sha256'],
            'scoped helper identity differs')
    for name, digest in metadata['native_resources'].items():
        require(sha(full / 'payload' / FRAMEWORK / 'Versions/A/Resources' / name) == digest,
                'native resource identity differs: ' + name)
    rb = 'System/Library/PrivateFrameworks/RenderBox.framework/Versions/A/'
    overlays = {}
    for folder, volume, names, key in (
        ('system-first-overlay', 'system', {rb + n for n in ('RenderBox', 'rbfix.dylib', 'Resources/default.metallib', '_CodeSignature/CodeResources')}, 'scoped-first'),
        ('system-update-overlay', 'system', {rb + n for n in ('RenderBox', 'rbfix.dylib', '_CodeSignature/CodeResources')}, 'scoped-update'),
        ('data-sync-update', 'data', {p.removeprefix('data/') for p in (MAIN, SIGNATURE, HELPER)}, 'data-sync'),
    ):
        overlays[key] = verify_overlay(args.components / folder, full, volume, names)
        require(overlays[key] == metadata['overlay_manifest_sha256'][key], 'recorded overlay identity differs')
        require(overlays[key] == sha(args.rebuild / folder / 'manifest.json'), 'rebuilt overlay differs')
    result = {
        'status': 'PASS', 'candidate_manifest_sha256': sha(full / 'manifest.json'),
        'independent_payload_entries_identical': len(final), 'changed_existing_paths': changed,
        'added_paths': added, 'carrier_type': 'MH_BUNDLE', 'carrier_text_sha256': text_hash(new),
        'only_added_dependency': DEPENDENCY, 'linked_kernel_unchanged_sha256': sha(full / 'payload' / KERNEL),
        'native_kernel_proof_unchanged': True, 'overlay_manifest_sha256': overlays,
        'scope': 'offline file/signature/integration proof; no loading, installation or hardware test',
    }
    args.report.write_text(json.dumps(result, indent=2) + '\n')
    print('PASS: independent full-stack builds identical; only intended System/Data additions; EFI/kernel unchanged')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('core', 'components', 'rebuild', 'report'):
        parser.add_argument('--' + name, type=Path, required=True)
    try:
        main(parser.parse_args())
    except (OSError, ValueError, KeyError, struct.error) as error:
        parser.exit(1, 'STOP: ' + str(error) + '\n')
