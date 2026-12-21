#!/usr/bin/env python3
"""Build local, optional shared Navi 21 OpenCL or MPSGraph test overlays.

Uses dogansan's PR #1 source and reference manifests. Only writes to a new
output directory. No installed System, image, EFI or snapshot is changed.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import plistlib
import shutil
import struct
import subprocess
import sys
import tempfile
from uuid import UUID

ROOT = Path(__file__).resolve().parents[1]
PR = ROOT / "opencl-mpsgraph"
SOURCE = PR / "mpsgraph-heap-rx6800xt.m"
BUILDER = PR / "reproduce_rx6800xt_opencl_mpsgraph.py"
GUARD = ROOT / "tools/navi21_shared/Navi21DeviceGuard.m"
GUARD_H = GUARD.with_suffix(".h")
X6000 = Path("System/Library/Extensions/AMDRadeonX6000MTLDriver.bundle")
DRIVER = Path("Contents/MacOS/AMDRadeonX6000MTLDriver")
HELPER = Path("Contents/Frameworks/libHAOMPSGraphHeap.dylib")
DEPENDENCY = "@loader_path/../Frameworks/libHAOMPSGraphHeap.dylib"
RAW_DRIVER_SHA = "e0d8376121dd1e7e7133b7050f690385e5bd1a390e2011653019af4d11d5a0ff"
BASE_DRIVER_UUID = UUID("63247B66-C557-489F-E270-693E77CBFB56")
PR_SOURCE_SHA = "1527cc0d99aa6a9149aebbcfd83ca6ea3cbb2243032fca7d294b2753836d8e0b"
PR_BUILDER_SHA = "251ae533a0cc04c3d6563a58adf17a1a2de8c5b78486e3ba355730d4f3948a6b"
GUARD_SHA = "9cf9de7f72ec5d383c70602700636bd749c7877d6cc2aaa6e009955bfb5541ab"
EXTRACTOR_SHA = "f6c2f712537de58134dcdfb8d8c26362988a5252defa377b8de5a63dd8439af6"
PHYSICAL_MPSGRAPH_VARIABLE_HASHES = {
    str(X6000 / DRIVER): "9f791003efaeacac97f621f43d151f062f25493f659e225ac7f930d34695a64b",
    str(X6000 / HELPER): "3f9aaa7f7d23b7b5dd4b3805872a3db0bd2c5bdd0538a85864ab54e4aa187d5c",
    str(X6000 / "Contents/_CodeSignature/CodeResources"):
        "5f5bb684ec84e86c44ab58952a79ddd6fe356f974479674e62cddaf34b10b2f3",
}


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run(*parts: object) -> str:
    result = subprocess.run([str(x) for x in parts], check=False,
                            capture_output=True, text=True)
    if result.returncode:
        detail = result.stderr.strip() or result.stdout.strip()
        raise ValueError(f"{parts[0]} failed ({result.returncode}): {detail[-4000:]}")
    return result.stdout


def checked_source() -> None:
    expected = ((SOURCE, PR_SOURCE_SHA), (BUILDER, PR_BUILDER_SHA), (GUARD, GUARD_SHA))
    for path, digest in expected:
        if sha(path) != digest:
            raise ValueError(f"Source changed from reviewed integration/guard: {path}")
    if not GUARD_H.is_file():
        raise ValueError("Navi 21 PCI guard header missing")


def reference(name: str) -> dict:
    data = json.loads((PR / name).read_text())
    if data.get("target_build") != "26B131":
        raise ValueError("Reference manifest has another Golden Gate build")
    return data


def checked_cache(cache: Path, extractor: Path) -> None:
    if sha(extractor) != EXTRACTOR_SHA:
        raise ValueError("HAO cache extractor differs from pinned source")
    build = plistlib.loads((cache / "SystemVersion.plist").read_bytes())["ProductBuildVersion"]
    if build != "25G342":
        raise ValueError(f"Expected Tahoe 25G342 cache, found {build}")


def entries(root: Path) -> dict[str, Path]:
    return {str(p.relative_to(root)): p for p in root.rglob("*") if p.is_file()}


def validate_output(root: Path, expected: dict, variable: set[str]) -> dict[str, str]:
    found = entries(root)
    if set(found) != set(expected):
        raise ValueError(f"Output file set differs: missing={sorted(set(expected)-set(found))}, extra={sorted(set(found)-set(expected))}")
    hashes = {name: sha(path) for name, path in found.items()}
    wrong = [name for name in found if name not in variable and
             hashes[name] != expected[name]["sha256"]]
    if wrong:
        raise ValueError(f"Unchanged file differs from dogansan's reference: {wrong}")
    return hashes


def hao_manifest(hashes: dict[str, str], reference_files: dict, pack: str) -> dict:
    return {
        "format": 1, "pack": pack, "phase": "live-capable",
        "files": {name: {**{k: reference_files[name][k] for k in ("mode", "owner", "flags")},
                         "sha256": digest} for name, digest in sorted(hashes.items())},
    }


def add_dependency(original: bytes) -> tuple[bytes, str]:
    data = bytearray(original)
    if hashlib.sha256(data).hexdigest() != RAW_DRIVER_SHA:
        raise ValueError("Extracted X6000 MTL driver differs from the checked unsigned 25G342 baseline")
    if len(data) < 32:
        raise ValueError("Truncated X6000 driver")
    magic, cpu, _, kind, count, command_size, _, _ = struct.unpack_from("<8I", data)
    if (magic, cpu, kind) != (0xFEEDFACF, 0x01000007, 6):
        raise ValueError("Expected thin x86_64 X6000 driver")
    end = 32 + command_size
    if end > len(data):
        raise ValueError("Invalid X6000 load-command extent")
    first_section, uuid_offset, cursor = len(data), None, 32
    for _ in range(count):
        if cursor + 8 > end:
            raise ValueError("Truncated X6000 load command")
        cmd, size = struct.unpack_from("<II", data, cursor)
        if size < 8 or cursor + size > end:
            raise ValueError("Invalid X6000 load command")
        if cmd == 0x19:
            if size < 72:
                raise ValueError("Invalid segment command")
            sections = struct.unpack_from("<I", data, cursor + 64)[0]
            if size != 72 + 80 * sections:
                raise ValueError("Invalid segment section count")
            for i in range(sections):
                offset = struct.unpack_from("<I", data, cursor + 72 + 80 * i + 48)[0]
                if offset:
                    first_section = min(first_section, offset)
        elif cmd == 0x1B:
            if size != 24 or uuid_offset is not None:
                raise ValueError("Invalid or duplicate X6000 driver UUID")
            uuid_offset = cursor + 8
        cursor += size
    if cursor != end or uuid_offset is None or data[uuid_offset:uuid_offset + 16] != BASE_DRIVER_UUID.bytes:
        raise ValueError("Unexpected X6000 driver UUID or command layout")
    name = DEPENDENCY.encode() + b"\0"
    length = (24 + len(name) + 7) & ~7
    if end + length > first_section or any(data[end:end + length]):
        raise ValueError("No checked load-command padding for helper")
    command = struct.pack("<6I", 0x80000018, length, 24, 0, 0, 0)
    data[end:end + length] = (command + name).ljust(length, b"\0")
    struct.pack_into("<II", data, 16, count + 1, command_size + length)
    revised_uuid = UUID(bytes=hashlib.sha256(data).digest()[:16], version=5)
    data[uuid_offset:uuid_offset + 16] = revised_uuid.bytes
    return bytes(data), str(revised_uuid).upper()


def shared_source(destination: Path) -> Path:
    data = SOURCE.read_text()
    before = '![device.name isEqualToString:@"AMD Radeon RX 6800 XT"]'
    if data.count(before) != 1 or data.count('HAO Radeon VII MPSGraph') != 1:
        raise ValueError("Unexpected RX 6800 XT MPSGraph source layout")
    data = data.replace(before, '!HAONavi21DeviceAllowed(device)')
    data = data.replace('HAO Radeon VII MPSGraph', 'HAO shared Navi 21 MPSGraph')
    data = data.replace('#import <Metal/Metal.h>',
                        '#import <Metal/Metal.h>\n#import "Navi21DeviceGuard.h"', 1)
    destination.write_text(data)
    return destination


def build_mpsgraph(args, stage: Path) -> dict:
    if not all((args.bundle, args.cache, args.extractor, args.python, args.clang, args.sdk)):
        raise ValueError("MPSGraph requires --bundle, --cache, --extractor, --python, --clang and --sdk")
    bundle = args.bundle.resolve()
    if bundle.name != X6000.name or not bundle.is_dir():
        raise ValueError(f"Expected an independent {X6000.name} input")
    if any(p.is_symlink() for p in bundle.rglob("*")):
        raise ValueError("Unexpected symlink in MTL bundle input")
    run("/usr/bin/codesign", "--verify", "--strict", "--deep", bundle)
    checked_source()
    checked_cache(args.cache, args.extractor)
    expected = reference("rx6800xt-mpsgraph-manifest.json")["files"]
    old_files = entries(bundle)
    expected_old = {str(Path(name).relative_to(X6000)) for name in expected
                    if name not in {str(X6000 / HELPER), str(X6000 / "Contents/_CodeSignature/CodeResources")}}
    input_files = set(old_files) - {"Contents/_CodeSignature/CodeResources"}
    if input_files not in (expected_old, expected_old | {str(HELPER)}):
        raise ValueError("MTL bundle input file set differs from pinned 25G342 role or its MPSGraph-patched form")
    driver_name = str(X6000 / DRIVER)
    for relative, path in old_files.items():
        full = str(X6000 / relative)
        if full not in {driver_name, str(X6000 / HELPER)} and relative != "Contents/_CodeSignature/CodeResources":
            if sha(path) != expected[full]["sha256"]:
                raise ValueError(f"MTL bundle resource differs from pinned 25G342 role: {relative}")
    signed_input_sha = sha(bundle / DRIVER)
    source_dir = stage / "source"
    source_dir.mkdir()
    generated = shared_source(source_dir / "mpsgraph-heap-shared-navi21.m")
    shutil.copyfile(GUARD, source_dir / GUARD.name)
    shutil.copyfile(GUARD_H, source_dir / GUARD_H.name)
    output_bundle = stage / "overlay/files" / X6000
    # A live System bundle may carry UF_RESTRICTED. copytree copies directory
    # metadata and can fail with EPERM even when its files are readable.
    for relative, source in old_files.items():
        if relative in {"Contents/_CodeSignature/CodeResources", str(HELPER)}:
            continue  # Both are rebuilt and signed below.
        target = output_bundle / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        target.chmod(0o755 if relative == str(DRIVER) else 0o644)
    raw_driver = stage / "raw-driver.tmp"
    run(args.python, "-I", "-B", args.extractor, "extract", args.cache, "x86_64h",
        "/" + str(X6000 / DRIVER), raw_driver)
    patched, revised_uuid = add_dependency(raw_driver.read_bytes())
    raw_driver.unlink()
    (output_bundle / DRIVER).write_bytes(patched)
    helper = output_bundle / HELPER
    helper.parent.mkdir(parents=True, exist_ok=True)
    run(args.clang, "-isysroot", args.sdk, "-arch", "x86_64",
        "-mmacosx-version-min=26.0", "-O2", "-fobjc-arc", "-dynamiclib",
        "-install_name", DEPENDENCY, "-I", source_dir,
        "-framework", "Foundation", "-framework", "Metal", "-framework", "IOKit",
        generated, source_dir / GUARD.name, "-o", helper)
    for path in (helper, output_bundle / DRIVER, output_bundle):
        run("/usr/bin/codesign", "--force", "--sign", "-", "--timestamp=none", path)
    run("/usr/bin/codesign", "--verify", "--strict", "--deep", output_bundle)
    if DEPENDENCY not in run("/usr/bin/otool", "-L", output_bundle / DRIVER):
        raise ValueError("Patched X6000 driver does not load the helper")
    variable = {str(X6000 / HELPER), str(X6000 / DRIVER),
                str(X6000 / "Contents/_CodeSignature/CodeResources")}
    hashes = validate_output(stage / "overlay/files", expected, variable)
    (stage / "overlay/manifest.json").write_text(json.dumps(
        hao_manifest(hashes, expected, "shared-navi21-mpsgraph-26b131-candidate"), indent=2) + "\n")
    physical_match = all(hashes[name] == digest for name, digest in
                         PHYSICAL_MPSGRAPH_VARIABLE_HASHES.items())
    return {"input_signed_driver_sha256": signed_input_sha,
            "input_unsigned_driver_sha256": RAW_DRIVER_SHA,
            "input_driver_uuid": str(BASE_DRIVER_UUID).upper(),
            "patched_driver_uuid": revised_uuid,
            "generated_source_sha256": sha(generated),
            "output_sha256": hashes,
            "physical_status": (
                "matches RX 6800 XT 1002:73bf physical XID 31866 output; "
                "RX 6800/6900 XT/6950 XT untested"
                if physical_match else
                "local output differs from RX 6800 XT XID 31866 reference; "
                "other Navi 21 IDs untested")}


def build_opencl(args, stage: Path) -> dict:
    if not all((args.donor_root, args.cache, args.extractor, args.python)):
        raise ValueError("OpenCL requires --donor-root, --cache, --extractor and --python")
    checked_source()
    checked_cache(args.cache, args.extractor)
    expected = reference("rx6800xt-opencl-manifest.json")
    if expected.get("donor_build") != "25G342" or expected.get("file_count") != 24:
        raise ValueError("Unexpected OpenCL reference manifest")
    spec = importlib.util.spec_from_file_location("dogansan_opencl", BUILDER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    (stage / "overlay").mkdir()
    module.build_opencl(args.donor_root, args.cache, args.extractor,
                        str(args.python), stage / "overlay")
    hashes = validate_output(stage / "overlay/files", expected["files"], set())
    (stage / "overlay/manifest.json").write_text(json.dumps(
        hao_manifest(hashes, expected["files"], "shared-navi21-opencl-26b131-candidate"), indent=2) + "\n")
    return {"reference_match": "24/24", "output_sha256": hashes,
            "physical_status": "same files reported on RX 6800 XT; other Navi 21 cards untested"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--component", choices=("opencl", "mpsgraph"), required=True)
    parser.add_argument("--output", type=Path, required=True, help="new local directory")
    parser.add_argument("--bundle", type=Path, help="pinned 25G342 X6000 MTL bundle")
    parser.add_argument("--clang", type=Path, help="Intel-capable Apple clang")
    parser.add_argument("--sdk", type=Path, help="matching macOS SDK")
    parser.add_argument("--donor-root", type=Path, help="own Tahoe 25G342 System donor root")
    parser.add_argument("--cache", type=Path, help="own Tahoe 25G342 x86_64h dyld cache directory (also required for MPSGraph)")
    parser.add_argument("--extractor", type=Path, help="pinned HAO cache_dylib.py")
    parser.add_argument("--python", type=Path, help="Python for pinned HAO extractor")
    args = parser.parse_args()
    output = args.output.resolve()
    if output.exists() or args.output.is_symlink():
        parser.error("Choose a new, nonexistent output directory")
    protected = [Path("/System"), Path("/Library"), Path("/usr"), Path("/bin"),
                 Path("/sbin"), ROOT.resolve()]
    for source in (args.bundle, args.donor_root, args.cache):
        if source:
            protected.append(source.resolve())
    if any(output.is_relative_to(path) for path in protected):
        parser.error("Output must be outside installed system, repository and donor inputs")
    output.parent.mkdir(parents=True, exist_ok=True)
    try:
        with tempfile.TemporaryDirectory(prefix=".navi21-compute-", dir=output.parent) as tmp:
            stage = Path(tmp) / "candidate"
            stage.mkdir()
            result = build_mpsgraph(args, stage) if args.component == "mpsgraph" else build_opencl(args, stage)
            (stage / "source-record.json").write_text(json.dumps({
                "status": "locally built source candidate; no physical result on other Navi 21 IDs",
                "component": args.component,
                "target_pci_ids": ["1002:73bf", "1002:73af", "1002:73a5"],
                "runtime_pci_guard": (
                    "three-ID Navi 21 guard in MPSGraph helper"
                    if args.component == "mpsgraph" else "none in OpenCL files"
                ),
                "pr": "https://github.com/kgp-macPro/HAO-Graphics-Stacks/pull/1",
                "pr_source_sha256": PR_SOURCE_SHA,
                "pr_builder_sha256": PR_BUILDER_SHA,
                "guard_sha256": GUARD_SHA,
                **result,
            }, indent=2) + "\n")
            stage.rename(output)
    except (OSError, ValueError, KeyError, struct.error, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")
    print(f"Staged {args.component} shared Navi 21 candidate: {output}")
    print("No installed System, EFI or snapshot changed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
