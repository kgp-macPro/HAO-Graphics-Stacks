#!/usr/bin/env python3
"""Read-only Tahoe donor audit for three independently selected Intel iGPUs.

This verifies source inventory and exact stock PCI binding. It does not build
an overlay, change a donor, install a driver, or qualify GPU acceleration.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import plistlib
import subprocess
import sys


DONOR_BUILD = "25G342"
TARGET_BUILD = "26B131"
DEVICES = {
    "5912": ("Kaby Lake HD 630", "AppleIntelKBLGraphicsFramebuffer.kext"),
    "3e92": ("Coffee Lake UHD 630", "AppleIntelCFLGraphicsFramebuffer.kext"),
    "9bc5": ("Comet Lake UHD 630", "AppleIntelCFLGraphicsFramebuffer.kext"),
}
ACCELERATOR = "AppleIntelKBLGraphics.kext"
USERSPACE = (
    "AppleIntelKBLGraphicsMTLDriver.bundle",
    "AppleIntelKBLGraphicsGLDriver.bundle",
    "AppleIntelKBLGraphicsVADriver.bundle",
    "AppleIntelKBLGraphicsVAME.bundle",
)
SHARED_FILES = (
    "Contents/MacOS/libISAProfilerDyn.dylib",
    "Contents/MacOS/libigc.dylib",
    "Contents/MacOS/libMTLIGCCompilerPlugin.dylib",
    "Contents/Resources/runtime.igc64.split",
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def architectures(path: Path) -> list[str]:
    result = subprocess.run(
        ["/usr/bin/lipo", "-archs", str(path)],
        check=True, capture_output=True, text=True,
    )
    archs = result.stdout.split()
    if not {"x86_64", "x86_64h"}.intersection(archs):
        raise ValueError(f"{path.name}: no Intel x86_64 architecture")
    return archs


def bundle_info(bundle: Path) -> tuple[dict, Path, Path]:
    info_path = bundle / "Contents/Info.plist"
    info = plistlib.loads(info_path.read_bytes())
    executable = info.get("CFBundleExecutable")
    if not isinstance(executable, str) or not executable:
        raise ValueError(f"{bundle.name}: missing CFBundleExecutable")
    return info, info_path, bundle / "Contents/MacOS" / executable


def matching_personality(info: dict, device_id: str) -> dict:
    token = f"0x{device_id}8086"
    for name, personality in info.get("IOKitPersonalities", {}).items():
        if not isinstance(personality, dict):
            continue
        for key in ("IOPCIPrimaryMatch", "IOPCIMatch"):
            value = personality.get(key)
            if isinstance(value, str) and token in value.lower().split():
                return {
                    "name": name,
                    "match_key": key,
                    "exact_match": token,
                    "io_class": personality.get("IOClass"),
                }
    raise ValueError(f"{info.get('CFBundleIdentifier')}: no exact {token} personality")


def kernel_record(root: Path, name: str, device_id: str) -> dict:
    info, info_path, executable = bundle_info(root / name)
    if not executable.is_file():
        raise ValueError(f"{name}: KDK executable missing")
    return {
        "bundle": name,
        "bundle_id": info.get("CFBundleIdentifier"),
        "version": info.get("CFBundleVersion"),
        "info_sha256": sha256(info_path),
        "executable_sha256": sha256(executable),
        "architectures": architectures(executable),
        "personality": matching_personality(info, device_id),
    }


def user_record(root: Path, name: str, cache_images: set[str]) -> dict:
    info, info_path, executable = bundle_info(root / name)
    image = f"/System/Library/Extensions/{name}/Contents/MacOS/{executable.name}"
    record = {
        "bundle": name,
        "bundle_id": info.get("CFBundleIdentifier"),
        "version": info.get("CFBundleVersion"),
        "info_sha256": sha256(info_path),
        "executable": executable.name,
    }
    if executable.is_file():
        record["source"] = "donor-extension-file"
        record["executable_sha256"] = sha256(executable)
        record["architectures"] = architectures(executable)
    elif image in cache_images:
        record["source"] = "indexed-in-dyld-cache; not yet extracted"
        record["cache_image"] = image
    else:
        raise ValueError(f"{name}: executable absent from donor and cache map")
    companion = root / name / "Contents/MacOS/libigdmd.dylib"
    if name.endswith(("MTLDriver.bundle", "GLDriver.bundle")):
        if not companion.is_file():
            raise ValueError(f"{name}: libigdmd.dylib missing")
        record["libigdmd_sha256"] = sha256(companion)
        record["libigdmd_architectures"] = architectures(companion)
    return record


def audit(kdk: Path, donor: Path, cache: Path, device_id: str) -> dict:
    if device_id not in DEVICES:
        raise ValueError(f"{device_id}: outside the three audited PCI IDs")
    label, framebuffer = DEVICES[device_id]
    if cache.name != "dyld_shared_cache_x86_64h":
        raise ValueError("expected a Tahoe x86_64h dyld cache")
    cache_map = cache.with_name(cache.name + ".map")
    system_version = cache.with_name("SystemVersion.plist")
    version = plistlib.loads(system_version.read_bytes())
    if version.get("ProductBuildVersion") != DONOR_BUILD:
        raise ValueError("cache SystemVersion.plist does not match 25G342")
    if DONOR_BUILD not in kdk.name:
        raise ValueError("KDK directory name does not match 25G342")
    cache_images = {
        line.strip()
        for line in cache_map.read_text().splitlines()
        if line.startswith("/System/Library/Extensions/")
    }
    kdk_root = kdk / "System/Library/Extensions"
    if not kdk_root.is_dir():
        raise ValueError("KDK has no System/Library/Extensions directory")
    kernel = [kernel_record(kdk_root, name, device_id)
              for name in (ACCELERATOR, framebuffer)]
    names = (*USERSPACE, "AppleIntelCFLGraphicsVAME.bundle") if framebuffer.startswith("AppleIntelCFL") else USERSPACE
    userspace = [user_record(donor, name, cache_images) for name in names]
    for record in (*kernel, *userspace):
        if record["version"] != "24.0.5":
            raise ValueError(f"{record['bundle']}: unexpected 25G342 version")
    shared = donor / "AppleIntelGraphicsShared.bundle"
    shared_files = []
    for relative in SHARED_FILES:
        path = shared / relative
        item = {"path": f"{shared.name}/{relative}", "sha256": sha256(path)}
        if path.suffix == ".dylib":
            item["architectures"] = architectures(path)
        shared_files.append(item)
    return {
        "status": "donor-inventory-and-exact-pci-binding-passed",
        "scope": "read-only 25G342 audit; no complete overlay, HAO role, BootKC or physical graphics claim",
        "target_build": TARGET_BUILD,
        "donor_build": DONOR_BUILD,
        "device": f"8086:{device_id}",
        "family": label,
        "cache_base_sha256": sha256(cache),
        "cache_map_sha256": sha256(cache_map),
        "kernel": kernel,
        "userspace": userspace,
        "shared_files": shared_files,
        "next_gates": [
            "extract and validate cache-only Metal and OpenGL executables",
            "build and verify a complete Intel userspace overlay and HAO extensions role",
            "bind the final board-specific BootKC and confirm actual PCI attachment",
            "physically test display, Metal render/compute readback and recovery",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kdk", type=Path, required=True)
    parser.add_argument("--donor-extensions", type=Path, required=True)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--device-id", required=True, choices=tuple(DEVICES))
    args = parser.parse_args()
    try:
        result = audit(args.kdk, args.donor_extensions, args.cache, args.device_id)
    except (OSError, ValueError, plistlib.InvalidFileException,
            subprocess.CalledProcessError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
