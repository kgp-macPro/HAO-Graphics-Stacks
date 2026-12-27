#!/usr/bin/env python3
"""Recover the known Kaby signing variant and finish its offline role/full-sync.

One invocation, existing local inputs, new output only. No installation,
EFI, kernel-collection, snapshot, security or boot-selection operation.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys

TOOLS = Path(__file__).resolve().parent


def finish(inputs, candidate, out):
    inputs = inputs.expanduser().resolve(strict=True)
    candidate = candidate.expanduser().resolve(strict=True)
    out = out.expanduser().absolute()
    if out.exists() or out.is_symlink():
        raise ValueError('output must be a new local directory')
    if candidate.name != 'kaby' or not candidate.is_dir():
        raise ValueError('use the preserved original candidate directory named kaby')
    for protected in (inputs, candidate, TOOLS.parent, Path('/System'), Path('/Library'),
                      Path('/usr'), Path('/bin'), Path('/sbin'), Path('/private/var')):
        if out.resolve().is_relative_to(protected) or protected.is_relative_to(out.resolve()):
            raise ValueError('output must be separate from inputs, source and installed system')
    config = json.loads(inputs.read_text())
    for key in ('hao', 'stock_role', 'clang', 'sdk'):
        if not isinstance(config.get(key), str) or not Path(config[key]).expanduser().exists():
            raise ValueError('missing existing build input: ' + key)
    out.mkdir(parents=True)
    logs = out / 'logs'
    logs.mkdir()
    config['gfx'] = str(TOOLS.parent)
    copied_inputs = out / 'inputs.json'
    copied_inputs.write_text(json.dumps(config, indent=2) + '\n')
    hao = Path(config['hao']).expanduser().resolve()
    corrected = out / 'signature-corrected/kaby'
    completed = out / 'completed'
    record = {'format': 1, 'original_inputs': str(inputs), 'original_candidate': str(candidate),
              'copied_inputs': str(copied_inputs), 'signature_size_argument': '8',
              'installed_system_efi_snapshot_changed': False, 'stages': []}

    def save():
        (out / 'finish-result.json').write_text(json.dumps(record, indent=2) + '\n')

    def stage(name, script, *args):
        command = [sys.executable, '-I', '-B', str(TOOLS / script), *map(str, args)]
        log = logs / (name + '.log')
        print(name, flush=True)
        row = {'stage': name, 'command': command, 'log': str(log)}
        record['stages'].append(row)
        save()
        with log.open('wb') as stream:
            result = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT)
        row['returncode'] = result.returncode
        save()
        if result.returncode:
            raise ValueError(name + ' failed; see ' + str(log))

    try:
        stage('01-stock-check', 'reconcile_stock_extensions.py',
              '--stock-role', Path(config['stock_role']).expanduser().resolve(), '--hao', hao,
              '--report', out / 'stock-comparison.json')
        stage('02-signature-recovery', 'reconcile_kaby_signatures.py',
              '--candidate', candidate, '--inputs', copied_inputs, '--hao', hao,
              '--out', corrected, '--report', out / 'signature-recovery.json')
        stage('03-reference-comparison', 'reconcile_kaby_staging.py',
              '--candidate', corrected, '--report', out / 'corrected-comparison.json')
        stage('04-role-and-full-sync', 'build_kaby_full_sync.py',
              '--inputs', copied_inputs, '--candidate', corrected, '--out', completed)
        result = json.loads((completed / 'result.json').read_text())
        record.update(result='PASS', completed_build=str(completed),
                      hao_extensions_role_sha256=result['hao_extensions_role_sha256'],
                      first_install_manifest_sha256=result['first_install_manifest_sha256'],
                      post_install_manifest_sha256=result['post_install_manifest_sha256'],
                      target_hardware_tested=False)
        save()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        record.update(result='STOP', error=str(error))
        save()
        raise
    print('PASS: exact GPU, scoped RenderBox, Extensions role and final Full-Sync', flush=True)
    print('Completed build:', completed, flush=True)
    print('Report:', out / 'finish-result.json', flush=True)
    print('No installation or reboot performed.', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs', type=Path, required=True)
    parser.add_argument('--candidate', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    try:
        finish(args.inputs, args.candidate, args.out)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        raise SystemExit('STOP: ' + str(error))
