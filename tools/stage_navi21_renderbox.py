#!/usr/bin/env python3
"""Stage guarded AMD RenderBox source candidates from pinned X299 code.

This changes files in a new work directory only. --build also asks the copied
X299 builder to produce a local four-file overlay from the caller's 26B131
Apple inputs. It does not patch a system volume or select a boot snapshot.
"""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

X299_FILES = {
    'prepare.py': 'd94e04d6f4b3357f89b1ce19e1c1057b23e2f509d992aef0002597eb1fdbfec3',
    'AgentRenderBoxFix.m': 'f2de1610a078c7fbf4f0f91fbad9771c9c8349b6ab4ac2331cab8f0ebdec4ce6',
    'DestinationRead.m': 'b600c4ec561eeed72649bc69e2b89f05a13ae1a9a0b7d6b92894ec6821f2b0a9',
    'DestinationRead.h': '4086912a1ed3c7327cfd5d48672f244104e4530263edba309f2bcb621965e068',
    'RenderBoxSpecialization.inc': 'b90e5b3e382a92aa0e92b1360a279c46f75cfb6d2f4b17c512148fa9261215dd',
    'ShaderDestinations.inc': '02a3bd9cb97158326662bc6689eef0eedc00248652bac460e303602daa992590',
}
PROFILE = 'profiles/ScopedRenderBoxFix-FileProvider-20261220.m'
PROFILE_SHA256 = 'd7ae907b2e1f17e2a7312f106f48a2dd47e3f72330c59eac81c71c9825ee239b'
DEVICE = 'AMD Radeon RX 6800 XT'
SHARED_GUARD = Path(__file__).with_name('navi21_shared')
FAMILY_GUARD = Path(__file__).with_name('amd_family')
FAMILY_VARIANTS = {
    'navi10-731f': {'name':'Navi 10','slug':'navi10','ids':('731f',)},
    'navi23-73ff': {
        'name': 'Navi 23', 'slug': 'navi23', 'ids': ('73ff',),
    },
    'polaris-67xx': {
        'name': 'Polaris', 'slug': 'polaris',
        'ids': ('67df', '67ef', '67ff', '67e3'),
    },
    'vega10-687f': {
        'name': 'Vega 10', 'slug': 'vega10', 'ids': ('687f',),
    },
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def replace(path, before, after, count):
    data = path.read_text()
    if data.count(before) != count:
        raise ValueError(f'Unexpected source layout: {path} has {data.count(before)} copies of {before!r}')
    path.write_text(data.replace(before, after))


def stage(args):
    source = args.x299.resolve() / 'tools/renderbox'
    if args.output.exists() or args.output.is_symlink():
        raise ValueError('Choose a new, nonexistent output directory')
    for relative, expected in X299_FILES.items():
        if sha(source / relative) != expected:
            raise ValueError(f'X299 RenderBox source changed: {relative}')
    # Keep every family on the same reviewed host scope; GPU guards remain separate.
    if sha(source / PROFILE) != PROFILE_SHA256:
        raise ValueError('X299 status profile changed')
    args.output.mkdir(parents=True)
    staged = args.output / 'source'
    shutil.copytree(source, staged)
    family = FAMILY_VARIANTS.get(args.variant)
    guarded = args.variant == 'shared-navi21' or family is not None
    if guarded:
        guard_dir = FAMILY_GUARD if family else SHARED_GUARD
        guard_names = (('AMDPCIDeviceGuard.h', 'AMDPCIDeviceGuard.m') if family else
                       ('Navi21DeviceGuard.h', 'Navi21DeviceGuard.m'))
        for name in guard_names:
            shutil.copyfile(guard_dir / name, staged / name)
        guard_call = 'HAOAMDDeviceAllowed(device)' if family else 'HAONavi21DeviceAllowed(device)'
        guard_dev_call = 'HAOAMDDeviceAllowed(dev)' if family else 'HAONavi21DeviceAllowed(dev)'
        guard_header = 'AMDPCIDeviceGuard.h' if family else 'Navi21DeviceGuard.h'
        if family:
            allowed = ' || '.join(f'product == 0x{value}' for value in family['ids'])
            replace(staged / 'AMDPCIDeviceGuard.m',
                    'return NO; /* HAO_DEVICE_ALLOWLIST */', f'return {allowed};', 1)
        replace(staged / 'AgentRenderBoxFix.m',
                '[device.name isEqualToString:@"AMD Radeon VII"]',
                guard_call, 1)
        replace(staged / PROFILE, '[device.name isEqualToString:@"AMD Radeon VII"]',
                guard_call, 2)
        replace(staged / 'RenderBoxSpecialization.inc',
                '[dev.name isEqualToString:@"AMD Radeon VII"]',
                guard_dev_call, 1)
        replace(staged / 'RenderBoxSpecialization.inc', '#import "DestinationRead.h"',
                f'#import "DestinationRead.h"\n#import "{guard_header}"', 1)
    else:
        for path in staged.rglob('*.m'):
            data = path.read_text()
            if 'AMD Radeon VII' in data:
                path.write_text(data.replace('AMD Radeon VII', DEVICE))
        replace(staged / 'RenderBoxSpecialization.inc', 'AMD Radeon VII', DEVICE, 1)
    slug = family['slug'] if family else 'navi21'
    replace(staged / 'RenderBoxSpecialization.inc', '_x299_explicit', f'_{slug}_explicit', 1)
    # The X299 desktop path must not become a Z790 process exclusion.
    replace(staged / PROFILE,
            '    "/Users/kgp/Applications/Brave Browser Apps.localized/YouTube.app/Contents/MacOS/app_mode_loader",\n',
            '', 1)
    status_text = (staged / PROFILE).read_text()
    label = family['name'] if family else 'Navi21'
    (staged / PROFILE).write_text(status_text.replace('HAO X299', f'HAO {label}')
                                  .replace('Radeon VII unavailable',
                                           f'{label} PCI device unavailable' if guarded
                                           else 'RX 6800 XT unavailable'))
    replace(staged / 'prepare.py', "'x299-renderbox-26b131'",
            f"'{slug}-renderbox-26b131-candidate'", 1)
    if args.profile == 'status':
        replace(staged / 'prepare.py', "'-framework', 'Foundation',",
                "'-I', str(SOURCE), '-framework', 'Foundation',", 1)
    if guarded:
        replace(staged / 'prepare.py', "'-framework', 'CoreFoundation',",
                "'-framework', 'CoreFoundation', '-framework', 'IOKit',", 1)
        replace(staged / 'prepare.py', "SOURCE / 'DestinationRead.m', '-o', adapter",
                f"SOURCE / 'DestinationRead.m', SOURCE / '{guard_names[1]}', '-o', adapter", 1)
    if args.profile == 'status':
        replace(staged / 'prepare.py', "SOURCE / 'AgentRenderBoxFix.m', SOURCE / 'DestinationRead.m'",
                f"SOURCE / '{PROFILE}', SOURCE / 'DestinationRead.m'", 1)
    if 'AMD Radeon VII' in (staged / 'AgentRenderBoxFix.m').read_text() or \
            'AMD Radeon VII' in (staged / 'RenderBoxSpecialization.inc').read_text() or \
            'AMD Radeon VII' in (staged / PROFILE).read_text():
        raise ValueError('Radeon VII device guard remains in active source')
    record = {
        'status': (f'source candidate only; {family["name"]} guard not physically tested'
                   if family else
                   'source candidate only; shared Navi 21 guard not physically tested'
                   if args.variant == 'shared-navi21' else
                   'scoped RX 6800 XT source candidate; broader profile has a separate reported physical result'),
        'variant': args.variant,
        'profile': args.profile,
        'device_guard': ('Metal registryID -> IOPCIDevice vendor/device allowlist'
                         if guarded else DEVICE),
        'pci_id_allowlist': ([f'1002:{value}' for value in family['ids']] if family else
                             ['1002:73bf', '1002:73af', '1002:73a5']
                             if args.variant == 'shared-navi21' else ['1002:73bf']),
        'x299_source_sha256': X299_FILES,
        'x299_status_profile_sha256': PROFILE_SHA256,
        'host_activation': 'scoped UI hosts including SecurityAgent; bundle inspection only in extension executables with an autorelease pool',
        'staged_sha256': {relative: sha(staged / relative) for relative in X299_FILES},
        'staged_status_profile_sha256': sha(staged / PROFILE),
    }
    if guarded:
        record['staged_guard_sha256'] = {
            name: sha(staged / name) for name in guard_names
        }
    if family:
        record['guard_template_sha256'] = {name: sha(guard_dir / name) for name in guard_names}
    (args.output / 'source-record.json').write_text(json.dumps(record, indent=2) + '\n')
    print(f'Staged reviewable {family["name"] if family else "Navi 21"} source: {staged}')
    if not args.build:
        print('No overlay built; no system files changed')
        return
    for path in (args.hao, args.cache, args.resources):
        if path is None or not path.exists():
            raise ValueError('--build requires existing --hao, --cache and --resources paths')
    overlay = args.output / 'overlay'
    subprocess.run([sys.executable, '-I', '-B', str(staged / 'prepare.py'),
                    str(args.hao), str(args.cache), str(args.resources), str(overlay)], check=True)
    print(f'Built local four-file candidate: {overlay}')
    print('No system volume or boot snapshot was changed')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--x299', type=Path, required=True, help='public HAO-X299 checkout')
    parser.add_argument('--output', type=Path, required=True, help='new local work directory')
    parser.add_argument('--profile', choices=('iconservices', 'status'), default='status')
    parser.add_argument('--variant', choices=('rx6800xt', 'shared-navi21', *FAMILY_VARIANTS),
                        default='rx6800xt',
                        help='shared-navi21, navi23-73ff, polaris-67xx and vega10-687f are untested PCI-gated source candidates')
    parser.add_argument('--build', action='store_true', help='build a local overlay from matching 26B131 inputs')
    parser.add_argument('--hao', type=Path, help='pinned HAO Patcher checkout')
    parser.add_argument('--cache', type=Path, help='26B131 OS cryptex System/Library/dyld directory')
    parser.add_argument('--resources', type=Path, help='26B131 RenderBox Versions/A/Resources')
    args = parser.parse_args()
    try:
        stage(args)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
