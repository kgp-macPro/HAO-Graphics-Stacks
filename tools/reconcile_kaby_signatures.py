#!/usr/bin/env python3
"""Recover the exactly reproduced Kaby 18000-byte signature-reservation variant.

Read-only unless --out is supplied. Recovery re-signs a separate offline copy
with an explicit ad-hoc CMS reservation of 8 bytes, then requires every original
published payload/manifest/HAO hash. No installed System, EFI or image is used.
"""
import argparse
from contextlib import redirect_stdout
import importlib.util
import io
import json
import os
from pathlib import Path
import platform
import plistlib
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assemble_intel_family as assemble
import reconcile_kaby_staging as comparison
from intel_build_environment import build_environment

KNOWN_GPU = 'b513fd0c01aae178e873edd0ea31a7ad6989741f8b09f49d87418af130cd6f25'
KNOWN_RENDERBOX = '2d7ffd11a0868112cb3591835841c994e878cabc30df461b5576e97b4d3bf4f0'
RBA = Path('System/Library/PrivateFrameworks/RenderBox.framework/Versions/A')


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + '\n')


def probe(command):
    """Record tool selection without changing it or requiring developer privileges."""
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=10)
        return {'returncode': result.returncode, 'stdout': result.stdout.strip(),
                'stderr': result.stderr.strip()}
    except (OSError, subprocess.TimeoutExpired) as error:
        return {'error': str(error)}


def signing_environment():
    result = {'environment': {key: os.environ.get(key) for key in
              ('DEVELOPER_DIR', 'SDKROOT', 'CODESIGN_ALLOCATE')},
              'xcrun_allocate': probe(['/usr/bin/xcrun', '--find', 'codesign_allocate']),
              'xcrun_sdk': probe(['/usr/bin/xcrun', '--sdk', 'macosx', '--show-sdk-version'])}
    selected = os.environ.get('CODESIGN_ALLOCATE') or result['xcrun_allocate'].get('stdout')
    if selected and Path(selected).is_file():
        result['selected_allocate_sha256'] = comparison.sha(Path(selected))
    return result


def describe_differences(payload, differences):
    result = []
    for row in differences:
        path = payload / row['path']
        if not path.is_file() or path.is_symlink():
            continue
        item = {'path': row['path'], 'bytes': path.stat().st_size}
        with path.open('rb') as stream:
            macho = stream.read(4) in assemble.MAGICS
        if macho:
            item['codesign_display'] = probe(
                ['/usr/bin/codesign', '--display', '--verbose=4', str(path)])
        result.append(item)
    return result


def run(args):
    inputs = getattr(args, 'inputs', None)
    if inputs is None:
        return recover(args, None)
    config = json.loads(inputs.read_text())
    environment, toolchain = build_environment(config['clang'], config['sdk'])
    # Select only this process's toolchain; never call xcode-select --switch.
    keys = ('DEVELOPER_DIR', 'SDKROOT', 'HELLOBLUR_SDK', 'CODESIGN_ALLOCATE')
    previous = {key: os.environ.get(key) for key in keys}
    try:
        for key in keys:
            os.environ[key] = environment[key]
        return recover(args, toolchain)
    finally:
        for key, value in previous.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


def recover(args, toolchain):
    require = comparison.require
    require(platform.machine() == 'x86_64', 'Intel build host required')
    source = args.candidate.resolve()
    report_path = args.report.absolute()
    require(source.name == 'kaby' and source.is_dir(), 'input must be a candidate directory named kaby')
    require(not report_path.exists() and not report_path.is_symlink(), 'report must be a new file')
    require(not comparison.inside(report_path.resolve(), source), 'report must be outside input')
    out = args.out.absolute() if args.out else None
    if out:
        require(out.name == 'kaby' and not out.exists() and not out.is_symlink(),
                'output must be a new directory named kaby')
        require(not comparison.inside(out.resolve(), source)
                and not comparison.inside(source, out.resolve()), 'output must be separate from input')
        require(not comparison.inside(report_path.resolve(), out.resolve()), 'report must be outside output')
        protected = ('/System', '/Library', '/usr', '/bin', '/sbin', '/private/var')
        require(not any(comparison.inside(out.resolve(), Path(p)) for p in protected),
                'a separate offline output directory is required')

    # Reuse the read-only, hash-pinned reference comparison; no reference is
    # replaced by the applicant's internally consistent manifest.
    with tempfile.TemporaryDirectory(prefix='hao-kaby-signature-check-') as temporary:
        check_path = Path(temporary) / 'comparison.json'
        with redirect_stdout(io.StringIO()):
            comparison.run(argparse.Namespace(candidate=source, report=check_path, out=None, hao=None))
        check = json.loads(check_path.read_text())
    require(check['input_self_consistent'], 'input candidate is not internally consistent')
    require(check['actual_gpu_payload_sha256'] == KNOWN_GPU
            and check['actual_renderbox_manifest_sha256'] == KNOWN_RENDERBOX,
            'not the exactly reproduced signature-reservation variant; send a read-only comparison')
    require(len(check['gpu_differences']) == 18
            and len(check['renderbox_manifest_differences']) == 3,
            'the known difference set changed')
    expected = json.loads((comparison.ROOT / 'intel-reference/kaby-gpu-manifest.json').read_text())
    expected_rb = json.loads((comparison.ROOT / 'intel-reference/kaby-scoped-renderbox-manifest.json').read_text())
    source_manifest = json.loads((source / 'manifest.json').read_text())
    original_entries = source_manifest['entries']
    original_manifest_sha = comparison.sha(source / 'manifest.json')
    source_rb = json.loads((source / 'renderbox-overlay/manifest.json').read_text())
    for relative, item in source_rb['files'].items():
        path = source / 'renderbox-overlay/files' / relative
        require(path.is_file() and not path.is_symlink()
                and comparison.sha(path) == item['sha256'], 'input RenderBox overlay bytes differ')
    require({p.name for p in source.iterdir()}
            == {'manifest.json', 'inputs.lock.json', 'gpu_payload.row', 'payload', 'renderbox-overlay'},
            'unexpected top-level candidate entry')
    record = {
        'format': 1, 'input_candidate': str(source),
        'recovery_tool_sha256': comparison.sha(Path(__file__)),
        'input_gpu_payload_sha256': KNOWN_GPU,
        'input_renderbox_manifest_sha256': KNOWN_RENDERBOX,
        'recovery_allowed': True, 'input_modified': False,
        'installed_system_efi_bootkc_snapshot_changed': False,
        'expected_gpu_payload_sha256': expected['payload_sha256'],
        'expected_renderbox_manifest_sha256': comparison.REFERENCE_RB_SHA,
        'codesign_sha256': comparison.sha(Path('/usr/bin/codesign')),
        'host_build': subprocess.check_output(['/usr/bin/sw_vers', '-buildVersion'], text=True).strip(),
        'signing_environment': signing_environment(),
        'explicit_toolchain': toolchain,
    }
    if out is None:
        record['result'] = 'PASS: known signature-reservation variant; read-only, no recovery performed'
        report_path.parent.mkdir(parents=True, exist_ok=True)
        write_json(report_path, record)
        print(record['result'])
        return

    payload = None

    def failure(message):
        record.update(result='STOP: ' + message, recovery_completed=False,
                      output_candidate=str(out), output_created=out.exists())
        if payload is not None and payload.is_dir():
            actual = comparison.inventory(payload)
            different = comparison.differences(expected['entries'], actual)
            record.update(post_sign_entries=actual,
                          post_sign_gpu_payload_sha256=comparison.digest(actual),
                          gpu_differences=different,
                          differing_path_count=len(different),
                          differing_file_details=describe_differences(payload, different))
        record['input_modified'] = (
            comparison.inventory(source / 'payload/gpu') != original_entries
            or comparison.sha(source / 'manifest.json') != original_manifest_sha
            or comparison.sha(source / 'renderbox-overlay/manifest.json') != KNOWN_RENDERBOX)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        write_json(report_path, record)
        raise ValueError(message + '; diagnostic report: ' + str(report_path))

    def checked(ok, message):
        if not ok:
            failure(message)

    # Keep every original acceptance check. A rejected recovery now leaves
    # metadata/hashes in its external report before the temporary copy is removed.
    require = checked
    record['stage'] = 'hao-source-check'
    require(args.hao is not None, '--hao is required to verify the corrected HAO row')
    hao = args.hao.resolve()
    pin = subprocess.check_output(['git', '-C', str(hao), 'rev-parse', 'HEAD'], text=True).strip()
    require(pin == comparison.HAO_PIN, 'HAO source revision differs')
    spec = importlib.util.spec_from_file_location('hao_kaby_signature_lock', hao / 'pipeline/lock.py')
    lock = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lock)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.hao-kaby-signatures-', dir=out.parent) as temporary:
        staged = Path(temporary) / 'kaby'
        record['stage'] = 'copy-and-sign'
        payload = staged / 'payload/gpu'
        # Standard ad-hoc re-signing, never signature-byte editing or truncation.
        # A nonzero reservation is explicit even on older codesign CLIs,
        # where zero can select the host default. Keep the published bytes.
        try:
            subprocess.run(['/usr/bin/ditto', '--rsrc', '--extattr', '--acl', str(source), str(staged)],
                           check=True, capture_output=True)
            signing = assemble.sign_payload(payload)
        except (OSError, ValueError, subprocess.CalledProcessError) as error:
            failure(str(error))
        record['stage'] = 'post-sign-inventory'
        record['verified_signatures'] = signing
        actual = comparison.inventory(payload)
        require(actual == expected['entries'], 're-signed payload does not match all 151 reference entries')
        require(signing == expected['signatures'], 'signature inventory differs')
        record['stage'] = 'hao-row'
        row_hash = lock.row_sha256(str(payload))
        require(row_hash == expected['hao_row_sha256'], 're-signed HAO row differs')
        overlay = staged / 'renderbox-overlay'
        record['stage'] = 'renderbox-metadata'
        rb = source_rb
        for relative, item in rb['files'].items():
            shutil.copyfile(payload / relative, overlay / 'files' / relative)
            item['sha256'] = comparison.sha(overlay / 'files' / relative)
        require(rb == expected_rb, 'regenerated RenderBox manifest differs')
        write_json(overlay / 'manifest.json', rb)
        require(comparison.sha(overlay / 'manifest.json') == comparison.REFERENCE_RB_SHA,
                'RenderBox manifest byte hash differs')
        manifest = source_manifest
        manifest.update(entries=actual, payload_sha256=comparison.digest(actual),
                        hao_row_sha256=row_hash, renderbox_manifest_sha256=comparison.REFERENCE_RB_SHA)
        for name, metadata in manifest['kernel_kexts'].items():
            bundle = payload / 'System/Library/Extensions' / name
            info = plistlib.loads((bundle / 'Contents/Info.plist').read_bytes())
            metadata['binary_sha256'] = comparison.sha(bundle / 'Contents/MacOS' / info['CFBundleExecutable'])
        require(manifest == expected, 'regenerated GPU manifest metadata differs')
        write_json(staged / 'manifest.json', manifest)
        require(comparison.sha(staged / 'manifest.json') == comparison.REFERENCE_GPU_SHA,
                'GPU manifest byte hash differs')
        input_lock = json.loads((staged / 'inputs.lock.json').read_text())
        input_lock.update(gpu_payload_sha256=manifest['payload_sha256'], hao_row_sha256=row_hash,
                          payload_entries=len(actual), renderbox_manifest_sha256=comparison.REFERENCE_RB_SHA)
        write_json(staged / 'inputs.lock.json', input_lock)
        (staged / 'gpu_payload.row').write_text(
            '# Intel family GPU build variant; board-specific image integration required.\n'
            + row_hash + ' ' + str(out / 'payload/gpu') + '\n')
        record['stage'] = 'input-integrity'
        require(comparison.inventory(source / 'payload/gpu') == json.loads((source / 'manifest.json').read_text())['entries'],
                'original candidate changed during recovery')
        require(comparison.sha(source / 'renderbox-overlay/manifest.json') == KNOWN_RENDERBOX,
                'original RenderBox manifest changed during recovery')
        staged.rename(out)
    record.update(
        stage='complete', recovery_completed=True, output_created=True,
        output_candidate=str(out), corrected_gpu_payload_sha256=manifest['payload_sha256'],
        corrected_hao_row_sha256=row_hash,
        corrected_renderbox_manifest_sha256=comparison.REFERENCE_RB_SHA,
        verified_entries=len(actual), verified_mach_o=signing['mach_o_files'],
        verified_code_objects=signing['complete_code_objects'],
        signature_size_argument='8',
        result='PASS: exact published GPU and scoped RenderBox recovered in a separate offline copy')
    report_path.parent.mkdir(parents=True, exist_ok=True)
    write_json(report_path, record)
    print(record['result'])
    print('151/151 entries; 16 Mach-O files; 9 code objects; unchanged published hashes')
    print('Output:', out)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--candidate', type=Path, required=True)
    parser.add_argument('--report', type=Path, required=True)
    parser.add_argument('--out', type=Path, help='optional separate offline copy named kaby')
    parser.add_argument('--hao', type=Path)
    parser.add_argument('--inputs', type=Path,
                        help='existing Kaby input JSON; pins clang/SDK/codesign_allocate for this process')
    try:
        run(parser.parse_args())
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        raise SystemExit('STOP: ' + str(error))
