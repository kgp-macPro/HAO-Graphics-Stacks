#!/usr/bin/env python3
"""Combine the scoped HD 4000 RenderBox trial with HAO's repaired metallib.

Reconstruct and sign the complete framework locally, then emit the four files
HAO needs for an experimental overlay. Never writes to an installed System.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


HAO_COMMIT = "b3367205d7244fb4289a186cb487fea3f3a40235"
FRAMEWORK = Path("System/Library/PrivateFrameworks/RenderBox.framework")
VERSION = FRAMEWORK / "Versions/A"
METALLIB = VERSION / "Resources/default.metallib"
STOCK_METALLIB_SHA = "50f771b5b2564d36ab25e80b9642cf5e97fbe86e715befea1e37d8ec29252230"
REPAIRED_METALLIB_SHA = "ebd2ecbe8ef7fb1e1610fcce3228df06f110df8c647658c2077406302666a403"
BASE_MANIFEST_SHA = "870d0e362525e233f6db8cd7ca3fb37bfdb3d934732d171c1f7d1b08dad2103c"
STOCK_RESOURCES = {
    "archive.metallib": "a80e810e9185a1226113d6f229ac960a243980fbaa20c2db728be0e495c020b3",
    "Info.plist": "ed6b3f5ba921ca3465b1c8d2e7c4bc76f4b5238d89e82f840e781385580a0e41",
    "version.plist": "432c57baf5cac5ef6c02b48995c0b632424a11c7c6182b3a88cc7131c9983ef1",
}
FILES = ("RenderBox", "rbfix.dylib", "Resources/default.metallib",
         "_CodeSignature/CodeResources")


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def checksum_file(path: Path, relative: Path) -> str:
    for line in path.read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        if name == str(relative):
            return digest
    raise ValueError(f"missing checksum for {relative}")


def build(base: Path, stock_resources: Path, repairs: Path, output: Path) -> dict:
    if output.exists() or output.is_symlink():
        raise ValueError(f"output already exists: {output}")
    if sha(base / "manifest.json") != BASE_MANIFEST_SHA:
        raise ValueError("scoped HD 4000 RenderBox base manifest differs")
    base_manifest = json.loads((base / "manifest.json").read_text())
    if set(base_manifest["files"]) != {str(VERSION / name) for name in FILES}:
        raise ValueError("scoped RenderBox base has unexpected files")
    for name, item in base_manifest["files"].items():
        if sha(base / "files" / name) != item["sha256"]:
            raise ValueError(f"scoped RenderBox base file differs: {name}")
    if base_manifest["files"][str(METALLIB)]["sha256"] != STOCK_METALLIB_SHA:
        raise ValueError("scoped RenderBox base does not contain stock metallib")
    for name, expected in STOCK_RESOURCES.items():
        if sha(stock_resources / name) != expected:
            raise ValueError(f"stock RenderBox resource differs: {name}")
    record = json.loads((repairs / "build.json").read_text())
    if (record.get("commit") != HAO_COMMIT or record.get("system_build") != "26B131" or
        record.get("dirty") is not False):
        raise ValueError("HAO shader repair build differs")
    if (checksum_file(repairs / "SOURCES", METALLIB) != STOCK_METALLIB_SHA or
        checksum_file(repairs / "SHA256SUMS", METALLIB) != REPAIRED_METALLIB_SHA or
        sha(repairs / METALLIB) != REPAIRED_METALLIB_SHA):
        raise ValueError("RenderBox shader repair input or output differs")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".hd4000-renderbox-", dir=output.parent) as temp:
        root = Path(temp)
        framework = root / "RenderBox.framework"
        version = framework / "Versions/A"
        resources = version / "Resources"
        resources.mkdir(parents=True)
        for name in STOCK_RESOURCES:
            shutil.copyfile(stock_resources / name, resources / name)
        shutil.copyfile(repairs / METALLIB, resources / "default.metallib")
        for name in ("RenderBox", "rbfix.dylib"):
            destination = version / name
            shutil.copyfile(base / "files" / VERSION / name, destination)
            destination.chmod(0o755)
        (framework / "Versions/Current").symlink_to("A")
        (framework / "RenderBox").symlink_to("Versions/Current/RenderBox")
        (framework / "Resources").symlink_to("Versions/Current/Resources")
        subprocess.run(["/usr/bin/codesign", "--force", "--sign", "-",
                        "--timestamp=none", str(framework)], check=True, capture_output=True)
        subprocess.run(["/usr/bin/codesign", "--verify", "--strict", "--deep",
                        str(framework)], check=True, capture_output=True)
        overlay = root / "overlay"
        files = {}
        for name in FILES:
            source = version / name
            relative = VERSION / name
            target = overlay / "files" / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            mode = "0755" if name in ("RenderBox", "rbfix.dylib") else "0644"
            target.chmod(int(mode, 8))
            files[str(relative)] = {"sha256": sha(target), "mode": mode,
                                    "owner": "root:wheel", "flags": ["restricted"]}
        manifest = {"format": 1, "pack": "hd4000-renderbox-26b131-repaired-candidate",
                    "phase": "live-capable", "files": files}
        (overlay / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
        build_record = {"status": "HD 4000 scoped RenderBox with repaired metallib built; physical test pending",
                        "target_build": "26B131", "pci_id": "8086:0166",
                        "base_manifest_sha256": BASE_MANIFEST_SHA,
                        "repair_build_sha256": sha(repairs / "build.json"),
                        "repaired_metallib_sha256": REPAIRED_METALLIB_SHA}
        (overlay / "build.json").write_text(json.dumps(build_record, indent=2, sort_keys=True) + "\n")
        overlay.rename(output)
    return {"status": build_record["status"], "files": len(files),
            "manifest_sha256": sha(output / "manifest.json")}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--stock-resources", type=Path, required=True)
    parser.add_argument("--repairs", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(build(args.base, args.stock_resources, args.repairs, args.out), indent=2))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
