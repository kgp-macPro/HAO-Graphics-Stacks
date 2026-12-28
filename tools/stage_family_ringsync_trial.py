#!/usr/bin/env python3
"""Stage a local, offline ring-sync trial for a pinned HAO GPU role.

This does not install or boot a driver. The output retains the upstream Kit
license and Apple-derived binaries outside the public source checkout.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import plistlib
import shutil
import subprocess
import sys
import tempfile


def load_neighbor(filename: str, name: str):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(filename))
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


common = load_neighbor("stage_rx6800xt_ringsync_trial.py", "rx_ring_common")
radeon = load_neighbor("stage_radeonvii_ringsync_trial.py", "radeon_ring_common")
ROOT = Path(__file__).resolve().parents[1]
EXT = Path("System/Library/Extensions")
FAMILIES = {
    "navi10-731f": ("AMDRadeonX6000MTLDriver", "GFX10_MtlCmdBuffer", "amd"),
    "ivybridge": ("AppleIntelHD4000GraphicsMTLDriver", "MTLIGAccelCommandBuffer", "intel"),
    "haswell": ("AppleIntelHD5000GraphicsMTLDriver", "MTLIGAccelCommandBuffer", "intel"),
    "broadwell": ("AppleIntelBDWGraphicsMTLDriver", "MTLIGAccelCommandBuffer", "intel"),
    "skylake": ("AppleIntelSKLGraphicsMTLDriver", "MTLIGAccelCommandBuffer", "intel"),
    "kaby": ("AppleIntelKBLGraphicsMTLDriver", "MTLIGAccelCommandBuffer", "intel"),
    "ice": ("AppleIntelICLGraphicsMTLDriver", "MTLIGAccelCommandBuffer", "intel"),
    "polaris-67xx": ("AMDMTLBronzeDriver", "BronzeMtlCmdBuffer", "amd"),
    "vega10-687f": ("AMDRadeonX5000MTLDriver", "GFX9_MtlCmdBuffer", "amd"),
    "navi21-shared": ("AMDRadeonX6000MTLDriver", "GFX10_MtlCmdBuffer", "amd"),
    "navi23-73ff": ("AMDRadeonX6000MTLDriver", "GFX10_MtlCmdBuffer", "amd"),
}
DIRECT_DRIVER_FAMILIES = ("vega10-687f", "navi21-shared", "navi23-73ff", "navi10-731f")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def expected_role(family: str) -> tuple[str, str | None]:
    if family in ("polaris-67xx", "vega10-687f"):
        short = "polaris" if family.startswith("polaris") else "vega10"
        evidence = json.loads((ROOT / "evidence" / f"{short}-userspace-hao-role-offline-25g342.json").read_text())
        return evidence["hao_role_sha256_without_build_json"], evidence["hao_role_manifest_sha256"]
    evidence = json.loads((ROOT / "evidence/offline-extensions-roles-26b131.json").read_text())[family]
    if not evidence["matching"] or evidence["differences"]:
        raise ValueError(f"{family}: independent role rebuild did not match")
    return evidence["run_a_hash"], evidence["manifest_sha256"]


def checked_input(role: Path, family: str, bundle_rel: Path) -> tuple[Path, dict[str, str]]:
    build = json.loads((role / "build.json").read_text())
    expected_hash, expected_manifest = expected_role(family)
    if build["family"] != family:
        raise ValueError(f"{family}: role family differs from published evidence")
    if "hao_role_sha256" in build and build["hao_role_sha256"] != expected_hash:
        raise ValueError(f"{family}: role hash differs from published evidence")
    manifest_path = role / "manifest.json"
    if expected_manifest and sha(manifest_path) != expected_manifest:
        raise ValueError(f"{family}: role manifest differs from published evidence")
    manifest = json.loads(manifest_path.read_text())
    prefix = str(bundle_rel) + "/"
    wanted = {row["path"][len(prefix):]: row["sha256"]
              for row in manifest["entries"]
              if row["kind"] == "file" and row["path"].startswith(prefix)}
    bundle = role / "payload/extensions" / bundle_rel
    if not wanted or not bundle.is_dir():
        raise ValueError(f"{family}: Metal bundle missing from role")
    if any(path.is_symlink() for path in bundle.rglob("*")):
        raise ValueError(f"{family}: Metal bundle contains a symlink")
    found = {str(path.relative_to(bundle)): sha(path)
             for path in bundle.rglob("*") if path.is_file()}
    if found != wanted:
        differences = sorted(k for k in found.keys() | wanted.keys()
                             if found.get(k) != wanted.get(k))
        raise ValueError(f"{family}: Metal bundle differs from role manifest: {differences}")
    common.run("/usr/bin/codesign", "--verify", "--deep", "--strict", bundle)
    return bundle, found


def source_for(kit: Path, family: str, cls: str, dest: Path) -> None:
    original = (kit / "Sources/amd_onequeue.m").read_text()
    marker = "__attribute__((constructor)) static void amd_onequeue_init(void) {"
    if original.count(marker) != 1:
        raise ValueError("unexpected upstream constructor layout")
    if cls == "GFX10_MtlCmdBuffer":
        tail = common.SCOPED_TAIL
    else:
        tail = radeon.GFX9_TAIL.replace("GFX9_MtlCmdBuffer", cls)
        tail = tail.replace("GFX9", "Intel" if family in ("ivybridge", "haswell", "broadwell", "skylake", "kaby", "ice") else cls)
        tail = tail.replace("Radeon VII trial", f"{family} offline trial")
    dest.write_text(original[:original.index(marker)] + tail)


def build(args: argparse.Namespace) -> dict:
    if args.out.exists() or args.out.is_symlink():
        raise ValueError("output must be a new local directory")
    family = args.family
    if family not in DIRECT_DRIVER_FAMILIES:
        raise ValueError(f"{family}: use stage_renderbox_ringsync_trial.py as the carrier")
    binary, cls, vendor = FAMILIES[family]
    bundle_rel = EXT / (binary + ".bundle")
    driver_rel = Path("Contents/MacOS") / binary
    helper_rel = Path("Contents/Frameworks/libHAORingSync.dylib")
    signature_rel = Path("Contents/_CodeSignature/CodeResources")
    dependency = "@loader_path/../Frameworks/libHAORingSync.dylib"
    editor = args.hao / "patches/metalold-selectors/src/add_weak_dylib.py"
    common.check_kit(args.kit)
    if sha(editor) != common.EDITOR_SHA:
        raise ValueError("pinned HAO load-command editor differs")
    input_bundle, input_hashes = checked_input(args.role, family, bundle_rel)
    driver_strings = common.run("/usr/bin/strings", "-a", input_bundle / driver_rel)
    if cls not in driver_strings:
        raise ValueError(f"{family}: command-buffer class {cls} not present in Metal driver")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="family-ringsync-", dir=args.out.parent) as temp:
        stage = Path(temp) / "candidate"
        local_source = stage / "source"
        local_source.mkdir(parents=True)
        source = local_source / "ring_sync_trial.m"
        source_for(args.kit, family, cls, source)
        for name in ("rs_copy_metallib.h", "mpsgraph_fix.h"):
            shutil.copyfile(args.kit / "Sources" / name, local_source / name)
        shutil.copyfile(args.kit / "Upstream/LICENSE", local_source / "LIBERATOR-LICENSE")
        shutil.copyfile(args.kit / "Upstream/NOTICE.md", local_source / "LIBERATOR-NOTICE.md")
        output_bundle = stage / "complete-bundle" / bundle_rel
        for relative in input_hashes:
            src = input_bundle / relative
            dst = output_bundle / relative
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
            dst.chmod(0o755 if relative == str(driver_rel) or relative.endswith(".dylib") else 0o644)
        helper = output_bundle / helper_rel
        helper.parent.mkdir(parents=True, exist_ok=True)
        common.run(args.clang, "-arch", "x86_64", "-isysroot", args.sdk,
                   "-mmacosx-version-min=26.0", "-O2", "-fno-objc-arc", "-fblocks", "-dynamiclib",
                   "-Werror=implicit-function-declaration", "-Wl,-install_name," + dependency,
                   "-I", local_source, "-framework", "Foundation", "-framework", "Metal",
                   "-framework", "IOSurface", "-framework", "CoreFoundation", source, "-o", helper)
        driver = output_bundle / driver_rel
        patched = stage / "driver-linked.tmp"
        common.run(sys.executable, "-I", editor, driver, patched, dependency)
        patched.replace(driver)
        driver.chmod(0o755)
        for path in (helper, driver, output_bundle):
            common.run("/usr/bin/codesign", "--force", "--sign", "-", "--timestamp=none", path)
        common.run("/usr/bin/codesign", "--verify", "--deep", "--strict", output_bundle)
        if dependency not in common.run("/usr/bin/otool", "-L", driver):
            raise ValueError("new driver lost the ring-sync dependency")
        files = {}
        for relative, mode in ((driver_rel, "0755"), (helper_rel, "0755"), (signature_rel, "0644")):
            src = output_bundle / relative
            dst = stage / "overlay/files" / bundle_rel / relative
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
            dst.chmod(int(mode, 8))
            files[str(bundle_rel / relative)] = {"mode": mode, "owner": "root:wheel",
                                                  "flags": ["restricted"], "sha256": sha(dst)}
        overlay = stage / "overlay"
        (overlay / "manifest.json").write_text(json.dumps({
            "format": 1, "pack": f"{family}-ringsync-26b131-offline-trial",
            "phase": "installer", "files": files}, indent=2, sort_keys=True) + "\n")
        output_hashes = {str(path.relative_to(output_bundle)): sha(path)
                         for path in output_bundle.rglob("*") if path.is_file()}
        unchanged = set(input_hashes) - {str(driver_rel), str(signature_rel)}
        if any(output_hashes[name] != input_hashes[name] for name in unchanged):
            raise ValueError("an unrelated Metal bundle file changed")
        record = {
            "status": "offline staging only; no physical GPU or ring-sync result",
            "target_build": "26B131", "family": family, "vendor": vendor,
            "command_buffer_class": cls,
            "role_sha256": expected_role(family)[0],
            "toolchain": {"clang_version": common.run(args.clang, "--version").splitlines()[0],
                          "sdk_version": plistlib.loads((args.sdk / "SDKSettings.plist").read_bytes())["Version"],
                          "hao_editor_sha256": common.EDITOR_SHA},
            "kit_source_sha256": common.SOURCE_HASHES,
            "derived_source_sha256": sha(source),
            "input_hashes": input_hashes, "output_hashes": output_hashes,
            "overlay_manifest_sha256": sha(overlay / "manifest.json"),
            "license": "Derived local source and helper retain upstream PolyForm Noncommercial terms",
            "hardware_gate": "shader compatibility, Metal readback, CoreDisplay surface behavior and reboot stability untested"
        }
        (stage / "source-record.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
        stage.rename(args.out)
    return record


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--family", choices=DIRECT_DRIVER_FAMILIES, required=True)
    for name in ("role", "kit", "hao", "clang", "sdk", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    try:
        result = build(args)
        print(json.dumps({"family": result["family"],
                          "overlay_manifest_sha256": result["overlay_manifest_sha256"],
                          "files": len(result["output_hashes"]), "status": result["status"]}, indent=2))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"FAIL: {error}\n")
