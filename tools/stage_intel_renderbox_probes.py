#!/usr/bin/env python3
"""Build local, read-only RenderBox capability probes for Intel iGPU targets.

Each profile is an investigation candidate. None contains a RenderBox patch.
Run only on the matching physical Intel GPU and record the exact Metal name.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys


SOURCE = Path(__file__).with_name("navi21_renderbox_probe.m")
PROFILES = {
    "hd4000": {
        "pci_id": "8086:0166", "family": "Ivy Bridge HD 4000",
        "driver_route": "lythka HAO intel-hd4000 pack with OCLP legacy Metal",
        "renderbox_route": "lythka golden-gate-metal-framebuffer driver-side AIR adapter",
        "independent_physical_reference": "StefanAlMare MacBookPro9,1; confirm active iGPU in dual-GPU setup",
    },
    "hd5500": {
        "pci_id": "8086:1616", "family": "Broadwell HD 5500",
        "driver_route": "older Apple/OCLP donor inventory required",
        "renderbox_route": "select only after Metal readback and target framebuffer probe",
    },
    "hd630": {
        "pci_id": "8086:5912", "family": "Kaby Lake HD 630",
        "driver_route": "stock 25G342 Kaby Lake accelerator and framebuffer; full overlay pending",
        "renderbox_route": "select only after target framebuffer probe",
    },
    "uhd630-coffee": {
        "pci_id": "8086:3e92", "family": "Coffee Lake UHD 630",
        "driver_route": "stock 25G342 Kaby accelerator and Coffee framebuffer; full overlay pending",
        "renderbox_route": "select only after target framebuffer probe",
    },
    "uhd630-comet": {
        "pci_id": "8086:9bc5", "family": "Comet Lake UHD 630",
        "driver_route": "stock 25G342 Kaby accelerator and Coffee framebuffer; full overlay pending",
        "renderbox_route": "select only after target framebuffer probe",
    },
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def build(output: Path, sdk: Path) -> dict:
    if output.exists():
        raise ValueError(f"output already exists: {output}")
    if not SOURCE.is_file() or not sdk.is_dir():
        raise ValueError("probe source or macOS SDK is missing")
    output.mkdir(parents=True)
    executable = output / "intel-renderbox-probe"
    subprocess.run(
        ["/usr/bin/clang", "-isysroot", str(sdk), "-fobjc-arc", "-framework",
         "Foundation", "-framework", "Metal", "-x", "objective-c", str(SOURCE),
         "-o", str(executable)],
        check=True, capture_output=True, text=True,
    )
    manifest = {
        "status": "read-only RenderBox investigation; no patch or installable driver",
        "source": str(SOURCE.relative_to(SOURCE.parent.parent)),
        "source_sha256": sha256(SOURCE),
        "executable_sha256": sha256(executable),
        "sdk": str(sdk),
        "targets": PROFILES,
        "run": "./intel-renderbox-probe 'exact Metal device name'",
        "qualification": (
            "Confirm PCI identity and active Intel Metal device on target; record "
            "framebufferRead, explicit-copy and native readback before choosing an adapter."
        ),
    }
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--sdk", type=Path, default=Path(
        "/Library/Developer/CommandLineTools/SDKs/MacOSX26.5.sdk"))
    args = parser.parse_args()
    try:
        print(json.dumps(build(args.output, args.sdk), indent=2, sort_keys=True))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
