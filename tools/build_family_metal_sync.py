#!/usr/bin/env python3
"""Build the final full-sync family candidate from pinned GPU/RenderBox inputs.

The legacy ring-only output is an offline intermediate, never an installation
step. This wrapper keeps both upstream inputs explicit and verifies that the
intermediate matches the published family reference before replacing its helper.
"""
import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('hao_sync_upgrade', HERE / 'stage_metal_sync_upgrade.py')
assert spec and spec.loader
upgrade = importlib.util.module_from_spec(spec)
spec.loader.exec_module(upgrade)
FAMILIES = sorted(set(upgrade.REFS) - {'radeonvii', 'rx6800xt-mpsgraph', 'rx6900xt-mpsgraph'})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--family', choices=FAMILIES, required=True)
    for name in ('role', 'base-kit', 'kit', 'hao', 'clang', 'sdk', 'out'):
        p.add_argument('--' + name, type=Path, required=True)
    p.add_argument('--renderbox-overlay', type=Path)
    p.add_argument('--system-root', type=Path)
    a = p.parse_args()
    upgrade.require(not a.out.exists(), 'output must be a new local directory')
    upgrade.engine.check_kit(a.kit)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    carrier = upgrade.REFS[a.family]['kind'] == 'renderbox'
    if carrier:
        upgrade.require(a.renderbox_overlay and a.system_root,
                        'RenderBox carrier requires --renderbox-overlay and --system-root')
    with tempfile.TemporaryDirectory(prefix='hao-offline-ring-input-', dir=a.out.parent) as temp:
        base = Path(temp) / 'base'
        script = HERE / ('stage_renderbox_ringsync_trial.py' if carrier else 'stage_family_ringsync_trial.py')
        cmd = [sys.executable, '-B', str(script), '--family', a.family,
               '--role', str(a.role.resolve()), '--kit', str(a.base_kit.resolve()),
               '--hao', str(a.hao.resolve()), '--clang', str(a.clang.resolve()),
               '--sdk', str(a.sdk.resolve()), '--out', str(base)]
        if carrier:
            cmd += ['--renderbox-overlay', str(a.renderbox_overlay.resolve()),
                    '--system-root', str(a.system_root.resolve())]
        upgrade.run(*cmd)
        container = base / ('complete-framework' if carrier else 'complete-bundle') / upgrade.REFS[a.family]['container']
        args = argparse.Namespace(target=a.family, input=container, kit=a.kit,
                                  clang=a.clang, sdk=a.sdk, out=a.out)
        result = upgrade.build(args)
        base_record = json.loads((base / 'source-record.json').read_text())
        (a.out / 'base-build-record.json').write_text(json.dumps(base_record, indent=2, sort_keys=True) + '\n')
    print(json.dumps({key:result[key] for key in ('target', 'helper_sha256', 'overlay_manifest_sha256', 'physical_status')}, indent=2))


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        raise SystemExit('STOP: ' + str(error))
