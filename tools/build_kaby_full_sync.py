#!/usr/bin/env python3
"""Build or resume the pinned Kaby GPU role and final RenderBox full-sync offline.

No installed System, EFI, BootKC, image, snapshot or security setting is changed.
Run with Python 3.12+ on Intel. Apple inputs and outputs remain local.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from intel_build_environment import build_environment

HAO_PIN = 'b3367205d7244fb4289a186cb487fea3f3a40235'
TOOLS = Path(__file__).resolve().parent
EXPECTED_ROLE = '0f41bd68ebbf32ac89a40d60f7a4bfc5df7f23141d2ef5c1c3a7a35922251653'
EXPECTED_FIRST = '1349957ed1164d747e28392571a87eb0ab419d40b2f9c5217305d201e3aebca9'
EXPECTED_UPDATE = 'b8c8e0f44f0f57eae50dab2088c03ee27b851a39ec965e77f8ffe7a2b4245eb6'


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def build(inputs, output, prepared_candidate=None):
    require(platform.machine() == 'x86_64', 'Intel build host required')
    cfg = {key: Path(value).expanduser().resolve()
           for key, value in json.loads(inputs.read_text()).items()}
    needed = ('hao', 'x299', 'sdk', 'clang', 'system', 'stock_role',
              'kdk', 'donor_cache', 'libraries', 'base_kit', 'kit')
    require(all(key in cfg for key in needed), 'missing build-input path')
    require(not output.exists(), 'output must be a new local directory')
    actual = subprocess.check_output(
        ['git', '-C', str(cfg['hao']), 'rev-parse', 'HEAD'], text=True).strip()
    require(actual == HAO_PIN, 'HAO source revision differs')
    if 'gfx' in cfg:
        require(cfg['gfx'] == TOOLS.parent, 'gfx input must identify this Graphics Stacks checkout')
    env, toolchain = build_environment(cfg['clang'], cfg['sdk'])
    output.mkdir(parents=True)
    logs = output / 'logs'
    logs.mkdir()
    tools = TOOLS
    hao, sdk, system = cfg['hao'], cfg['sdk'], cfg['system']
    work = output / 'components'
    work.mkdir()
    candidates = output / 'candidates'
    candidates.mkdir()
    (output / 'toolchain.json').write_text(json.dumps(toolchain, indent=2) + '\n')

    def run(label, *args):
        print(label, flush=True)
        with (logs / (label + '.log')).open('wb') as stream:
            result = subprocess.run([str(x) for x in args], stdout=stream,
                                    stderr=subprocess.STDOUT, env=env, umask=0o022)
        require(result.returncode == 0, label + ' failed; inspect ' + str(logs / (label + '.log')))

    def tool(label, name, *args):
        run(label, sys.executable, '-B', tools / name, *args)

    if prepared_candidate is not None:
        candidate = prepared_candidate.resolve()
        require(candidate.name == 'kaby' and candidate.is_dir(),
                'prepared candidate must be an existing directory named kaby')
        candidates = candidate.parent
    else:
        candidate = candidates / 'kaby'
    donor = cfg['stock_role'] / 'payload/extensions/System/Library/Extensions'
    if prepared_candidate is None:
        tool('01-extract-kaby', 'intel_igpu_extract.py', '--kdk', cfg['kdk'],
         '--donor-extensions', donor, '--cache', cfg['donor_cache'],
         '--extractor', hao / 'tools/cache-dylib/cache_dylib.py',
         '--checker', hao / 'tools/cache-dylib/check.py', '--python', sys.executable,
         '--output', work / 'kaby-extracted')
        tool('02-kaby-userspace', 'intel_igpu_overlay.py', '--family', 'uhd630-coffee',
         '--kdk', cfg['kdk'], '--donor-extensions', donor, '--cache', cfg['donor_cache'],
         '--extracted', work / 'kaby-extracted', '--out', work / 'kaby-userspace')
        helper, native = work / 'kaby-renderbox-helper', work / 'kaby-renderbox-native'
        tool('03-scoped-renderbox-helper', 'stage_intel_renderbox_helper.py',
         '--x299', cfg['x299'], '--variant', 'kaby-family', '--clang', cfg['clang'],
         '--sdk', sdk, '--output', helper)
        cache = cfg.get('native_cache', system / 'System/Volumes/Preboot/Cryptexes/OS/System/Library/dyld')
        run('04-native-renderbox', sys.executable, '-B', helper / 'source/prepare.py',
        hao, cache, system / 'System/Library/PrivateFrameworks/RenderBox.framework/Versions/A/Resources', native)
        tool('05-kaby-candidate', 'assemble_intel_family.py', '--family', 'kaby',
         '--hao', hao, '--system', system, '--base', work / 'kaby-userspace',
         '--libraries', cfg['libraries'], '--renderbox', native, '--kdk', cfg['kdk'],
         '--stock-role', cfg['stock_role'], '--out', candidate)
    tool('06-verify-kaby', 'verify_intel_families.py', '--hao', hao,
         '--root', candidates, '--family', 'kaby', '--report', output / 'gpu-verification.json')
    role = output / 'roles/kaby'
    tool('07-extensions-role', 'build_offline_extensions_role.py', '--family', 'kaby',
         '--stock-role', cfg['stock_role'], '--hao', hao, '--input', candidate, '--out', role)
    role_record = json.loads((role / 'build.json').read_text())
    require(role_record['hao_role_sha256'] == EXPECTED_ROLE, 'published kaby role hash differs')
    sync = output / 'full-sync'
    tool('08-final-full-sync', 'build_family_metal_sync.py', '--family', 'kaby',
         '--role', role, '--renderbox-overlay', candidate / 'renderbox-overlay',
         '--system-root', system, '--base-kit', cfg['base_kit'], '--kit', cfg['kit'],
         '--hao', hao, '--clang', cfg['clang'], '--sdk', sdk, '--out', sync)
    first = sha(sync / 'first-install-overlay/manifest.json')
    update = sha(sync / 'post-install-overlay/manifest.json')
    require(first == EXPECTED_FIRST, 'published full-sync first-install manifest differs')
    require(update == EXPECTED_UPDATE, 'published full-sync update manifest differs')
    framework = sync / 'complete-framework/System/Library/PrivateFrameworks/RenderBox.framework'
    tool('09-verify-full-sync', 'check_metal_sync_upgrade.py', '--record', sync / 'source-record.json',
         '--container', framework, '--which', 'output')
    result = {
        'target': 'Kaby/Coffee/Comet family; supported PCI IDs are in the candidate manifest',
        'status': 'offline GPU/RenderBox/full-sync build; target EFI, linked BootKC and boot not tested',
        'hao_source_pin': HAO_PIN, 'gpu_candidate': str(candidate), 'extensions_role': str(role),
        'builder_sha256': sha(Path(__file__)),
        'graphics_source_revision': subprocess.check_output(
            ['git', '-C', str(TOOLS.parent), 'rev-parse', 'HEAD'], text=True).strip(),
        'hao_extensions_role_sha256': role_record['hao_role_sha256'],
        'first_install_overlay': str(sync / 'first-install-overlay'),
        'first_install_manifest_sha256': first,
        'post_install_manifest_sha256': update,
        'inputs_json_sha256': sha(inputs),
        'installed_system_efi_snapshot_changed': False,
    }
    (output / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--candidate', type=Path,
                        help='resume from a checked existing kaby candidate; output must still be new')
    args = parser.parse_args()
    try:
        build(args.inputs.resolve(), args.out.resolve(), args.candidate)
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        raise SystemExit('STOP: ' + str(error))
