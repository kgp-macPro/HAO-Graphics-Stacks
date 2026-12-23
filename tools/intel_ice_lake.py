#!/usr/bin/env python3
"""Build the pinned Tahoe Ice Lake userspace source layer offline.

Apple programs stay in a local build directory. This is not a BootKC, image,
EFI or hardware qualification.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import plistlib
import shutil
import subprocess
import sys
import tempfile

from intel_igpu_extract import EXTRACTOR_SHA256, CHECKER_SHA256

EXT = Path("System/Library/Extensions")
DONOR = "25G342"
TARGET = "26B131"
KEXTS = ("AppleIntelICLGraphics.kext", "AppleIntelICLLPGraphicsFramebuffer.kext")
BUNDLES = ("AppleIntelICLGraphicsMTLDriver.bundle",
           "AppleIntelICLGraphicsGLDriver.bundle",
           "AppleIntelICLGraphicsVADriver.bundle",
           "AppleIntelICLLPGraphicsVAME.bundle",
           "AppleIntelGraphicsShared.bundle")
EXTRACTED = ("AppleIntelICLGraphicsMTLDriver", "AppleIntelICLGraphicsGLDriver")
# Only accelerator/framebuffer pairs for supported G4/G7 variants are enabled.
IDS = ("8a51", "8a52", "8a53", "8a5a", "8a5c")


def sha(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def version(path: Path) -> str:
    return plistlib.loads(path.read_bytes())["ProductBuildVersion"]


def info(bundle: Path) -> dict:
    return plistlib.loads((bundle / "Contents/Info.plist").read_bytes())


def matches(bundle: Path) -> set[str]:
    result = set()
    for personality in info(bundle).get("IOKitPersonalities", {}).values():
        for key in ("IOPCIMatch", "IOPCIPrimaryMatch"):
            result.update(personality.get(key, "").lower().split())
    return result


def build(args: argparse.Namespace) -> dict:
    if args.out.exists() or args.out.is_symlink():
        raise ValueError("output must be new")
    if any(args.out.resolve().is_relative_to(root) for root in
           (Path("/System"), Path("/Library"), Path("/usr"),
            args.stock_role.resolve(), args.kdk.resolve(), args.cache.resolve().parent)):
        raise ValueError("output must be separate from installed system and donor inputs")
    if sha(args.extractor) != EXTRACTOR_SHA256 or sha(args.checker) != CHECKER_SHA256:
        raise ValueError("HAO cache extractor/checker differs from pinned source")
    if version(args.kdk / "System/Library/CoreServices/SystemVersion.plist") != DONOR:
        raise ValueError("KDK donor build differs")
    if version(args.cache.parent / "SystemVersion.plist") != DONOR:
        raise ValueError("dyld cache donor build differs")
    stock = args.stock_role / "payload/extensions" / EXT
    kdk = args.kdk / EXT
    binding = {}
    for name in KEXTS:
        a, b = stock / name, kdk / name
        if sha(a / "Contents/Info.plist") != sha(b / "Contents/Info.plist"):
            raise ValueError(f"stock/KDK metadata differs: {name}")
        metadata = info(b)
        if metadata.get("CFBundleVersion") != "24.0.5":
            raise ValueError(f"unexpected Ice Lake kext version: {name}")
        program = b / "Contents/MacOS" / metadata["CFBundleExecutable"]
        if not program.is_file():
            raise ValueError(f"KDK kernel program missing: {name}")
        binding[name] = {"bundle_id": metadata["CFBundleIdentifier"],
                         "info_sha256": sha(b / "Contents/Info.plist"),
                         "program_sha256": sha(program),
                         "ids": sorted(matches(b)),
                         "dependencies": metadata.get("OSBundleLibraries", {})}
    common = set.intersection(*(set(row["ids"]) for row in binding.values()))
    if any(f"0x{device}8086" not in common for device in IDS):
        raise ValueError("supported Ice Lake ID lacks paired stock binding")
    cache_images = set((args.cache.with_name(args.cache.name + ".map")).read_text().splitlines())
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ice-lake-", dir=args.out.parent) as temp:
        stage = Path(temp) / "base"
        root = stage / EXT
        root.mkdir(parents=True)
        for name in BUNDLES:
            source = stock / name
            if not source.is_dir() or any(p.is_symlink() for p in source.rglob("*")):
                raise ValueError(f"missing or symlinked donor bundle: {name}")
            if name != "AppleIntelGraphicsShared.bundle":
                metadata = info(source)
                if metadata.get("CFBundleVersion") != "24.0.5":
                    raise ValueError(f"unexpected userspace version: {name}")
            shutil.copytree(source, root / name)
        programs = {}
        environment = dict(os.environ, LC_ALL="en_US.ISO8859-1", PYTHONUTF8="0")
        for executable in EXTRACTED:
            name = executable + ".bundle"
            image = f"/{EXT}/{name}/Contents/MacOS/{executable}"
            if image not in cache_images:
                raise ValueError(f"cache map lacks {image}")
            path = root / name / "Contents/MacOS" / executable
            if path.exists():
                raise ValueError(f"stock main executable unexpectedly exists: {name}")
            report = Path(temp) / (executable + "-extraction.json")
            subprocess.run([sys.executable, "-I", str(args.extractor), "extract",
                            str(args.cache.parent), "x86_64h", image, str(path),
                            "--report", str(report)], check=True, capture_output=True,
                           text=True, env=environment)
            checked = subprocess.run([sys.executable, str(args.checker), str(path),
                                      str(report)], capture_output=True, text=True,
                                     env=environment)
            if not checked.stdout:
                raise ValueError(f"no structural checker report: {name}")
            audit = json.loads(checked.stdout)
            unexpected = [error for error in audit["errors"]
                          if not error.startswith("instruction Ivy Bridge lacks:")]
            if unexpected:
                raise ValueError(f"structural errors in {name}: {unexpected[:3]}")
            path.chmod(0o755)
            programs[name] = {"cache_image": image, "sha256_unsigned": sha(path),
                              "ivy_bridge_instruction_notices": len(audit["errors"]),
                              "decoding_artifacts": len(audit["decoding_artifacts"]),
                              "structural_errors": 0}
        files = {}
        for path in sorted(stage.rglob("*")):
            if path.is_file():
                files[str(path.relative_to(stage))] = sha(path)
        record = {"family": "ice", "donor_build": DONOR, "target_build": TARGET,
                  "status": "offline Ice Lake userspace source layer; BootKC and hardware open",
                  "pci_ids": ["8086:" + value for value in IDS],
                  "kernel_binding": binding, "userspace_programs": programs,
                  "cache_sha256": sha(args.cache), "files": files}
        (stage / "manifest.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
        stage.rename(args.out)
    return record


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("kdk", "stock-role", "cache", "extractor", "checker", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    arguments = parser.parse_args()
    try:
        print(json.dumps(build(arguments), indent=2, sort_keys=True))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError,
            json.JSONDecodeError, plistlib.InvalidFileException) as error:
        parser.exit(1, f"FAIL: {error}\n")
