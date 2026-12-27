#!/usr/bin/env python3
"""Build a pinned, offline WindowServer synchronization upgrade; never install.

Inputs are the exact earlier family ring-sync container or the exact physical
MPSGraph-plus-ring-sync Metal bundle. Apple and licensed upstream material stay
in local build storage. Existing RenderBox guards and shaders are retained.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import stat
import subprocess

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("hao_metal_sync_engine", HERE / "metal_sync_engine.py")
assert _spec and _spec.loader
engine = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(engine)
REFS = json.loads((HERE / "metal_sync_inputs.json").read_text())["targets"]
SHORT_DEP = "@loader_path/libHAORingSync.dylib"
LONG_DEP = "@loader_path/../Frameworks/libHAORingSync.dylib"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(ok: bool, message: str) -> None:
    if not ok:
        raise ValueError(message)


def run(*args) -> str:
    result = subprocess.run([str(x) for x in args], capture_output=True, text=True)
    require(result.returncode == 0, (result.stderr or result.stdout)[-4000:])
    return result.stdout


def copy_payload(source, destination):
    # Keep permission bits while avoiding APFS restricted flags from /System.
    shutil.copyfile(source, destination)
    Path(destination).chmod(stat.S_IMODE(Path(source).stat().st_mode))
    return destination


def copy_container(source: Path, destination: Path) -> None:
    destination.mkdir()
    for path in source.iterdir():
        target = destination / path.name
        if path.is_symlink():
            target.symlink_to(path.readlink())
        elif path.is_dir():
            copy_container(path, target)
        elif path.is_file():
            copy_payload(path, target)
        else:
            raise ValueError("unsupported input file kind: " + str(path))
    destination.chmod(stat.S_IMODE(source.stat().st_mode))


def inventory(container: Path) -> dict:
    result = {}
    for path in sorted(container.rglob("*")):
        relative = str(path.relative_to(container))
        mode = format(stat.S_IMODE(path.lstat().st_mode), "04o")
        if path.is_symlink():
            result[relative] = {"kind": "link", "mode": mode, "target": str(path.readlink())}
        elif path.is_file():
            result[relative] = {"kind": "file", "mode": mode, "sha256": sha(path)}
        elif path.is_dir():
            result[relative] = {"kind": "dir", "mode": mode}
    return result


def hashes(container: Path, ref: dict) -> dict[str, str]:
    if ref["kind"] == "renderbox":
        return {name: sha(container / "Versions/A" / name)
                for name in ref["input_hashes"]}
    require(not any(p.is_symlink() for p in container.rglob("*")),
            "Metal input contains a symlink")
    return {str(p.relative_to(container)): sha(p)
            for p in container.rglob("*") if p.is_file()}


def check_input(container: Path, ref: dict) -> dict[str, str]:
    require(container.name == Path(ref["container"]).name, "wrong container name")
    require(container.is_dir(), "input container is missing")
    found = hashes(container, ref)
    differences = [p for p in sorted(found.keys() | ref["input_hashes"].keys())
                   if found.get(p) != ref["input_hashes"].get(p)]
    require(not differences, "exact input hashes differ: " + ", ".join(differences))
    if ref["kind"] == "renderbox":
        for p in container.rglob("*"):
            if p.is_symlink():
                require(p.resolve().is_relative_to(container.resolve()),
                        "framework symlink escapes the container")
    run("/usr/bin/codesign", "--verify", "--deep", "--strict", container)
    return found


def make_overlay(out: Path, target: str, container: Path, ref: dict,
                 names: tuple[str, ...], folder: str) -> str:
    overlay = out / folder
    entries = {}
    rb = ref["kind"] == "renderbox"
    for name in names:
        relative = Path(ref["container"]) / ("Versions/A" if rb else "") / name
        source = container / ("Versions/A" if rb else "") / name
        destination = overlay / "files" / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
        mode = "0644" if name.endswith(("CodeResources", ".metallib")) else "0755"
        destination.chmod(int(mode, 8))
        entries[str(relative)] = {"sha256": sha(destination), "mode": mode,
                                  "owner": "root:wheel", "flags": ref.get("overlay_flags", ["restricted"])}
    manifest = {"format": 1, "pack": target + "-metal-sync-26b131-trial",
                "phase": "live-capable" if rb else "installer", "files": entries}
    (overlay / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    return sha(overlay / "manifest.json")


def build(args) -> dict:
    ref = REFS[args.target]
    require(not args.out.exists(), "output must be a new local directory")
    original = check_input(args.input, ref)
    input_inventory = inventory(args.input)
    upstream_hashes = engine.check_kit(args.kit)
    # Do not execute install.sh or import the A2X/signal/rbdest runtime hooks.
    args.out.mkdir(parents=True)
    source_dir = args.out / "source"
    source_dir.mkdir()
    source = source_dir / "metal-trial.m"
    source.write_text(engine.derive_engine(args.kit / "Sources/amd_onequeue.m", ref["engine"]))
    shutil.copyfile(args.kit / "Sources/rs_copy_metallib.h", source_dir / "rs_copy_metallib.h")
    for name in ("LICENSE", "NOTICE.md"):
        shutil.copyfile(args.kit / "Upstream" / name, source_dir / ("UPSTREAM-" + name))

    rb = ref["kind"] == "renderbox"
    container = args.out / ("complete-framework" if rb else "complete-bundle") / ref["container"]
    container.parent.mkdir(parents=True)
    copy_container(args.input, container)
    if rb:
        helper_rel = "Versions/A/libHAORingSync.dylib"
        executable_rel = "Versions/A/RenderBox"
        executable = container / executable_rel
        dependency_host = container / "Versions/A/rbfix.dylib"
        dependency = SHORT_DEP
    else:
        helper_rel = "Contents/Frameworks/libHAORingSync.dylib"
        executable_rel = "Contents/MacOS/" + container.stem
        executable = container / executable_rel
        dependency_host = executable
        dependency = LONG_DEP
    # copyfile does not copy APFS restricted flags. Preserve executable modes.
    executable.chmod(0o755)
    if rb:
        dependency_host.chmod(0o755)
    helper = container / helper_rel
    run(args.clang, "-arch", "x86_64", "-isysroot", args.sdk,
        "-mmacosx-version-min=26.0", "-O2", "-fno-objc-arc", "-fblocks", "-dynamiclib",
        "-Werror=implicit-function-declaration", "-Wno-deprecated-declarations",
        "-ffile-prefix-map=" + str(source_dir.resolve()) + "=src",
        "-Wl,-install_name," + dependency,
        "-framework", "Foundation", "-framework", "Metal", "-framework", "IOSurface",
        "-framework", "CoreFoundation", source, "-o", helper)
    helper.chmod(0o755)
    run("/usr/bin/codesign", "--force", "--sign", "-", "--timestamp=none",
        "--signature-size", "8", helper)
    if not rb:
        run("/usr/bin/codesign", "--force", "--sign", "-", "--timestamp=none",
            "--signature-size", "8", executable)
    run("/usr/bin/codesign", "--force", "--sign", "-", "--timestamp=none",
        "--signature-size", "8", container)
    run("/usr/bin/codesign", "--verify", "--deep", "--strict", container)
    run("/usr/bin/lipo", helper, "-verify_arch", "x86_64")
    require(engine.text_hash(executable) == engine.text_hash(args.input / executable_rel),
            "carrier executable code changed")
    require(run("/usr/bin/otool", "-L", dependency_host).splitlines()[1:] ==
            run("/usr/bin/otool", "-L", args.input / dependency_host.relative_to(container)).splitlines()[1:],
            "load dependencies changed")
    require(dependency in run("/usr/bin/otool", "-L", dependency_host),
            "existing ring-sync dependency missing")

    output = hashes(container, ref)
    if rb:
        allowed = {"RenderBox", "libHAORingSync.dylib", "_CodeSignature/CodeResources"}
        post = ("RenderBox", "rbfix.dylib", "libHAORingSync.dylib", "_CodeSignature/CodeResources")
        first = post + ("Resources/default.metallib",)
        overlays = {
            "post-install-overlay": make_overlay(args.out, args.target, container, ref, post, "post-install-overlay"),
            "first-install-overlay": make_overlay(args.out, args.target, container, ref, first, "first-install-overlay")}
    else:
        allowed = {helper_rel, executable_rel, "Contents/_CodeSignature/CodeResources"}
        overlays = {"overlay": make_overlay(args.out, args.target, container, ref,
                    (helper_rel, executable_rel, "Contents/_CodeSignature/CodeResources"), "overlay")}
    changed = {name for name in output if original.get(name) != output[name]}
    require(set(output) == set(original) and changed <= allowed, "unrelated container file changed")
    output_inventory = inventory(container)
    require(set(input_inventory) == set(output_inventory), "container path set changed")
    for name in input_inventory:
        before, after = input_inventory[name], output_inventory[name]
        require(before["kind"] == after["kind"] and before["mode"] == after["mode"],
                "container kind or mode changed: " + name)
        if before["kind"] == "link":
            require(before["target"] == after["target"], "container symlink changed: " + name)
    record = {"target": args.target, "target_build": "26B131", "baseline": ref["baseline"],
              "engine": ref["engine"], "carrier": ref["kind"], "container": ref["container"],
              "input_hashes": original, "output_hashes": output,
              "input_inventory": input_inventory, "output_inventory": output_inventory,
              "changed_files": sorted(changed), "overlay_manifest_sha256": overlays,
              "helper_sha256": sha(helper), "derived_source_sha256": sha(source),
              "upstream_source_sha256": engine.SOURCE_SHA, "copy_header_sha256": engine.COPY_SHA,
              "upstream_file_sha256": upstream_hashes,
              "carrier_text_unchanged": True, "dependencies_unchanged": True,
              "scope": "WindowServer only; shared queue, SDR/HDR ring sync, commit-time Managed notification, bounded completed wait 25 ms",
              "gfx10_offsets": "Enabled only for GFX10 with existing exact runtime layout guards; disabled for GFX9/Bronze/Intel",
              "physical_status": "offline candidate; target hardware result not established",
              "license": "Upstream PolyForm Noncommercial 1.0.0; source, embedded shader and derived helper stay local",
              "no_installed_system_changes": True}
    (args.out / "source-record.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
    return record


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", choices=sorted(REFS), required=True)
    for name in ("input", "kit", "clang", "sdk", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    result = build(args)
    print(json.dumps({key: result[key] for key in
                     ("target", "carrier", "helper_sha256", "overlay_manifest_sha256", "physical_status")}, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, KeyError) as error:
        raise SystemExit("STOP: " + str(error))
