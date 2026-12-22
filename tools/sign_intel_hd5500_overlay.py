#!/usr/bin/env python3
"""Sign and verify a local HD 5500 OCLP candidate without installing it."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from intel_igpu_preflight import sha256


CODE_SUFFIXES = {".kext", ".bundle", ".framework", ".plugin"}


def command(*args: object) -> None:
    result = subprocess.run([str(x) for x in args], capture_output=True, text=True)
    if result.returncode:
        raise ValueError(f"{' '.join(str(x) for x in args[:3])}: {result.stderr.strip()[-1000:]}")


def mach_o(path: Path) -> bool:
    if path.is_symlink() or not path.is_file():
        return False
    with path.open("rb") as stream:
        return stream.read(4) == b"\xcf\xfa\xed\xfe"


def complete_code_object(path: Path) -> bool:
    if path.suffix == ".framework":
        return ((path / "Versions/A" / path.stem).is_file() and
                (path / "Versions/A/Resources/Info.plist").is_file())
    info = path / "Contents/Info.plist"
    if not info.is_file():
        return False
    import plistlib
    executable = plistlib.loads(info.read_bytes()).get("CFBundleExecutable")
    return bool(executable and (path / "Contents/MacOS" / executable).is_file())


def build(source: Path, output: Path) -> dict:
    if output.exists() or output.is_symlink():
        raise ValueError(f"output already exists: {output}")
    source_record = json.loads((source / "manifest.json").read_text())
    if source_record["pci_id"] != "8086:1616":
        raise ValueError("input is not the selected HD 5500 overlay")
    for relative, item in source_record["files"].items():
        path = source / relative
        if not path.is_file() or sha256(path) != item["sha256"]:
            raise ValueError(f"input file changed: {relative}")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".hd5500-sign-", dir=output.parent) as temp:
        stage = Path(temp) / "overlay"
        shutil.copytree(source, stage, symlinks=True)
        binaries = sorted((p for p in stage.rglob("*") if mach_o(p)),
                          key=lambda p: (-len(p.parts), str(p)))
        for path in binaries:
            command("/usr/bin/codesign", "--force", "--sign", "-", "--timestamp=none", path)
        code = sorted((p for p in stage.rglob("*") if p.is_dir() and not p.is_symlink() and
                       p.suffix in CODE_SUFFIXES and complete_code_object(p)),
                      key=lambda p: (-len(p.parts), str(p)))
        partial = sorted(str(p.relative_to(stage)) for p in stage.rglob("*")
                         if p.is_dir() and not p.is_symlink() and p.suffix in CODE_SUFFIXES
                         and not complete_code_object(p))
        for path in code:
            command("/usr/bin/codesign", "--force", "--sign", "-", "--timestamp=none", path)
        for path in code:
            command("/usr/bin/codesign", "--verify", "--deep", "--strict", path)
        for path in binaries:
            command("/usr/bin/codesign", "--verify", "--strict", path)
        source_record["status"] = "HD 5500 local OCLP source candidate signed; no HAO image or physical result"
        source_record["signing"] = "ad hoc signed local copy; all recognized code objects verified"
        for relative, item in source_record["files"].items():
            item["sha256"] = sha256(stage / relative)
        new_files = [path for path in stage.rglob("*") if path.is_file() and not path.is_symlink() and
                     str(path.relative_to(stage)) not in source_record["files"] and
                     path.name not in ("manifest.json", "renderbox-candidate.json")]
        for path in new_files:
            source_record["files"][str(path.relative_to(stage))] = {
                "source_version": "local code signature", "sha256": sha256(path)}
        record = {
            "status": source_record["status"],
            "source_manifest_sha256": sha256(source / "manifest.json"),
            "signed_mach_o": len(binaries), "verified_code_objects": len(code),
            "partial_merge_roots": partial,
            "shared_bundle_note": "AppleIntelGraphicsShared.bundle has no main executable in OCLP input; its libraries were signed individually",
        }
        (stage / "manifest.json").write_text(json.dumps(source_record, indent=2, sort_keys=True) + "\n")
        (stage / "signing.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
        stage.rename(output)
    return record


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(build(args.source, args.out), indent=2))
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
