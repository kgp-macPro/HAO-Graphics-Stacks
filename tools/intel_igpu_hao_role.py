#!/usr/bin/env python3
"""Package a checked Intel userspace overlay as a local HAO extensions role.

This changes no image, EFI, snapshot or installed volume. The board-specific
HAO recipe and final BootKC are separate gates.
"""

from __future__ import annotations

import argparse
import copy
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from intel_igpu_overlay import EXT, FAMILIES
from intel_igpu_preflight import sha256


def verify_stock(stock: Path) -> tuple[dict, dict]:
    manifest = json.loads((stock / "manifest.json").read_text())
    if (manifest.get("schema") != 1 or manifest.get("operation") != "extensions" or
            manifest.get("origin", {}).get("build") != "25G342" or
            manifest.get("replacement_policy") != "replace-maximal-declared-roots"):
        raise ValueError("unexpected stock extensions role")
    rows = {item["path"]: copy.deepcopy(item) for item in manifest["entries"]}
    if len(rows) != len(manifest["entries"]):
        raise ValueError("duplicate stock path")
    payload = stock / "payload/extensions"
    for row in rows.values():
        path = payload / row["path"]
        if row["kind"] == "file":
            if not path.is_file() or path.is_symlink() or sha256(path) != row["sha256"]:
                raise ValueError(f"stock file changed: {row['path']}")
        elif row["kind"] == "directory":
            if not path.is_dir() or path.is_symlink():
                raise ValueError(f"stock directory changed: {row['path']}")
        elif row["kind"] == "symlink":
            if not path.is_symlink() or os.readlink(path) != row["link_target"]:
                raise ValueError(f"stock symlink changed: {row['path']}")
        else:
            raise ValueError(f"unexpected stock entry kind: {row['path']}")
    return manifest, rows


def package(stock: Path, overlay: Path, out: Path, family: str) -> dict:
    data = json.loads((overlay / "manifest.json").read_text())
    if (data.get("family") != family or data.get("pci_id") != "8086:" + FAMILIES[family] or
            data.get("donor_build") != "25G342" or data.get("target_build") != "26B131" or
            not data.get("signed_mach_o_sha256")):
        raise ValueError("overlay manifest does not match Intel family and builds")
    for relative, digest in data["signed_mach_o_sha256"].items():
        path = overlay / relative
        if not path.is_file() or sha256(path) != digest:
            raise ValueError(f"signed overlay file changed: {relative}")
    manifest, rows = verify_stock(stock)
    subprocess.run(["/usr/bin/ditto", str(stock), str(out)],
                   check=True, capture_output=True)
    stock_root = stock / "payload/extensions" / EXT
    output_root = out / "payload/extensions" / EXT
    overlay_root = overlay / EXT
    added, changed = [], []
    allowed_added = {str(EXT / name / "Contents/MacOS" / name.removesuffix(".bundle"))
                     for name in ("AppleIntelKBLGraphicsMTLDriver.bundle",
                                  "AppleIntelKBLGraphicsGLDriver.bundle")}
    signed = set(data["signed_mach_o_sha256"])
    for bundle in data["bundles"]:
        old, new = stock_root / bundle, overlay_root / bundle
        if not old.is_dir() or not new.is_dir() or any(p.is_symlink() for p in new.rglob("*")):
            raise ValueError(f"missing or symlinked bundle: {bundle}")
        before = {p.relative_to(old): p for p in old.rglob("*") if p.is_file()}
        after = {p.relative_to(new): p for p in new.rglob("*") if p.is_file()}
        if before.keys() - after.keys():
            raise ValueError(f"overlay omits stock bundle file: {bundle}")
        for relative, source in after.items():
            key = str(EXT / bundle / relative)
            previous = before.get(relative)
            if previous is None:
                if key not in allowed_added or key in rows or key not in signed:
                    raise ValueError(f"unexpected added Intel file: {key}")
                added.append(key)
            elif sha256(source) != sha256(previous):
                if key not in signed and not key.endswith("/Contents/_CodeSignature/CodeResources"):
                    raise ValueError(f"unexpected changed Intel file: {key}")
                changed.append(key)
            else:
                continue
            target = output_root / bundle / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            if previous is None:
                target.chmod(0o755)
                rows[key] = dict(role="extensions", path=key, kind="file",
                                 size=target.stat().st_size, sha256=sha256(target),
                                 uid=0, gid=0, mode="755", flags="80020",
                                 mtime_ns=None, xattrs={},
                                 metadata_source="25G342 sibling graphics executable",
                                 source=f"{family}-overlay/{key}")
            else:
                target.chmod(stat.S_IMODE(previous.stat().st_mode))
                rows[key]["size"] = target.stat().st_size
                rows[key]["sha256"] = sha256(target)
                rows[key]["source"] = f"{family}-overlay/{key}"
                rows[key]["transformation"] = "25G342 signed Intel graphics candidate"
            if key in signed and rows[key]["sha256"] != data["signed_mach_o_sha256"][key]:
                raise ValueError(f"signed file changed in role: {key}")
    if set(added) != allowed_added:
        raise ValueError("Intel role did not add both cache-only driver executables")
    manifest["entries"] = [rows[key] for key in sorted(rows)]
    manifest["totals"]["extensions"] = dict(
        files=sum(row["kind"] == "file" for row in rows.values()),
        symlinks=sum(row["kind"] == "symlink" for row in rows.values()),
        directories=sum(row["kind"] == "directory" for row in rows.values()),
        regular_bytes=sum(row["size"] for row in rows.values() if row["kind"] == "file"))
    manifest["intel_igpu_overlay"] = dict(
        family=family, pci_id=data["pci_id"],
        stock_manifest_sha256=sha256(stock / "manifest.json"),
        overlay_manifest_sha256=sha256(overlay / "manifest.json"),
        added_paths=sorted(added), modified_paths=sorted(changed),
        kernel_kexts_to_verify=data["kernel_kexts_to_verify"])
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    (out / "build.json").write_text(json.dumps({
        "operation": "intel-igpu-extensions", "family": family,
        "donor": "25G342", "target": "26B131",
        "manifest_sha256": sha256(out / "manifest.json"),
        "scope": "file-only role; final BootKC, image and physical test pending",
    }, indent=2, sort_keys=True) + "\n")
    for bundle in data["bundles"]:
        if bundle != "AppleIntelGraphicsShared.bundle":
            subprocess.run(["/usr/bin/codesign", "--verify", "--deep", "--strict",
                            str(output_root / bundle)], check=True, capture_output=True)
    for relative in signed:
        subprocess.run(["/usr/bin/codesign", "--verify", str(out / "payload/extensions" / relative)],
                       check=True, capture_output=True)
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--family", choices=tuple(FAMILIES), required=True)
    parser.add_argument("--stock-role", type=Path, required=True)
    parser.add_argument("--overlay", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists() or args.out.is_symlink():
        parser.error("output already exists")
    if any(args.out.resolve().is_relative_to(root) for root in
           (Path("/System"), Path("/Library"), Path("/usr"),
            args.stock_role.resolve(), args.overlay.resolve())):
        parser.error("output must be separate from installed system and inputs")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    try:
        with tempfile.TemporaryDirectory(prefix=".intel-igpu-role-", dir=args.out.parent) as temp:
            stage = Path(temp) / "role"
            result = package(args.stock_role, args.overlay, stage, args.family)
            stage.rename(args.out)
        print(json.dumps({
            "status": "offline HAO extensions role; final image and physical boot pending",
            "family": args.family,
            "manifest_sha256": sha256(args.out / "manifest.json"),
            "added_files": len(result["intel_igpu_overlay"]["added_paths"]),
            "modified_files": len(result["intel_igpu_overlay"]["modified_paths"]),
        }, indent=2))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError,
            json.JSONDecodeError) as error:
        parser.exit(1, f"FAIL: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
