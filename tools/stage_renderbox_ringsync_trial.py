#!/usr/bin/env python3
"""Build an offline Intel or Polaris ring-sync trial carried by scoped RenderBox.

The Intel Metal programs have insufficient Mach-O header padding for a new
load command. Their already staged RenderBox helper has a checked 64-byte
slot for a short weak dependency. No installed system is changed here.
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

import stage_family_ringsync_trial as family_tool


ROOT = Path(__file__).resolve().parents[1]
RB = Path("System/Library/PrivateFrameworks/RenderBox.framework")
A = Path("Versions/A")
DEPENDENCY = "@loader_path/libHAORingSync.dylib"
CARRIERS = ("ivybridge", "haswell", "broadwell", "skylake", "kaby", "ice", "polaris-67xx")


def checked_overlay(family: str, root: Path) -> dict[str, str]:
    manifest_path = root / "manifest.json"
    if family == "polaris-67xx":
        source_record = json.loads((root.parent / "source-record.json").read_text())
        if source_record["variant"] != family or source_record["profile"] != "status":
            raise ValueError("Polaris RenderBox source variant/profile differs")
        if source_record["pci_id_allowlist"] != ["1002:67df", "1002:67ef", "1002:67ff", "1002:67e3"]:
            raise ValueError("Polaris RenderBox PCI guard differs")
    else:
        reference = json.loads((ROOT / "tools/intel_build_reference.json").read_text())
        expected = reference["families"][family]["renderbox_manifest_sha256"]
        if family_tool.sha(manifest_path) != expected:
            raise ValueError(f"{family}: scoped RenderBox manifest differs from published lock")
    manifest = json.loads(manifest_path.read_text())
    if manifest["phase"] != "live-capable" or len(manifest["files"]) != 4:
        raise ValueError(f"{family}: expected four-file scoped RenderBox overlay")
    wanted = {str(RB / A / name) for name in (
        "RenderBox", "rbfix.dylib", "Resources/default.metallib", "_CodeSignature/CodeResources")}
    if set(manifest["files"]) != wanted:
        raise ValueError(f"{family}: scoped RenderBox file set differs")
    for relative, meta in manifest["files"].items():
        path = root / "files" / relative
        if family_tool.sha(path) != meta["sha256"]:
            raise ValueError(f"{family}: scoped RenderBox file differs: {relative}")
    return {relative: meta["sha256"] for relative, meta in manifest["files"].items()}


def overlay(stage: Path, family: str, kind: str, framework: Path, names: tuple[str, ...]) -> str:
    root = stage / f"{kind}-overlay"
    files = {}
    for name in names:
        relative = RB / A / name
        src = framework / A / name
        dst = root / "files" / relative
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        mode = "0755" if name in ("RenderBox", "rbfix.dylib", "libHAORingSync.dylib") else "0644"
        dst.chmod(int(mode, 8))
        files[str(relative)] = {"mode": mode, "owner": "root:wheel",
                                "flags": ["restricted"], "sha256": family_tool.sha(dst)}
    (root / "manifest.json").write_text(json.dumps({
        "format": 1, "pack": f"{family}-renderbox-ringsync-{kind}-26b131-trial",
        "phase": "live-capable", "files": files}, indent=2, sort_keys=True) + "\n")
    return family_tool.sha(root / "manifest.json")


def build(args: argparse.Namespace) -> dict:
    if args.out.exists() or args.out.is_symlink():
        raise ValueError("output must be a new local directory")
    family = args.family
    binary = family_tool.FAMILIES[family][0]
    family_tool.common.check_kit(args.kit)
    editor = args.hao / "patches/metalold-selectors/src/add_weak_dylib.py"
    if family_tool.sha(editor) != family_tool.common.EDITOR_SHA:
        raise ValueError("pinned HAO load-command editor differs")
    family_tool.checked_input(args.role, family,
                              family_tool.EXT / (binary + ".bundle"))
    base_hashes = checked_overlay(family, args.renderbox_overlay)
    system_version = plistlib.loads((args.system_root / "System/Library/CoreServices/SystemVersion.plist").read_bytes())
    if system_version["ProductBuildVersion"] != "26B131":
        raise ValueError("native RenderBox framework must come from 26B131")
    native = args.system_root / RB
    if not native.is_dir() or not (native / A / "Resources/Info.plist").is_file():
        raise ValueError("complete native 26B131 RenderBox framework missing")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="intel-rb-ringsync-", dir=args.out.parent) as temp:
        stage = Path(temp) / "candidate"
        framework = stage / "complete-framework" / RB
        framework.parent.mkdir(parents=True)
        # shutil.copytree attempts to copy APFS restricted flags from /System;
        # the local copy must be writable and keeps the source's symlinks.
        family_tool.common.run("/bin/cp", "-R", native, framework)
        for relative in base_hashes:
            src = args.renderbox_overlay / "files" / relative
            dst = stage / "complete-framework" / relative
            shutil.copyfile(src, dst)
            dst.chmod(0o755 if dst.name in ("RenderBox", "rbfix.dylib") else 0o644)
        source_dir = stage / "source"
        source_dir.mkdir()
        source = source_dir / "ring_sync_trial.m"
        family_tool.source_for(args.kit, family, family_tool.FAMILIES[family][1], source)
        for name in ("rs_copy_metallib.h", "mpsgraph_fix.h"):
            shutil.copyfile(args.kit / "Sources" / name, source_dir / name)
        shutil.copyfile(args.kit / "Upstream/LICENSE", source_dir / "LIBERATOR-LICENSE")
        shutil.copyfile(args.kit / "Upstream/NOTICE.md", source_dir / "LIBERATOR-NOTICE.md")
        helper = framework / A / "libHAORingSync.dylib"
        family_tool.common.run(args.clang, "-arch", "x86_64", "-isysroot", args.sdk,
                               "-mmacosx-version-min=26.0", "-O2", "-fno-objc-arc", "-fblocks", "-dynamiclib",
                               "-Werror=implicit-function-declaration", "-Wl,-install_name," + DEPENDENCY,
                               "-I", source_dir, "-framework", "Foundation", "-framework", "Metal",
                               "-framework", "IOSurface", "-framework", "CoreFoundation", source, "-o", helper)
        rbfix = framework / A / "rbfix.dylib"
        patched = stage / "rbfix-linked.tmp"
        family_tool.common.run(sys.executable, "-I", editor,
                               rbfix, patched, DEPENDENCY)
        patched.replace(rbfix)
        rbfix.chmod(0o755)
        for path in (helper, rbfix, framework):
            family_tool.common.run("/usr/bin/codesign", "--force", "--sign", "-", "--timestamp=none",
                                   "--signature-size", "8", path)
        family_tool.common.run("/usr/bin/codesign", "--verify", "--deep", "--strict", framework)
        if DEPENDENCY not in family_tool.common.run("/usr/bin/otool", "-L", rbfix):
            raise ValueError("RenderBox helper lost ring-sync dependency")
        first_names = ("RenderBox", "rbfix.dylib", "Resources/default.metallib",
                       "_CodeSignature/CodeResources", "libHAORingSync.dylib")
        update_names = tuple(name for name in first_names if name != "Resources/default.metallib")
        first_hash = overlay(stage, family, "first-install", framework, first_names)
        update_hash = overlay(stage, family, "post-install", framework, update_names)
        if family_tool.sha(framework / A / "Resources/default.metallib") != base_hashes[str(RB / A / "Resources/default.metallib")]:
            raise ValueError("scoped RenderBox shader resource changed")
        record = {
            "status": "offline staging only; target hardware and shader compatibility untested",
            "family": family, "target_build": "26B131",
            "carrier": "scoped RenderBox rbfix.dylib; Metal driver unchanged",
            "role_sha256": family_tool.expected_role(family)[0],
            "input_renderbox_manifest_sha256": family_tool.sha(args.renderbox_overlay / "manifest.json"),
            "input_renderbox_sha256": base_hashes,
            "first_install_manifest_sha256": first_hash,
            "post_install_manifest_sha256": update_hash,
            "derived_source_sha256": family_tool.sha(source),
            "output_sha256": {name: family_tool.sha(framework / A / name) for name in first_names},
            "license": "Derived local helper retains upstream PolyForm Noncommercial terms"
        }
        (stage / "source-record.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
        stage.rename(args.out)
    return record


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--family", choices=CARRIERS, required=True)
    for name in ("role", "renderbox_overlay", "system_root", "kit", "hao", "clang", "sdk", "out"):
        parser.add_argument("--" + name.replace("_", "-"), dest=name, type=Path, required=True)
    args = parser.parse_args()
    try:
        result = build(args)
        print(json.dumps({k: result[k] for k in ("family", "first_install_manifest_sha256",
                                                 "post_install_manifest_sha256", "status")}, indent=2))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"FAIL: {error}\n")
