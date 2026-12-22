#!/usr/bin/env python3
"""Extract the two cache-only 25G342 Kaby Lake graphics executables locally.

The result is an unsigned research input, not an installable Golden Gate stack.
No installed volume, EFI, snapshot or public repository is modified.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from intel_igpu_preflight import DONOR_BUILD, audit


IMAGES = {
    "metal": ("AppleIntelKBLGraphicsMTLDriver.bundle", "AppleIntelKBLGraphicsMTLDriver"),
    "opengl": ("AppleIntelKBLGraphicsGLDriver.bundle", "AppleIntelKBLGraphicsGLDriver"),
}
EXTRACTOR_SHA256 = "f6c2f712537de58134dcdfb8d8c26362988a5252defa377b8de5a63dd8439af6"
CHECKER_SHA256 = "78af1bf42a3e266d3f78c3475def4757cf6e62929062809711569158fe1701c8"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def build(args: argparse.Namespace) -> dict:
    if args.output.exists():
        raise ValueError(f"output already exists: {args.output}")
    if not args.extractor.is_file() or not args.checker.is_file():
        raise ValueError("pinned HAO extractor or checker is missing")
    if sha256(args.extractor) != EXTRACTOR_SHA256 or sha256(args.checker) != CHECKER_SHA256:
        raise ValueError("HAO cache extractor/checker differs from pinned source")
    # All three PCI IDs share these Kaby userspace executables; require all
    # three stock bindings before treating the extraction as their input.
    binding = {
        device: audit(args.kdk, args.donor_extensions, args.cache, device)["status"]
        for device in ("5912", "3e92", "9bc5")
    }
    args.output.mkdir(parents=True)
    environment = dict(os.environ, LC_ALL="en_US.ISO8859-1", PYTHONUTF8="0")
    records = {}
    for role, (bundle, executable) in IMAGES.items():
        image = f"/System/Library/Extensions/{bundle}/Contents/MacOS/{executable}"
        destination = args.output / executable
        extraction_report = args.output / f"{role}-extraction.json"
        subprocess.run(
            [str(args.python), "-I", str(args.extractor), "extract", str(args.cache.parent),
             "x86_64h", image, str(destination), "--report", str(extraction_report)],
            check=True, capture_output=True, text=True, env=environment,
        )
        checked = subprocess.run(
            [str(args.python), str(args.checker), str(destination), str(extraction_report)],
            capture_output=True, text=True, env=environment,
        )
        if not checked.stdout:
            raise ValueError(f"{role}: no structural checker report: {checked.stderr.strip()}")
        result = json.loads(checked.stdout)
        (args.output / f"{role}-check.json").write_text(json.dumps(result, indent=2) + "\n")
        unexpected = [error for error in result["errors"]
                      if not error.startswith("instruction Ivy Bridge lacks:")]
        if unexpected:
            raise ValueError(f"{role}: structural errors: {unexpected[:3]}")
        records[role] = {
            "cache_image": image,
            "sha256_unsigned": sha256(destination),
            "architectures": subprocess.run(
                ["/usr/bin/lipo", "-archs", str(destination)], check=True,
                capture_output=True, text=True,
            ).stdout.split(),
            "ivy_bridge_instruction_notices": len(result["errors"]),
            "decoding_artifacts": len(result["decoding_artifacts"]),
            "structural_errors": 0,
        }
    manifest = {
        "status": "cache-images-extracted; not an installable stack",
        "donor_build": DONOR_BUILD,
        "cache_sha256": sha256(args.cache),
        "extractor_sha256": sha256(args.extractor),
        "checker_sha256": sha256(args.checker),
        "pci_bindings": binding,
        "images": records,
    }
    (args.output / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kdk", type=Path, required=True)
    parser.add_argument("--donor-extensions", type=Path, required=True)
    parser.add_argument("--cache", type=Path, required=True,
                        help="full path to dyld_shared_cache_x86_64h")
    parser.add_argument("--extractor", type=Path, required=True)
    parser.add_argument("--checker", type=Path, required=True)
    parser.add_argument("--python", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(build(args), indent=2, sort_keys=True))
    except (OSError, ValueError, subprocess.CalledProcessError, KeyError,
            json.JSONDecodeError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
