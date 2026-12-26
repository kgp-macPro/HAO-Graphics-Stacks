#!/usr/bin/env python3
"""Compare a Kaby candidate, optionally make a mode-only corrected offline copy.

No installed System, input candidate, EFI, BootKC or snapshot is written.
File contents must match the pinned reference before a copy can be made.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
REFERENCE_GPU_SHA = 'd061919117924d36e78b88a8238c95923e4f4d512df99e760eb592f3812161eb'
REFERENCE_RB_SHA = '9d550ab09ef5ca8c5435dd0a8a7b7331a90277f521d87b664e1621e31aa489da'
HAO_PIN = 'b3367205d7244fb4289a186cb487fea3f3a40235'


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def require(ok, text):
    if not ok:
        raise ValueError(text)


def inventory(root):
    records = {}
    for path in sorted(root.rglob('*')):
        relative = str(path.relative_to(root))
        item = {'mode': f'{stat.S_IMODE(path.lstat().st_mode):04o}'}
        if path.is_symlink():
            item.update(kind='symlink', target=os.readlink(path))
        elif path.is_dir():
            item.update(kind='directory')
        elif path.is_file():
            item.update(kind='file', sha256=sha(path))
        else:
            raise ValueError('unsupported file kind: ' + relative)
        records[relative] = item
    return records


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def differences(wanted, actual):
    result = []
    for relative in sorted(wanted.keys() | actual.keys()):
        left, right = wanted.get(relative), actual.get(relative)
        if left == right:
            continue
        fields = sorted(set(left or {}) | set(right or {}))
        result.append({'path': relative,
                       'fields': [key for key in fields if (left or {}).get(key) != (right or {}).get(key)],
                       'expected': left, 'actual': right})
    return result


def inside(path, parent):
    return path == parent or path.is_relative_to(parent)


def run(a):
    candidate = a.candidate.resolve()
    report_path = a.report.absolute()
    require(candidate.name == 'kaby', 'candidate directory must be named kaby')
    require(not (candidate / 'payload').is_symlink()
            and not (candidate / 'payload/gpu').is_symlink(),
            'candidate payload roots must be real offline directories')
    require(not report_path.exists() and not report_path.is_symlink(), 'report must be a new file')
    require(not inside(report_path.resolve(), candidate), 'report must be outside the input candidate')
    reference_dir = ROOT / 'intel-reference'
    gpu_ref = reference_dir / 'kaby-gpu-manifest.json'
    rb_ref = reference_dir / 'kaby-scoped-renderbox-manifest.json'
    require(sha(gpu_ref) == REFERENCE_GPU_SHA and sha(rb_ref) == REFERENCE_RB_SHA,
            'reference JSON file hash differs')
    expected = json.loads(gpu_ref.read_text())
    expected_rb = json.loads(rb_ref.read_text())
    manifest_path = candidate / 'manifest.json'
    rb_path = candidate / 'renderbox-overlay/manifest.json'
    manifest = json.loads(manifest_path.read_text())
    rb = json.loads(rb_path.read_text())
    actual = inventory(candidate / 'payload/gpu')
    self_consistent = (actual == manifest['entries'] and digest(actual) == manifest['payload_sha256']
                       and sha(rb_path) == manifest['renderbox_manifest_sha256'])
    entries = differences(expected['entries'], actual)
    rb_diff = differences(expected_rb['files'], rb['files'])
    derived = {'entries', 'payload_sha256', 'hao_row_sha256', 'renderbox_manifest_sha256'}
    other_keys = [key for key in sorted(expected.keys() | manifest.keys())
                  if key not in derived and expected.get(key) != manifest.get(key)]
    rb_payload_diff = []
    for relative, item in expected_rb['files'].items():
        for label, root in (('overlay', candidate / 'renderbox-overlay/files'),
                            ('gpu', candidate / 'payload/gpu')):
            path = root / relative
            if not path.is_file() or path.is_symlink() or sha(path) != item['sha256']:
                rb_payload_diff.append({'container': label, 'path': relative,
                                        'actual_sha256': sha(path) if path.is_file() else None,
                                        'expected_sha256': item['sha256']})
    content_changes = [row for row in entries if row['fields'] != ['mode']]
    symlink_modes = [row for row in entries if (row['expected'] or {}).get('kind') == 'symlink']
    only_modes = (self_consistent and not content_changes and not symlink_modes
                  and not other_keys and not rb_diff and not rb_payload_diff
                  and sha(rb_path) == REFERENCE_RB_SHA)
    report = {
        'input_candidate': str(candidate), 'input_self_consistent': self_consistent,
        'expected_gpu_payload_sha256': expected['payload_sha256'],
        'actual_gpu_payload_sha256': digest(actual),
        'gpu_differences': entries, 'gpu_non_mode_differences': content_changes,
        'gpu_other_metadata_differences': other_keys,
        'renderbox_manifest_differences': rb_diff,
        'renderbox_payload_differences': rb_payload_diff,
        'expected_renderbox_manifest_sha256': REFERENCE_RB_SHA,
        'actual_renderbox_manifest_sha256': sha(rb_path),
        'mode_only_reconciliation_allowed': only_modes,
        'input_or_installed_system_modified': False,
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2) + '\n')
    print('GPU differing paths:', len(entries), '; non-mode differences:', len(content_changes))
    print('Scoped RenderBox differing files:', len(rb_diff), '; payload differences:', len(rb_payload_diff))
    print('Mode-only reconciliation allowed:', 'yes' if only_modes else 'no')
    print('Report:', report_path)
    if a.out is None:
        print('READ-ONLY: no candidate or manifest was changed')
        return 0 if not entries and only_modes else 1
    require(only_modes, 'content, metadata or RenderBox differs; send the report and both original manifests')
    out = a.out.absolute()
    require(out.name == 'kaby' and not out.exists() and not out.is_symlink(),
            'output must be a new directory named kaby')
    require(not inside(out.resolve(), candidate) and not inside(candidate, out.resolve()),
            'output must be separate from input')
    protected = (Path('/System'), Path('/Library'), Path('/usr'), Path('/bin'), Path('/sbin'), Path('/private/var'))
    require(not any(inside(out.resolve(), p) for p in protected), 'offline output directory required')
    require(not inside(report_path.resolve(), out.resolve()), 'report must be outside output')
    hao = a.hao.resolve() if a.hao else None
    require(hao is not None, '--hao is required to verify the corrected HAO row')
    pin = subprocess.check_output(['git', '-C', str(hao), 'rev-parse', 'HEAD'], text=True).strip()
    require(pin == HAO_PIN, 'HAO source revision differs')
    spec = importlib.util.spec_from_file_location('hao_kaby_mode_lock', hao / 'pipeline/lock.py')
    lock = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lock)
    out.parent.mkdir(parents=True, exist_ok=True)
    # Some universal GPU archive signatures use extended attributes. Native
    # ditto preserves those; Python copytree on macOS does not. Reverify all
    # signatures below without resigning or changing any payload bytes.
    subprocess.run(['/usr/bin/ditto', '--rsrc', '--extattr', '--acl', str(candidate), str(out)],
                   check=True, capture_output=True)
    for relative, item in expected['entries'].items():
        if item['kind'] != 'symlink':
            (out / 'payload/gpu' / relative).chmod(int(item['mode'], 8))
    corrected = inventory(out / 'payload/gpu')
    require(corrected == expected['entries'], 'corrected inventory does not match reference')
    row_hash = lock.row_sha256(str(out / 'payload/gpu'))
    require(row_hash == expected['hao_row_sha256'], 'corrected HAO row still differs')
    # Verify all 16 Mach-O files and all nine complete code containers again.
    macho_count = 0
    code = []
    import plistlib
    for relative, item in corrected.items():
        path = out / 'payload/gpu' / relative
        if item['kind'] == 'file' and path.read_bytes()[:4] in (b'\xcf\xfa\xed\xfe', b'\xca\xfe\xba\xbe', b'\xca\xfe\xba\xbf'):
            subprocess.run(['/usr/bin/codesign', '--verify', '--strict', str(path)],
                           check=True, capture_output=True)
            macho_count += 1
        if item['kind'] == 'directory' and path.suffix in ('.framework', '.kext', '.bundle', '.xpc', '.plugin'):
            info = path / ('Resources/Info.plist' if path.suffix == '.framework' else 'Contents/Info.plist')
            if info.is_file():
                exe = plistlib.loads(info.read_bytes()).get('CFBundleExecutable')
                main = path / exe if exe and path.suffix == '.framework' else path / 'Contents/MacOS' / str(exe)
                if exe and main.is_file():
                    subprocess.run(['/usr/bin/codesign', '--verify', '--deep', '--strict', str(path)],
                                   check=True, capture_output=True)
                    code.append(str(path.relative_to(out / 'payload/gpu')))
    require(macho_count == 16 and len(code) == 9, 'signature inventory differs')
    manifest.update(entries=corrected, payload_sha256=digest(corrected), hao_row_sha256=row_hash)
    require(manifest == expected, 'corrected GPU manifest metadata still differs')
    (out / 'manifest.json').write_text(json.dumps(manifest, indent=2, sort_keys=True) + '\n')
    input_lock = json.loads((out / 'inputs.lock.json').read_text())
    input_lock.update(gpu_payload_sha256=digest(corrected), hao_row_sha256=row_hash,
                      payload_entries=len(corrected), renderbox_manifest_sha256=REFERENCE_RB_SHA)
    (out / 'inputs.lock.json').write_text(json.dumps(input_lock, indent=2, sort_keys=True) + '\n')
    (out / 'gpu_payload.row').write_text('# Intel family GPU build variant; board-specific image integration required.\n'
                                        + row_hash + ' ' + str(out / 'payload/gpu') + '\n')
    report.update(output_candidate=str(out), corrected_gpu_payload_sha256=digest(corrected),
                  corrected_hao_row_sha256=row_hash, verified_mach_o=macho_count,
                  verified_code_objects=len(code), corrected_manifest_sha256=sha(out / 'manifest.json'),
                  copy_method='ditto --rsrc --extattr --acl; all 16 signatures reverified',
                  result='PASS: exact published candidate; only staged modes corrected in separate copy')
    report_path.write_text(json.dumps(report, indent=2) + '\n')
    print(report['result'])
    return 0


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--candidate', type=Path, required=True)
    p.add_argument('--report', type=Path, required=True)
    p.add_argument('--out', type=Path, help='optional separate offline copy named kaby; exact contents required')
    p.add_argument('--hao', type=Path)
    try:
        raise SystemExit(run(p.parse_args()))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        raise SystemExit('STOP: ' + str(error))
