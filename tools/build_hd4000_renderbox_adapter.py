#!/usr/bin/env python3
"""Build lythka's pinned HD 4000 RenderBox runtime adapter offline.

This compiles only the runtime dylib. The full upstream Metal probe requires
Apple's separate Metal Toolchain and must be run on an HD 4000 target.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys


HAO_COMMIT = "b3367205d7244fb4289a186cb487fea3f3a40235"
SOURCE_SUBDIR = Path("patches/golden-gate-metal-framebuffer/build/src")
SOURCE_SHA256 = {
    "encoder.m": "a019bddaad6fdec94f6de6993efb4fec6ae0c237a4be08348b848ae4ccab5917",
    "frontend.mm": "67479ef0e5c38ad2e20c3036fb5d80f4a728c7f030545cf9fcec9dd5bf1dfd63",
    "lower.cpp": "9d0e8afaf448a4704f0a4d71c7d5be5adddbadb8daf41919ad5a42527ff892f7",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(command: list[str], environment: dict[str, str] | None = None) -> str:
    return subprocess.run(command, check=True, capture_output=True,
                          text=True, env=environment).stdout.strip()


def build(hao: Path, output: Path, sdk: Path) -> dict:
    if output.exists() or output.is_symlink():
        raise ValueError(f"output already exists: {output}")
    if not sdk.is_dir():
        raise ValueError("macOS SDK is missing")
    if run(["/usr/bin/git", "-C", str(hao), "rev-parse", "HEAD"]) != HAO_COMMIT:
        raise ValueError("HAO source is not the pinned HD 4000 commit")
    source = hao / SOURCE_SUBDIR
    inputs = [source / name for name in SOURCE_SHA256]
    if not all(path.is_file() for path in inputs):
        raise ValueError("HD 4000 framebuffer adapter source is incomplete")
    if any(sha256(path) != SOURCE_SHA256[path.name] for path in inputs):
        raise ValueError("HD 4000 framebuffer adapter source differs from pinned revision")
    output.mkdir(parents=True)
    environment = dict(os.environ, SDKROOT=str(sdk))
    obj = output / "system.o"
    dylib = output / "libmetal-framebuffer.dylib"
    run(["xcrun", "clang", "-arch", "x86_64", "-mmacosx-version-min=13.0",
         "-fobjc-arc", "-Wall", "-Wextra", "-Werror", "-Wno-deprecated-declarations",
         "-DFB_SYSTEM=1", "-c", str(inputs[0]), "-o", str(obj)], environment)
    run(["xcrun", "clang++", "-std=c++17", "-arch", "x86_64",
         "-mmacosx-version-min=13.0", "-fobjc-arc", "-Wall", "-Wextra", "-Werror",
         "-Wno-deprecated-declarations", "-dynamiclib", "-framework", "Foundation",
         "-install_name", "/usr/lib/libmetal-framebuffer.dylib", str(obj),
         str(inputs[1]), str(inputs[2]), "-o", str(dylib)], environment)
    run(["/usr/bin/codesign", "--force", "--sign", "-", "--timestamp=none", str(dylib)])
    run(["/usr/bin/codesign", "--verify", "--strict", str(dylib)])
    record = {
        "status": "HD 4000 RenderBox runtime compiled; upstream Metal probe and physical test pending",
        "hao_commit": HAO_COMMIT,
        "sdk": str(sdk),
        "source_sha256": {str(path.relative_to(hao)): sha256(path) for path in inputs},
        "dylib_sha256": sha256(dylib),
        "architecture": run(["/usr/bin/lipo", "-archs", str(dylib)]),
        "install_name": "/usr/lib/libmetal-framebuffer.dylib",
        "integration": "HAO golden-gate-metal-framebuffer recipe and OCLP HD 4000 driver; no direct copy into a system",
    }
    (output / "manifest.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
    return record


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hao", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--sdk", type=Path, default=Path(
        "/Library/Developer/CommandLineTools/SDKs/MacOSX26.5.sdk"))
    args = parser.parse_args()
    try:
        print(json.dumps(build(args.hao, args.output, args.sdk), indent=2, sort_keys=True))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
