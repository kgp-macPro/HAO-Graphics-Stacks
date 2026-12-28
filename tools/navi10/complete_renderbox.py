import os
"""Reconstruct the native framework layout around the four-file overlay, without re-signing."""
from pathlib import Path
import importlib.util
import json
import shutil
import subprocess

W = Path(os.environ['HAO_NAVI10_WORK'])
c = json.loads((W / 'config.json').read_text())
spec = importlib.util.spec_from_file_location('navi10_rb_prepare', W / 'run-a/renderbox/source/prepare.py')
prepare = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prepare)
framework = W / 'candidate/complete-renderbox-framework/RenderBox.framework'
if framework.exists():
    raise ValueError('preserve existing framework proof')
version = framework / 'Versions/A'
resources = version / 'Resources'
resources.mkdir(parents=True)
for name, expected in prepare.RESOURCES.items():
    source = Path(c['native_resources']) / name
    if prepare.sha(source) != expected:
        raise ValueError('native RenderBox resource differs: ' + name)
    shutil.copyfile(source, resources / name)
(framework / 'Versions/Current').symlink_to('A')
(framework / 'RenderBox').symlink_to('Versions/Current/RenderBox')
(framework / 'Resources').symlink_to('Versions/Current/Resources')
overlay = W / 'candidate/scoped-renderbox-overlay'
m = json.loads((overlay / 'manifest.json').read_text())
prefix = Path('System/Library/PrivateFrameworks/RenderBox.framework')
for name, record in m['files'].items():
    source = overlay / 'files' / name
    if prepare.sha(source) != record['sha256']:
        raise ValueError('overlay payload differs: ' + name)
    dest = framework / Path(name).relative_to(prefix)
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, dest)
    dest.chmod(int(record['mode'], 8))
subprocess.run(['/usr/bin/codesign', '--verify', '--deep', '--strict', str(framework)], check=True)
print('PASS: complete Scoped RenderBox framework resource seal, with original overlay signatures; no re-signing or installation')
