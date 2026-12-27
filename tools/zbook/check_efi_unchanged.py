#!/usr/bin/env python3
"""Read-only full-EFI comparison against the retained assembly preparation."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prepare_assembly as prepare


def check(a):
    review = a.review.expanduser().resolve()
    record = json.loads((review / 'review.json').read_text())
    root = prepare.efi_root(a.efi or Path(record['efi_reference']))
    actual = prepare.efi_inventory(root)
    expected_hash = record['efi_inventory_sha256_after']
    baseline = review / 'efi-inventory.json'
    if baseline.is_file():
        expected = json.loads(baseline.read_text())
        prepare.require(prepare.digest(expected) == expected_hash, 'retained EFI inventory differs')
        differences = [name for name in sorted(set(actual) | set(expected))
                       if actual.get(name) != expected.get(name)]
    else:
        differences = []
    if prepare.digest(actual) != expected_hash:
        print(json.dumps({'efi': str(root), 'differing_paths': differences}, indent=2))
        raise ValueError('EFI content, mode or link differs from the original working reference')
    print('PASS: working EFI unchanged; %d file/directory/link entries' % len(actual))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--review', type=Path, required=True)
    parser.add_argument('--efi', type=Path)
    try:
        check(parser.parse_args())
    except (OSError, ValueError, RuntimeError, KeyError) as error:
        raise SystemExit('STOP: ' + str(error))
