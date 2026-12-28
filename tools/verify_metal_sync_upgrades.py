#!/usr/bin/env python3
"""Verify independent synchronization builds; default to the 13 historical targets."""
import argparse
import importlib.util
import json
from pathlib import Path

def _require(ok, message):
    if not ok:
        raise ValueError(message)
here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('hao_sync_upgrade', here / 'stage_metal_sync_upgrade.py')
_require(spec and spec.loader, str('verification failed'))
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)
PHYSICAL = {'radeonvii', 'rx6800xt-mpsgraph', 'rx6900xt-mpsgraph'}

def verify(root, target):
    record = json.loads((root / 'source-record.json').read_text())
    ref = tool.REFS[target]
    _require(record['target'] == target and record['engine'] == ref['engine'], str('verification failed'))
    _require(record['input_hashes'] == ref['input_hashes'], str('verification failed'))
    _require(tool.sha(root / 'source/metal-trial.m') == record['derived_source_sha256'], str('verification failed'))
    for relative, digest in tool.engine.UPSTREAM_HASHES.items():
        if relative == 'Sources/amd_onequeue.m':
            _require(record['upstream_source_sha256'] == digest, str('verification failed'))
        else:
            local = 'UPSTREAM-' + relative.split('/')[-1] if relative.startswith('Upstream/') else relative.split('/')[-1]
            _require(tool.sha(root / 'source' / local) == digest, str((target, relative)))
    container = root / ('complete-framework' if ref['kind'] == 'renderbox' else 'complete-bundle') / ref['container']
    _require(tool.inventory(container) == record['output_inventory'], str((target, 'inventory')))
    _require(tool.hashes(container, ref) == record['output_hashes'], str((target, 'hashes')))
    tool.run('/usr/bin/codesign', '--verify', '--deep', '--strict', container)
    overlays = {}
    for folder, digest in record['overlay_manifest_sha256'].items():
        overlay = root / folder
        _require(tool.sha(overlay / 'manifest.json') == digest, str((target, 'manifest')))
        manifest = json.loads((overlay / 'manifest.json').read_text())
        expected_count = 3 if folder == 'overlay' else 4 if folder == 'post-install-overlay' else 5
        _require(len(manifest['files']) == expected_count, str('verification failed'))
        rb = ref['kind'] == 'renderbox'
        names = ('RenderBox', 'rbfix.dylib', 'libHAORingSync.dylib', '_CodeSignature/CodeResources') if rb else ('Contents/MacOS/' + Path(ref['container']).stem, 'Contents/Frameworks/libHAORingSync.dylib', 'Contents/_CodeSignature/CodeResources')
        if folder == 'first-install-overlay':
            names += ('Resources/default.metallib',)
        expected = {str(Path(ref['container']) / ('Versions/A' if rb else '') / name) for name in names}
        _require(set(manifest['files']) == expected, str((target, 'scope')))
        for path, meta in manifest['files'].items():
            payload = overlay / 'files' / path
            _require(tool.sha(payload) == meta['sha256'], str((target, path)))
            _require(format(payload.stat().st_mode & 4095, '04o') == meta['mode'], str('verification failed'))
            _require(meta['owner'] == 'root:wheel', str('verification failed'))
            _require(meta['flags'] == ref.get('overlay_flags', ['restricted']), str('verification failed'))
        overlays[folder] = {'manifest_sha256': digest, 'file_count': expected_count, 'payload': manifest['files']}
    _require(record['carrier_text_unchanged'] and record['dependencies_unchanged'], str('verification failed'))
    return {'target': target, 'carrier': ref['kind'], 'engine': ref['engine'], 'helper_sha256': record['helper_sha256'], 'input_hashes': record['input_hashes'], 'output_hashes': record['output_hashes'], 'output_inventory': record['output_inventory'], 'overlays': overlays, 'source_sha256': record['derived_source_sha256'], 'upstream_file_sha256': dict(tool.engine.UPSTREAM_HASHES), 'carrier_text_unchanged': True, 'dependencies_unchanged': True, 'hardware_result': 'not established for this output'}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('run_a', 'run_b', 'physical_a', 'physical_b', 'output'):
        p.add_argument('--' + name.replace('_', '-'), type=Path, required=True)
    p.add_argument('--radeon-reference', type=Path)
    p.add_argument('--target', choices=sorted(tool.REFS), action='append')
    a = p.parse_args()
    results = {}
    for target in a.target or sorted(t for t in tool.REFS if t != 'navi10-731f'):
        roots = (a.physical_a, a.physical_b) if target in PHYSICAL else (a.run_a, a.run_b)
        first, second = (verify(root / target, target) for root in roots)
        _require(first == second, str((target, 'independent rebuild differs')))
        first['independent_rebuild'] = 'all files, hashes, modes, symlinks and overlays identical'
        first['strict_signatures'] = 'PASS for both complete outputs'
        if target == 'radeonvii' and a.radeon_reference:
            reference = json.loads(a.radeon_reference.read_text())
            _require(first['output_hashes'] == reference['output_hashes'], str('verification failed'))
            first['hardware_result'] = '12/12 payload files equal physically tested Radeon VII XID 972053; see separate physical evidence'
        results[target] = first
        print('PASS:', target, flush=True)
    count = len(results)
    evidence = {'target_build': '26B131', 'build_host': 'Intel X299; no M1', 'engine': 'WindowServer queue + SDR/HDR ring + commit Managed sync + 25 ms completed wait', 'status': f'{count}/{count} independent offline pairs match; Radeon VII physical result is separately scoped', 'upstream': 'proshkin2019 v20; required Metal source is byte-identical to the earlier Kit', 'results': results}
    a.output.write_text(json.dumps(evidence, indent=2, sort_keys=True) + '\n')
    print(f'PASS: {count}/{count} pairs; complete signatures, modes, symlinks, hashes and exact overlay scopes')
if __name__ == '__main__':
    main()
