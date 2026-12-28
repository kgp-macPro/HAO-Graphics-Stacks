#!/usr/bin/env python3
"""Correct only the missing language-delete reason in an existing X299 JSON ledger.

For source/staging preparation before a future build, not a reason to rebuild
an already completed image. Does not read or modify an EFI or config.plist.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import tempfile

KEY = 'nvram-delete:7C436110-AB2A-4BBB-A880-FE41995C9F82:prev-lang:kbd'
REASON = ('Clear the retained keyboard-language value for first setup, matching '
          'the X299 reference EFI; leave prev-lang:kbd absent from NVRAM/Add.')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--target', type=Path, required=True,
                   help='pipeline/targets/x299.json or an existing staged target-data.json')
    p.add_argument('--apply', action='store_true', help='add the JSON reason; default is read-only check')
    a = p.parse_args()
    if a.target.is_symlink() or not a.target.is_file():
        p.error('target must be a regular JSON file, not a symlink')
    original = a.target.read_bytes()
    data = json.loads(original)
    ledger = data.get('platform_data', data).get('opencore_reasons')
    if not isinstance(ledger, dict):
        p.error('not a target/config-reasons JSON ledger')
    value = ledger.get(KEY)
    if isinstance(value, str) and value.strip():
        print('PASS: language-delete reason already present; file unchanged')
        return
    if not a.apply:
        p.exit(1, 'MISSING: language-delete reason in JSON metadata; EFI is not inspected or changed\n')
    ledger[KEY] = REASON
    updated = (json.dumps(data, indent=2) + '\n').encode()
    mode = stat.S_IMODE(a.target.stat().st_mode)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=a.target.parent, prefix='.language-reason-', delete=False) as f:
            temporary = Path(f.name)
            f.write(updated)
        temporary.chmod(mode)
        os.replace(temporary, a.target)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()
    print(json.dumps({'status': 'PASS', 'changed': 'one config-reasons JSON entry',
                      'before_sha256': sha(original), 'after_sha256': sha(updated),
                      'efi_modified': False, 'image_rebuild_required': False}, indent=2))


if __name__ == '__main__':
    main()
