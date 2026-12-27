#!/usr/bin/env python3
"""Build local 25G342 Kaby/Coffee Intel userspace overlay for HAO 26B131.

Apple-derived output remains local. This does not create a BootKC or a
bootable image and does not establish hardware acceleration.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import plistlib
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from intel_igpu_preflight import audit, sha256


EXT = Path("System/Library/Extensions")
FAMILIES = {
    "hd630": "5912",
    "uhd630-coffee": "3e92",
    "uhd630-comet": "9bc5",
}
COMMON = (
    "AppleIntelKBLGraphicsMTLDriver.bundle",
    "AppleIntelKBLGraphicsGLDriver.bundle",
    "AppleIntelKBLGraphicsVADriver.bundle",
    "AppleIntelKBLGraphicsVAME.bundle",
    "AppleIntelGraphicsShared.bundle",
)
EXTRACTED = {
    "AppleIntelKBLGraphicsMTLDriver.bundle": ("metal", "AppleIntelKBLGraphicsMTLDriver"),
    "AppleIntelKBLGraphicsGLDriver.bundle": ("opengl", "AppleIntelKBLGraphicsGLDriver"),
}


def command(*args: object) -> str:
    result = subprocess.run([str(x) for x in args], check=True,
                            capture_output=True, text=True)
    return result.stdout.strip()


def sign(path: Path) -> None:
    command("/usr/bin/codesign", "--force", "--sign", "-", "--timestamp=none",
            "--signature-size", "8", path)


def macho(path: Path) -> bool:
    with path.open("rb") as stream:
        return stream.read(4) == b"\xcf\xfa\xed\xfe"


def build(args: argparse.Namespace) -> dict:
    if args.out.exists() or args.out.is_symlink():
        raise ValueError(f"output already exists: {args.out}")
    donor = args.donor_extensions.resolve()
    extracted = args.extracted.resolve()
    if any(args.out.resolve().is_relative_to(root) for root in
           (Path("/System"), Path("/Library"), Path("/usr"), donor, extracted)):
        raise ValueError("output must be separate from installed system and donor inputs")
    device_id = FAMILIES[args.family]
    preflight = audit(args.kdk, donor, args.cache, device_id)
    extraction = json.loads((extracted / "manifest.json").read_text())
    if extraction["status"] != "cache-images-extracted; not an installable stack":
        raise ValueError("unexpected cache extraction status")
    if extraction["cache_sha256"] != preflight["cache_base_sha256"]:
        raise ValueError("cache extraction came from a different donor")
    bundles = (*COMMON, "AppleIntelCFLGraphicsVAME.bundle") if device_id != "5912" else COMMON
    expected_info = {record["bundle"]: record["info_sha256"]
                     for record in preflight["userspace"]}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".intel-igpu-", dir=args.out.parent) as temp:
        stage = Path(temp) / "overlay"
        root = stage / EXT
        root.mkdir(parents=True)
        for bundle in bundles:
            source = donor / bundle
            if not source.is_dir() or any(path.is_symlink() for path in source.rglob("*")):
                raise ValueError(f"missing or symlinked donor bundle: {bundle}")
            if bundle in expected_info and sha256(source / "Contents/Info.plist") != expected_info[bundle]:
                raise ValueError(f"metadata changed since preflight: {bundle}")
            shutil.copytree(source, root / bundle,
                            ignore=shutil.ignore_patterns("_CodeSignature"))
        for bundle, (role, executable) in EXTRACTED.items():
            source = extracted / executable
            if sha256(source) != extraction["images"][role]["sha256_unsigned"]:
                raise ValueError(f"extracted {role} binary changed")
            destination = root / bundle / "Contents/MacOS" / executable
            if destination.exists():
                raise ValueError(f"{bundle}: donor main executable unexpectedly exists")
            shutil.copyfile(source, destination)
            destination.chmod(0o755)
        signed = {}
        for bundle in bundles:
            folder = root / bundle
            binaries = sorted((path for path in folder.rglob("*") if path.is_file() and macho(path)),
                              key=lambda path: (-len(path.parts), str(path)))
            if bundle != "AppleIntelGraphicsShared.bundle":
                info = plistlib.loads((folder / "Contents/Info.plist").read_bytes())
                main = folder / "Contents/MacOS" / info["CFBundleExecutable"]
                if main not in binaries:
                    raise ValueError(f"{bundle}: missing main Mach-O")
                binaries.remove(main)
                binaries.append(main)
            for path in binaries:
                sign(path)
                signed[str(path.relative_to(stage))] = sha256(path)
            if bundle != "AppleIntelGraphicsShared.bundle":
                sign(folder)
                command("/usr/bin/codesign", "--verify", "--deep", "--strict", folder)
        manifest = {
            "status": "complete local Intel userspace overlay; BootKC/image/physical test pending",
            "family": args.family,
            "pci_id": preflight["device"],
            "donor_build": preflight["donor_build"],
            "target_build": preflight["target_build"],
            "kernel_kexts_to_verify": [record["bundle"] for record in preflight["kernel"]],
            "bundles": list(bundles),
            "extracted_images": extraction["images"],
            "signed_mach_o_sha256": signed,
        }
        (stage / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
        stage.rename(args.out)
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--family", choices=tuple(FAMILIES), required=True)
    parser.add_argument("--kdk", type=Path, required=True)
    parser.add_argument("--donor-extensions", type=Path, required=True)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--extracted", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(build(args), indent=2, sort_keys=True))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError,
            plistlib.InvalidFileException, json.JSONDecodeError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
