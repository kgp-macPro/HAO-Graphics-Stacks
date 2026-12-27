#!/usr/bin/env python3
"""Prepare a GPU-role-only derivative of Mike's existing ZBook assembly.

Writes a new review folder only. Never edits the HAO checkout, EFI, image,
collections, boot configuration or security settings. Reuses the owner's
original recipe; target names and historical model choices are reported,
not used as a reason to rewrite the working EFI or reject offline preparation.
"""
import argparse
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import plistlib
import re
import stat
import subprocess
import sys

PIN = 'b3367205d7244fb4289a186cb487fea3f3a40235'
ROLE_HASH = '0f41bd68ebbf32ac89a40d60f7a4bfc5df7f23141d2ef5c1c3a7a35922251653'
ROW = 'zbook_uhd630_extensions'


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def efi_inventory(root):
    result = {}
    for path in sorted([root, *root.rglob('*')]):
        relative = str(path.relative_to(root))
        mode = format(stat.S_IMODE(path.lstat().st_mode), '04o')
        if path.is_symlink():
            item = {'kind': 'symlink', 'mode': mode, 'target': os.readlink(path)}
        elif path.is_file():
            item = {'kind': 'file', 'mode': mode, 'sha256': sha(path)}
        elif path.is_dir():
            item = {'kind': 'directory', 'mode': mode}
        else:
            raise RuntimeError('unsupported EFI entry: ' + relative)
        result[relative] = item
    return result


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def efi_root(path):
    path = path.resolve()
    if (path / 'OC/config.plist').is_file():
        return path
    if (path / 'EFI/OC/config.plist').is_file():
        return path / 'EFI'
    raise RuntimeError('EFI reference needs OC/config.plist or EFI/OC/config.plist')


def prepare(a):
    require(not a.out.is_symlink() and (not a.out.exists() or a.out.is_dir()),
            'review output must be a directory separate from the inputs')
    output = a.out.resolve()
    for original in (a.hao, a.base_assembly, a.gpu_role, a.efi, a.ocvalidate):
        original = original.resolve()
        require(not output.is_relative_to(original) and not original.is_relative_to(output),
                'review output must be separate from HAO, assembly, GPU role, EFI and validator inputs')
    actual = subprocess.check_output(['git', '-C', str(a.hao), 'rev-parse', 'HEAD'], text=True).strip()
    require(actual == PIN, 'HAO source revision differs')
    base = json.loads(a.base_assembly.read_text())
    require(base.get('golden_build') == '26B131' and base.get('donor_build') == '25G342',
            'base must select Golden Gate 26B131 and Tahoe 25G342')
    target_name = base.get('target', '')
    require(re.fullmatch(r'[A-Za-z0-9_-]+', target_name) is not None, 'invalid target name')
    target_path = a.hao / 'pipeline/targets' / (target_name + '.json')
    target = json.loads(target_path.read_text())
    require(base.get('inputs', {}).get('extensions'), 'base has no extensions input')
    patch_set = base.get('patch_set', '')
    require(re.fullmatch(r'[A-Za-z0-9_-]+', patch_set) is not None, 'invalid patch-set name')
    set_path = a.hao / 'pipeline/sets' / (patch_set + '.txt')
    require(set_path.is_file(), 'base patch-set file is missing')
    efi = efi_root(a.efi)
    cfg_path = efi / 'OC/config.plist'
    before_efi = efi_inventory(efi)
    cfg = plistlib.loads(cfg_path.read_bytes())
    model = cfg.get('PlatformInfo', {}).get('Generic', {}).get('SystemProductName')
    require(isinstance(model, str) and model, 'working EFI has no SystemProductName')
    validation = subprocess.run([str(a.ocvalidate), str(cfg_path)], capture_output=True, text=True)
    require(efi_inventory(efi) == before_efi, 'EFI changed while running its validator')
    require(validation.returncode == 0, 'ocvalidate failed: ' +
            (validation.stdout + validation.stderr).strip())
    notes = []
    if target.get('model') != model:
        notes.append('Original target model %r differs from working EFI model %r; both retained. '
                     'Review image/model gates without changing the EFI.' % (target.get('model'), model))
    generator = target.get('efi_build')
    if not isinstance(generator, dict) or generator.get('base') != 'board_reference':
        notes.append('Original target EFI generator is retained as recipe metadata. '
                     'No generated EFI is selected or deployed by this helper.')
    if target_name.lower() in ('generic', 'mbp92', 'x299', 'z790', 'z790_navi21'):
        notes.append('Inherited target name %r is recorded, not a hardware qualification. '
                     'Use only the original recipe already used on this ZBook.' % target_name)
    spec = importlib.util.spec_from_file_location('zbook_role_lock', a.hao / 'pipeline/lock.py')
    lock = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lock)
    role = json.loads((a.gpu_role / 'build.json').read_text())
    require(role.get('family') == 'kaby' and role.get('hao_role_sha256') == ROLE_HASH,
            'expected the pinned kaby extensions role')
    require(lock.row_sha256(str(a.gpu_role), without=('build.json',)) == ROLE_HASH,
            'GPU role content hash differs')
    derived = copy.deepcopy(base)
    derived['inputs']['extensions'] = ROW
    derived['repo'] = 'store/images/' + target_name + '-uhd630-26B131'
    restored = copy.deepcopy(derived)
    restored['inputs']['extensions'] = base['inputs']['extensions']
    if 'repo' in base:
        restored['repo'] = base['repo']
    else:
        restored.pop('repo')
    require(restored == base, 'unexpected assembly change')
    after_efi = efi_inventory(efi)
    require(after_efi == before_efi, 'EFI contents, modes or links changed during the read-only review')
    assembly_name = target_name + '-uhd630-26B131.json'
    row_text = ('# Offline UHD 630 kaby role; original ZBook target, set and EFI retained.\n'
                '# hash: without build.json\n' + ROLE_HASH +
                ' store/artifacts/zbook-uhd630-extensions\n')
    if a.out.exists():
        require((a.out / 'review.json').is_file(),
                'existing output is not a preparation; choose a different --out')
        previous = json.loads((a.out / 'review.json').read_text())
        identities = {'base_assembly_sha256': sha(a.base_assembly),
                      'target_sha256': sha(target_path), 'patch_set_sha256': sha(set_path),
                      'efi_inventory_sha256_after': digest(before_efi), 'role_hash': ROLE_HASH}
        require(all(previous.get(key) == value for key, value in identities.items())
                and json.loads((a.out / assembly_name).read_text()) == derived
                and (a.out / ROW).read_text() == row_text,
                'existing preparation differs; preserved; choose a different --out')
        for note in notes:
            print('NOTE:', note)
        print('PASS: identical existing preparation reused; recipe and EFI unchanged')
        print(json.dumps(previous, indent=2))
        return
    a.out.mkdir(parents=True)
    (a.out / assembly_name).write_text(json.dumps(derived, indent=2) + '\n')
    (a.out / ROW).write_text(row_text)
    (a.out / 'efi-inventory.json').write_text(json.dumps(before_efi, indent=2, sort_keys=True) + '\n')
    report = {
        'status': 'prepared for review; no BootKC link, image build or physical boot performed',
        'base_assembly': str(a.base_assembly.resolve()),
        'base_assembly_sha256': sha(a.base_assembly),
        'target_name': target_name, 'target_sha256': sha(target_path),
        'patch_set': patch_set, 'patch_set_sha256': sha(set_path),
        'efi_reference': str(efi),
        'efi_config_sha256': sha(cfg_path), 'smbios_model': model,
        'original_target_model': target.get('model'),
        'original_efi_generator': target.get('efi_build'),
        'review_notes': notes,
        'efi_inventory_sha256_before': digest(before_efi),
        'efi_inventory_sha256_after': digest(after_efi),
        'efi_inventory_entries': len(before_efi),
        'tool_sha256': sha(__file__), 'ocvalidate_sha256': sha(a.ocvalidate),
        'new_assembly': assembly_name, 'role_row': ROW, 'role_hash': ROLE_HASH,
        'changed_assembly_fields': ['inputs.extensions', 'repo'],
        'target_efi_patch_set_modified': False,
        'boot_or_security_settings_modified': False,
        'efi_policy': 'Use Mikes already working Golden Gate EFI unchanged; read-only reference, no EFI deployment',
        'prepared_assembly_sha256': sha(a.out / assembly_name),
        'prepared_role_row_sha256': sha(a.out / ROW),
        'remaining': ['review ZBook CPU/EFI and final kernel-collection binding',
                      'confirm internal panel uses Intel GPU and Quadro state',
                      'validate final image inventory after KDK merge',
                      'physical accelerated boot and family full-sync tests'],
    }
    (a.out / 'review.json').write_text(json.dumps(report, indent=2) + '\n')
    for note in notes:
        print('NOTE:', note)
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    for key in ('hao', 'base-assembly', 'gpu-role', 'efi', 'ocvalidate', 'out'):
        p.add_argument('--' + key, type=Path, required=True)
    a = p.parse_args()
    try:
        prepare(a)
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        raise SystemExit('STOP: ' + str(error))
