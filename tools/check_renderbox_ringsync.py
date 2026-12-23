#!/usr/bin/env python3
"""Read-only hash and signature check for a scoped RenderBox ring-sync trial."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess


RB = Path("System/Library/PrivateFrameworks/RenderBox.framework/Versions/A")


def sha(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", type=Path, required=True)
    parser.add_argument("--framework", type=Path, required=True)
    parser.add_argument("--which", choices=("input", "output"), required=True)
    args = parser.parse_args()
    record = json.loads(args.record.read_text())
    if record.get("target_build") != "26B131":
        parser.exit(1, "FAIL: unexpected target build\n")
    if args.which == "input":
        wanted = {name.removeprefix(str(RB) + "/"): value
                  for name, value in record["input_renderbox_sha256"].items()}
    else:
        wanted = record["output_sha256"]
    differing = []
    for relative, expected in wanted.items():
        path = args.framework / "Versions/A" / relative
        actual = sha(path) if path.is_file() else "absent"
        if actual != expected:
            differing.append((relative, expected, actual))
    for relative, expected, actual in differing:
        print(f"MISMATCH {relative}: expected {expected}, found {actual}")
    if differing:
        parser.exit(1, f"FAIL: {len(differing)} RenderBox files differ\n")
    result = subprocess.run(("/usr/bin/codesign", "--verify", "--deep", "--strict",
                             str(args.framework)), capture_output=True, text=True)
    if result.returncode:
        parser.exit(1, "FAIL: framework signature: " + (result.stderr or result.stdout))
    print(f"PASS: {len(wanted)}/{len(wanted)} RenderBox files and strict signature; "
          f"{args.which} for {record['family']}")


if __name__ == "__main__":
    main()
