#!/usr/bin/env python3
"""Select and record the reference Intel Xcode toolchain without global changes."""
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess

CLANG_VERSION = 'Apple clang version 21.0.0 (clang-2100.1.1.101)'
SDK_VERSION = '26.5'


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def build_environment(clang, sdk):
    clang, sdk = Path(clang).resolve(), Path(sdk).resolve()
    if platform.machine() != 'x86_64':
        raise ValueError('the reference build requires an Intel host; no M1 is used')
    developer = next((p for p in clang.parents if p.name == 'Developer'), None)
    if developer is None or not clang.is_file():
        raise ValueError('clang must name the documented Xcode 26.5 compiler')
    settings_path = sdk / 'SDKSettings.json'
    settings = json.loads(settings_path.read_text())
    if settings.get('Version') != SDK_VERSION:
        raise ValueError('macOS SDK must be 26.5')
    environment = dict(os.environ, DEVELOPER_DIR=str(developer), SDKROOT=str(sdk),
                       HELLOBLUR_SDK=str(sdk))
    selected = subprocess.check_output(['/usr/bin/xcrun', '--find', 'clang'],
                                       env=environment, text=True).strip()
    if Path(selected).resolve() != clang:
        raise ValueError('xcrun compiler differs from the explicit clang input')
    version = subprocess.check_output([str(clang), '--version'], env=environment, text=True)
    if CLANG_VERSION not in version.splitlines():
        raise ValueError('compiler differs from the reference: ' + CLANG_VERSION)
    allocate = Path(subprocess.check_output(
        ['/usr/bin/xcrun', '--find', 'codesign_allocate'],
        env=environment, text=True).strip()).resolve()
    if not allocate.is_file() or not allocate.is_relative_to(developer):
        raise ValueError('codesign_allocate must belong to the selected Xcode')
    environment['CODESIGN_ALLOCATE'] = str(allocate)
    record = {
        'host_architecture': platform.machine(),
        'host_build': subprocess.check_output(['/usr/bin/sw_vers', '-buildVersion'], text=True).strip(),
        'developer_dir': str(developer), 'clang': str(clang),
        'clang_sha256': sha(clang), 'clang_version': version,
        'sdk': str(sdk), 'sdk_version': settings['Version'],
        'sdk_settings_sha256': sha(settings_path), 'subprocess_umask': '0022',
        'codesign': '/usr/bin/codesign', 'codesign_sha256': sha('/usr/bin/codesign'),
        'codesign_allocate': str(allocate), 'codesign_allocate_sha256': sha(allocate),
        'adhoc_signature_size_argument': '8',
        'global_xcode_selection_changed': False,
    }
    return environment, record
