#!/usr/bin/env python3
"""Stage the complete graphics part of HAO's pinned MBP9,2 OCLP selection.

This is the ordered OCLP base layer, not HAO's subsequent Metal repair pack.
It copies only into a new local directory and never touches an installed OS.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile


PATCHES = {
    "Metal 3802 Common", "Metal 3802 .metallibs Tahoe", "Big Sur GVA",
    "Monterey OpenCL", "Big Sur OpenCL", "Tahoe Graphics", "Intel Ivy Bridge",
}
PROFILE_COMMIT = "fd83bda09bdebc6d128287f5c599b5e0d679b8de"
PSP_SHA256 = "1c290781bc726759ff37a110ffcb7182a6c6fd3d8ebce112d134d482c8de52a3"


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def remove_existing(path: Path) -> None:
    if path.is_symlink() or path.is_file():
        path.unlink()
    elif path.is_dir():
        shutil.rmtree(path)


def put(source: Path, destination: Path, record: dict, origin: dict) -> None:
    if source.is_symlink():
        destination.parent.mkdir(parents=True, exist_ok=True)
        remove_existing(destination)
        target = os.readlink(source)
        destination.symlink_to(target)
        record[str(destination)] = {**origin, "type": "symlink", "target": target}
    elif source.is_dir():
        if destination.exists() and not destination.is_dir():
            remove_existing(destination)
        destination.mkdir(parents=True, exist_ok=True)
        for child in sorted(source.iterdir(), key=lambda item: item.name):
            put(child, destination / child.name, record, origin)
    elif source.is_file():
        destination.parent.mkdir(parents=True, exist_ok=True)
        remove_existing(destination)
        shutil.copyfile(source, destination)
        record[str(destination)] = {**origin, "type": "file", "sha256": sha(destination)}
    else:
        raise ValueError(f"unsupported donor object: {source}")


def build(profile_path: Path, psp_path: Path, dmg_root: Path, output: Path) -> dict:
    if output.exists() or output.is_symlink():
        raise ValueError(f"output already exists: {output}")
    profile = json.loads(profile_path.read_text())
    if profile.get("source_commit") != PROFILE_COMMIT or profile.get("psp_sha256") != PSP_SHA256:
        raise ValueError("HAO OCLP profile pin differs")
    if sha(psp_path) != PSP_SHA256:
        raise ValueError("OCLP support package differs from profile pin")
    entries = [item for item in profile["entries"] if item["patch"] in PATCHES]
    if {item["patch"] for item in entries} != PATCHES or len(entries) != 21:
        raise ValueError("OCLP graphics selection differs from pinned profile")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".hd4000-oclp-", dir=output.parent) as temp:
        stage = Path(temp) / "base"
        records: dict[str, dict] = {}
        applied = []
        for item in entries:
            relative = item["support_package_relative_path"]
            source = dmg_root / relative
            destination = stage / item["destination"].lstrip("/")
            if not source.exists() and not source.is_symlink():
                raise ValueError(f"missing OCLP donor: {relative}")
            prior = len(records)
            put(source, destination, records, {
                "patch": item["patch"], "operation": item["operation"],
                "source_version": item["source_version"],
            })
            applied.append({"patch": item["patch"], "destination": item["destination"],
                            "source_version": item["source_version"],
                            "net_new_records": len(records) - prior})
        relative_records = {str(Path(path).relative_to(stage)): value
                            for path, value in records.items()}
        for relative, item in relative_records.items():
            path = stage / relative
            if item["type"] == "file" and sha(path) != item["sha256"]:
                raise ValueError(f"donor copy changed: {relative}")
            if item["type"] == "symlink" and os.readlink(path) != item["target"]:
                raise ValueError(f"donor link changed: {relative}")
        manifest = {"status": "complete ordered OCLP graphics base; HAO repairs and image pending",
                    "target_build": "26B131", "pci_id": "8086:0166",
                    "hao_oclp_profile_sha256": sha(profile_path),
                    "psp_sha256": PSP_SHA256, "entries": applied,
                    "files": relative_records}
        (stage / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
        stage.rename(output)
    return {"status": manifest["status"], "entries": len(entries),
            "records": len(relative_records), "manifest_sha256": sha(output / "manifest.json")}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", type=Path, required=True)
    parser.add_argument("--psp", type=Path, required=True)
    parser.add_argument("--dmg-root", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(build(args.profile, args.psp, args.dmg_root, args.out), indent=2))
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
