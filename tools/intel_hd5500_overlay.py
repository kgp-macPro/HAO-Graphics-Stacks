#!/usr/bin/env python3
"""Stage OCLP's exact Broadwell selection as a local HD 5500 source candidate.

The selected files cover the graphics driver plus OCLP's OpenCL, GVA,
RenderBox shader and camera companion patches. Nothing is installed.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import plistlib
import shutil
import subprocess
import sys
import tempfile


DEVICE = "0x16168086"
COMPONENTS = {
    "12.5-23.4": (
        "System/Library/Extensions/AppleIntelBDWGraphics.kext",
        "System/Library/Extensions/AppleIntelBDWGraphicsFramebuffer.kext",
    ),
    "12.5-25": (
        "System/Library/Extensions/AppleIntelBDWGraphicsMTLDriver.bundle",
    ),
    "12.5": (
        "System/Library/Extensions/AppleIntelBDWGraphicsGLDriver.bundle",
        "System/Library/Extensions/AppleIntelBDWGraphicsVADriver.bundle",
        "System/Library/Extensions/AppleIntelBDWGraphicsVAME.bundle",
        "System/Library/Extensions/AppleIntelGraphicsShared.bundle",
        "System/Library/Frameworks/OpenCL.framework",
        "System/Library/PrivateFrameworks/AppleGVA.framework",
        "System/Library/PrivateFrameworks/AppleGVACore.framework",
    ),
    "26.0-3802": (
        "System/Library/PrivateFrameworks/RenderBox.framework/Versions/A/Resources/default.metallib",
    ),
    "14.0 Beta 1": (
        "System/Library/LaunchDaemons/com.apple.cmio.AppleCameraAssistant.plist",
        "System/Library/Frameworks/CoreMediaIO.framework",
    ),
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def run(*items: object) -> None:
    subprocess.run([str(x) for x in items], check=True, capture_output=True)


def verify_binding(root: Path) -> dict:
    found = {}
    for name in ("AppleIntelBDWGraphics.kext", "AppleIntelBDWGraphicsFramebuffer.kext"):
        info = root / "12.5-23.4/System/Library/Extensions" / name / "Contents/Info.plist"
        data = plistlib.loads(info.read_bytes())
        matches = [key for key, personality in data.get("IOKitPersonalities", {}).items()
                   if DEVICE in (personality.get("IOPCIPrimaryMatch", "") + " " +
                                 personality.get("IOPCIMatch", "")).lower().split()]
        if not matches:
            raise ValueError(f"{name} does not match 8086:1616")
        found[name] = {"info_sha256": sha256(info), "personalities": matches,
                       "version": data.get("CFBundleVersion")}
    return found


def build(dmg_root: Path, output: Path) -> dict:
    if output.exists() or output.is_symlink():
        raise ValueError(f"output already exists: {output}")
    if not dmg_root.is_dir():
        raise ValueError("mounted, read-only OCLP Universal-Binaries image is missing")
    binding = verify_binding(dmg_root)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".hd5500-", dir=output.parent) as temp:
        stage = Path(temp) / "overlay"
        files = {}
        for version, relatives in COMPONENTS.items():
            for relative in relatives:
                source, destination = dmg_root / version / relative, stage / relative
                if not source.exists() or source.is_symlink():
                    raise ValueError(f"missing OCLP component: {version}/{relative}")
                destination.parent.mkdir(parents=True, exist_ok=True)
                if source.is_dir():
                    shutil.copytree(source, destination, symlinks=True)
                else:
                    shutil.copy2(source, destination)
                for path in ([destination] if destination.is_file() else destination.rglob("*")):
                    if path.is_file() and not path.is_symlink():
                        files[str(path.relative_to(stage))] = {
                            "source_version": version, "sha256": sha256(path),
                        }
        record = {
            "status": "HD 5500 OCLP donor selection assembled; no HAO image or physical result",
            "pci_id": "8086:1616",
            "target_build": "26B131",
            "binding": binding,
            "components": {version: list(paths) for version, paths in COMPONENTS.items()},
            "files": files,
            "signing": "OCLP source signatures retained; target image must sign and validate installed copies",
            "renderbox": "default.metallib donor included; driver-side adapter is a separate untested variant",
        }
        (stage / "manifest.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
        stage.rename(output)
    return {"status": record["status"], "files": len(files),
            "components": sum(len(v) for v in COMPONENTS.values()),
            "manifest_sha256": sha256(output / "manifest.json")}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--oclp-dmg-root", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(build(args.oclp_dmg_root, args.out), indent=2))
    except (OSError, ValueError, plistlib.InvalidFileException,
            subprocess.CalledProcessError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
