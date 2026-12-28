#!/usr/bin/env python3
"""Build a local HAO extensions role from a verified GPU source candidate.

No installed volume, EFI, image or kernel collection is changed. Apple-derived
output belongs in an ignored local build directory, not in this repository.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import importlib.util
import json
import os
import plistlib
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

from assemble_intel_family import EXT, KEXTS
from amd_kernel_pci_binding import EXPECTED as AMD_INFO_HASHES, NAVI21, STOCK
from navi21_overlay import BUNDLES as X6000_BUNDLES

FAMILIES = (*KEXTS, "navi21-shared", "navi23-73ff", "navi10-731f")
STOCK = dict(STOCK)
STOCK["731f"] = {
 "AMDRadeonX6000.kext":("AMDNavi10GraphicsAccelerator",),
 "AMDRadeonX6000Framebuffer.kext":("AMDGPUWrangler","AMDRadeonNavi10Controller"),
 "AMDRadeonX6000HWServices.kext":("AMD Radeon X6000 HW Services",)}
STOCK_ROLE_HASH = "7fa5a0773fc460dafa50a4720cd2670c19a9691e883b3d84427f186db99df786"
HAO_COMMIT = "b3367205d7244fb4289a186cb487fea3f3a40235"
AMD_KERNEL = tuple(AMD_INFO_HASHES)
AMD_KDK_BINARIES = {
    "AMDRadeonX6000.kext": "8874ae65086394ad1bc6901b349b9373d8eb8fec2d5f35703c7681a79abefefb",
    "AMDRadeonX6000Framebuffer.kext": "d037b0957238b5bfd32fddfccb24917a6347f8daf0f3421f88827dbdf81a2824",
    "AMDRadeonX6000HWServices.kext": "9d50f380d06f8d669266ae3b78342c59cc0bc672e8cef657ff211f812903bed2",
}


def sha(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def lock_module(hao: Path):
    if subprocess.check_output(["git", "-C", str(hao), "rev-parse", "HEAD"],
                               text=True).strip() != HAO_COMMIT:
        raise ValueError("pinned HAO source commit differs")
    spec = importlib.util.spec_from_file_location("hao_role_lock", hao / "pipeline/lock.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def entry(path: Path, relative: str) -> dict:
    mode = format(stat.S_IMODE(path.lstat().st_mode), "o")
    if path.is_symlink():
        return {"path": relative, "kind": "symlink", "mode": mode,
                "link_target": os.readlink(path), "size": 0}
    if path.is_dir():
        return {"path": relative, "kind": "directory", "mode": mode, "size": 0}
    return {"path": relative, "kind": "file", "mode": mode,
            "size": path.stat().st_size, "sha256": sha(path)}


def inventory(root: Path, prefix: str = "") -> dict[str, dict]:
    result = {}
    if prefix:
        result[prefix] = entry(root, prefix)
    for path in sorted(root.rglob("*")):
        relative = str(path.relative_to(root))
        key = f"{prefix}/{relative}" if prefix else relative
        result[key] = entry(path, key)
    return result


def verify_stock(stock: Path, lock) -> tuple[dict, dict]:
    manifest = json.loads((stock / "manifest.json").read_text())
    if (manifest.get("schema") != 1 or manifest.get("operation") != "extensions"
            or manifest.get("origin", {}).get("build") != "25G342"
            or manifest.get("replacement_policy") != "replace-maximal-declared-roots"):
        raise ValueError("unexpected stock role provenance")
    records = {row["path"]: row for row in manifest["entries"]}
    if len(records) != len(manifest["entries"]):
        raise ValueError("duplicate stock path")
    actual = inventory(stock / "payload/extensions" / EXT, str(EXT))
    if records.keys() != actual.keys():
        raise ValueError("stock role inventory differs from manifest")
    for key, observed in actual.items():
        # The pinned stock role stores files as mode 600 while its manifest
        # records the modes to install (644 or 755). Its pinned HAO hash locks
        # the staged modes; the manifest locks the installed modes.
        if any(records[key].get(field) != observed.get(field) for field in
               ("kind", "size", "sha256", "link_target")):
            raise ValueError(f"stock role entry differs: {key}")
        if observed["kind"] != "file" and records[key]["mode"] != observed["mode"]:
            raise ValueError(f"stock role directory/link mode differs: {key}")
    if lock.row_sha256(str(stock), without=("build.json",)) != STOCK_ROLE_HASH:
        raise ValueError("pinned stock HAO role hash differs; use the read-only stock comparison in "
                         "docs/INTEL-BUILD-REPRODUCIBILITY.md before changing staging modes")
    return manifest, records


def verify_intel_input(candidate: Path, family: str, reference: Path) -> tuple[Path, dict]:
    manifest = json.loads((candidate / "manifest.json").read_text())
    expected = json.loads(reference.read_text())["families"][family]
    if manifest.get("family") != family or manifest.get("target_build") != "26B131":
        raise ValueError("Intel candidate family/build differs")
    for field in ("payload_sha256", "hao_row_sha256", "renderbox_manifest_sha256"):
        if manifest.get(field) != expected[field]:
            raise ValueError(f"Intel candidate reference lock differs: {field}; "
                             "keep the lock unchanged and follow docs/INTEL-BUILD-REPRODUCIBILITY.md")
    source = candidate / "payload/gpu" / EXT
    observed = inventory(source, str(EXT))
    recorded = {key: value for key, value in manifest["entries"].items()
                if key == str(EXT) or key.startswith(str(EXT) + "/")}
    normalized = {}
    for key, value in observed.items():
        item = {"kind": value["kind"], "mode": value["mode"].zfill(4)}
        if value["kind"] == "file":
            item["sha256"] = value["sha256"]
        elif value["kind"] == "symlink":
            item["target"] = value["link_target"]
        normalized[key] = item
    if normalized != recorded:
        raise ValueError("Intel candidate extensions differ from its input manifest")
    if set(manifest["kernel_kexts"]) != set(KEXTS[family]):
        raise ValueError("Intel candidate kernel inventory differs")
    return source, manifest


def verify_amd_input(overlay: Path, family: str) -> tuple[Path, dict]:
    manifest = json.loads((overlay / "manifest.json").read_text())
    target = {"navi21-shared":"HAO Golden Gate 26B131, Navi 21 1002:73bf",
              "navi23-73ff":"HAO Golden Gate 26B131, Navi 23 1002:73ff",
              "navi10-731f":"HAO Golden Gate 26B131, Navi 10 1002:731f"}[family]
    if (manifest.get("donor") != "Tahoe 25G342" or manifest.get("target") != target
            or manifest.get("status") != "offline-candidate-only"):
        raise ValueError("X6000 overlay target/donor differs")
    source = overlay / EXT
    if {path.name for path in source.iterdir()} != set(X6000_BUNDLES):
        raise ValueError("X6000 overlay bundle inventory differs")
    for relative, expected in manifest["signed_files_sha256"].items():
        if sha(overlay / relative) != expected:
            raise ValueError(f"X6000 signed file differs: {relative}")
    for name in X6000_BUNDLES:
        bundle = source / name
        if any(path.is_symlink() for path in bundle.rglob("*")):
            raise ValueError(f"unexpected overlay symlink: {name}")
        subprocess.run(["/usr/bin/codesign", "--verify", "--deep", "--strict",
                        str(bundle)], check=True, capture_output=True)
    return source, manifest


def merge_input(source: Path, output_extensions: Path, family: str) -> list[str]:
    roots = []
    for item in sorted(source.iterdir()):
        target = output_extensions / item.name
        roots.append(item.name)
        if family in KEXTS and item.name == "AppleIntelGraphicsShared.bundle":
            if not target.is_dir():
                raise ValueError("partial Intel shared bundle has no stock merge root")
            shutil.copytree(item, target, symlinks=True, dirs_exist_ok=True)
            if (target / "Contents/Info.plist").is_file():
                subprocess.run(["/usr/bin/codesign", "--force", "--deep", "--sign", "-",
                                "--timestamp=none", "--signature-size", "8", str(target)], check=True,
                               capture_output=True)
        else:
            if target.is_dir() and not target.is_symlink():
                shutil.rmtree(target)
            elif target.exists() or target.is_symlink():
                target.unlink()
            shutil.copytree(item, target, symlinks=True)
    return roots


def prepare_amd_kexts(output_extensions: Path, kdk: Path, family: str) -> dict:
    build = plistlib.loads((kdk / "System/Library/CoreServices/SystemVersion.plist").read_bytes())
    if build["ProductBuildVersion"] != "25G342":
        raise ValueError("X6000 KDK build differs")
    donor = kdk / EXT
    ids = ("73bf", "73af", "73a5") if family == "navi21-shared" else (("731f",) if family == "navi10-731f" else ("73ff",))
    report = {}
    for name in AMD_KERNEL:
        bundle = output_extensions / name
        donor_info = donor / name / "Contents/Info.plist"
        info_path = bundle / "Contents/Info.plist"
        if sha(donor_info) != AMD_INFO_HASHES[name] or sha(info_path) != sha(donor_info):
            raise ValueError(f"X6000 KDK/stock metadata differs: {name}")
        info = plistlib.loads(info_path.read_bytes())
        executable = info["CFBundleExecutable"]
        binary = bundle / "Contents/MacOS" / executable
        donor_binary = donor / name / "Contents/MacOS" / executable
        if sha(donor_binary) != AMD_KDK_BINARIES[name]:
            raise ValueError(f"X6000 pinned KDK kernel program differs: {name}")
        if not binary.exists():
            binary.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(donor_binary, binary)
        if sha(binary) != sha(donor_binary):
            raise ValueError(f"X6000 KDK/stock kernel program differs: {name}")
        initial = sha(info_path)
        changed = False
        checks = {}
        for device in ids:
            selected = NAVI21[name] if family == "navi21-shared" else STOCK[device][name]
            token = f"0x{device.upper()}1002"
            for personality_name in selected:
                personality = info["IOKitPersonalities"][personality_name]
                matches = personality["IOPCIMatch"].split()
                if token.lower() not in {value.lower() for value in matches}:
                    if family != "navi21-shared" or device == "73bf":
                        raise ValueError(f"stock binding missing: {name} {device}")
                    personality["IOPCIMatch"] += " " + token
                    changed = True
                checks[f"{device}:{personality_name}"] = "matched"
        # The stock role omits the KDK executable, so its original resource
        # seal cannot cover the assembled offline kext even for stock 73ff.
        # Sign the complete local kext after adding the pinned KDK binary.
        if changed:
            info_path.write_bytes(plistlib.dumps(info, sort_keys=False))
        subprocess.run(["/usr/bin/codesign", "--force", "--deep", "--sign", "-",
                        "--timestamp=none", str(bundle)], check=True, capture_output=True)
        subprocess.run(["/usr/bin/codesign", "--verify", "--deep", "--strict",
                        str(bundle)], check=True, capture_output=True)
        report[name] = {"bundle_id": info["CFBundleIdentifier"],
                        "dependencies": info.get("OSBundleLibraries", {}),
                        "info_sha256_before": initial, "info_sha256_after": sha(info_path),
                        "binary_sha256": sha(binary), "personalities": checks}
    return report


def components(extensions: Path, roots: list[str]) -> dict:
    result = {}
    for name in roots:
        info_path = extensions / name / "Contents/Info.plist"
        if not info_path.is_file() and name != "AppleIntelGraphicsShared.bundle":
            raise ValueError(f"missing component metadata: {name}")
        info = plistlib.loads(info_path.read_bytes()) if info_path.is_file() else {}
        if info:
            subprocess.run(["/usr/bin/codesign", "--verify", "--deep", "--strict",
                            str(extensions / name)], check=True, capture_output=True)
        result[name] = {"bundle_id": info.get("CFBundleIdentifier"),
                        "info_sha256": sha(info_path) if info else None,
                        "dependencies": info.get("OSBundleLibraries", {}),
                        "file_count": sum(path.is_file() for path in
                                          (extensions / name).rglob("*"))}
    return result


def build_manifest(stock_manifest: dict, stock_rows: dict, payload: Path,
                   family: str, source_manifest_hash: str, roots: list[str],
                   kernel_report: dict | None, component_report: dict) -> dict:
    actual = inventory(payload / EXT, str(EXT))
    rows = []
    changed = []
    for key, observed in actual.items():
        previous = stock_rows.get(key)
        if previous and all(previous.get(field) == observed.get(field) for field in
                            ("kind", "size", "sha256", "link_target")):
            rows.append(copy.deepcopy(previous))
            continue
        row = copy.deepcopy(previous) if previous else {
            "role": "extensions", "path": key, "uid": 0, "gid": 0,
            "mtime_ns": None, "xattrs": {},
            "flags": "80020" if observed["kind"] == "file" else "80000"}
        for field in ("kind", "mode", "size", "sha256", "link_target"):
            row.pop(field, None)
        row.update(observed)
        row["metadata_source"] = "pinned offline GPU source candidate"
        row["source"] = f"{family}-role/{key}"
        row["transformation"] = "offline GPU extensions role"
        rows.append(row)
        changed.append(key)
    removed = sorted(stock_rows.keys() - actual.keys())
    manifest = copy.deepcopy(stock_manifest)
    manifest["entries"] = rows
    manifest["totals"]["extensions"] = {
        "files": sum(row["kind"] == "file" for row in rows),
        "directories": sum(row["kind"] == "directory" for row in rows),
        "symlinks": sum(row["kind"] == "symlink" for row in rows),
        "regular_bytes": sum(row["size"] for row in rows if row["kind"] == "file")}
    manifest["offline_gpu_role"] = {
        "family": family, "target_build": "26B131", "donor_build": "25G342",
        "stock_manifest_sha256": hashlib.sha256(json.dumps(stock_manifest, indent=2, sort_keys=True).encode() + b"\n").hexdigest(),
        "input_manifest_sha256": source_manifest_hash,
        "source_extension_roots": roots, "changed_paths": changed, "removed_paths": removed,
        "components": component_report,
        "effective_pci_ids": (["1002:73bf", "1002:73af", "1002:73a5"]
                              if family == "navi21-shared" else
                              ["1002:73ff"] if family == "navi23-73ff" else
                              ["1002:731f"] if family == "navi10-731f" else []),
        "kernel_kexts": kernel_report or {},
        "scope": "offline extensions role only; no BootKC, EFI, image or physical boot"}
    return manifest


def build(args) -> dict:
    out = args.out.resolve()
    if args.out.exists() or args.out.is_symlink():
        raise ValueError("output already exists")
    if any(out.is_relative_to(path.resolve()) for path in
           (Path("/System"), Path("/Library"), Path("/usr"),
            args.stock_role, args.input, args.hao)):
        raise ValueError("output must be separate from installed system and inputs")
    lock = lock_module(args.hao)
    stock_manifest, stock_rows = verify_stock(args.stock_role, lock)
    if args.family in KEXTS:
        source, input_manifest = verify_intel_input(args.input, args.family, args.intel_reference)
    else:
        if not args.kdk:
            raise ValueError("X6000 role requires the pinned 25G342 KDK")
        source, input_manifest = verify_amd_input(args.input, args.family)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".offline-gpu-role-", dir=args.out.parent) as temp:
        stage = Path(temp) / "role"
        subprocess.run(["/usr/bin/ditto", str(args.stock_role), str(stage)],
                       check=True, capture_output=True)
        roots = merge_input(source, stage / "payload/extensions" / EXT, args.family)
        kernel = (prepare_amd_kexts(stage / "payload/extensions" / EXT, args.kdk, args.family)
                  if args.family not in KEXTS else None)
        input_hash = sha(args.input / "manifest.json")
        manifest = build_manifest(stock_manifest, stock_rows, stage / "payload/extensions",
                                  args.family, input_hash, roots, kernel,
                                  components(stage / "payload/extensions" / EXT, roots))
        (stage / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
        role_hash = lock.row_sha256(str(stage), without=("build.json",))
        record = {"family": args.family, "operation": "offline-extensions-role",
                  "manifest_sha256": sha(stage / "manifest.json"),
                  "hao_hash_scope": "without build.json", "hao_role_sha256": role_hash,
                  "status": "offline only; no BootKC, EFI, image or physical boot"}
        (stage / "build.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
        stage.rename(args.out)
    return record | {"path": str(args.out),
                     "entry_count": len(manifest["entries"]),
                     "changed_paths": len(manifest["offline_gpu_role"]["changed_paths"]),
                     "removed_paths": len(manifest["offline_gpu_role"]["removed_paths"])}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--family", choices=FAMILIES, required=True)
    parser.add_argument("--stock-role", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--hao", type=Path, required=True)
    parser.add_argument("--intel-reference", type=Path,
                        default=Path(__file__).with_name("intel_build_reference.json"))
    parser.add_argument("--kdk", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(build(args), indent=2, sort_keys=True))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError,
            plistlib.InvalidFileException, json.JSONDecodeError) as error:
        sys.exit(f"FAIL: {error}")


if __name__ == "__main__":
    main()
