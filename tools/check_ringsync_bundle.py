#!/usr/bin/env python3
"""Read-only exact-file and signature check for a local ring-sync bundle."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess


def sha(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", required=True, type=Path)
    parser.add_argument("--bundle", required=True, type=Path)
    parser.add_argument("--which", required=True, choices=("input", "output"))
    args = parser.parse_args()
    record = json.loads(args.record.read_text())
    if record.get("target_build") != "26B131":
        parser.exit(1, "FAIL: unexpected target build in record\n")
    wanted = record[args.which + "_hashes"]
    found = {str(path.relative_to(args.bundle)): sha(path)
             for path in args.bundle.rglob("*") if path.is_file()}
    differing = sorted(path for path in wanted.keys() | found.keys()
                       if wanted.get(path) != found.get(path))
    for path in differing:
        print(f"MISMATCH {path}: expected {wanted.get(path, 'absent')}, found {found.get(path, 'absent')}")
    if differing:
        parser.exit(1, f"FAIL: {len(differing)} bundle files differ\n")
    result = subprocess.run(("/usr/bin/codesign", "--verify", "--deep", "--strict",
                             str(args.bundle)), capture_output=True, text=True)
    if result.returncode:
        parser.exit(1, "FAIL: bundle signature: " + (result.stderr or result.stdout))
    target = record.get("pci_id", record.get("family", "target"))
    print(f"PASS: {len(wanted)}/{len(wanted)} exact files and strict bundle signature; {args.which} for {target}")


if __name__ == "__main__":
    main()
