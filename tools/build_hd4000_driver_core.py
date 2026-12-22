#!/usr/bin/env python3
"""Build the HD 4000 driver-side HAO Metal modules in their declared order.

This does not make the Golden Gate metallib repairs or a bootable image.
It never writes to the running System or to either input checkout.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile


HAO_COMMIT = "b3367205d7244fb4289a186cb487fea3f3a40235"
OCLP_BASE_MANIFEST = "8f32dd9b034b1c1a62fb6fc5db5c9cc31af73953cf3adac4f51792610aebda24"
DRIVER_BUNDLE = Path("System/Library/Extensions/AppleIntelHD4000GraphicsMTLDriver.bundle")
GL_BUNDLE = Path("System/Library/Extensions/AppleIntelHD4000GraphicsGLDriver.bundle")
DRIVER = DRIVER_BUNDLE / "Contents/MacOS/AppleIntelHD4000GraphicsMTLDriver"
GL_MACOS = GL_BUNDLE / "Contents/MacOS"
RUNTIME = Path("System/Library/Extensions/AppleIntelGraphicsShared.bundle/Contents/Resources/runtime.igil64.split")
WEAK_DEPS = (
    "/usr/lib/libmetalold-selectors.dylib",
    "/usr/lib/libmetal-framebuffer.dylib",
    "/System/Library/Extensions/AppleIntelHD4000GraphicsMTLDriver.bundle/Contents/MacOS/libargbuf.dylib",
    "/usr/lib/libhd4000-planes.dylib",
)


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def run(*args: object, env: dict | None = None) -> str:
    result = subprocess.run([str(x) for x in args], capture_output=True,
                            text=True, env=env)
    if result.returncode:
        raise ValueError(f"{args[0]} failed ({result.returncode}): {result.stderr.strip()}")
    return result.stdout.strip()


def reexport_path(binary: Path) -> str:
    data = binary.read_bytes()
    magic, cpu, _, kind, count, _, _, _ = struct.unpack_from("<8I", data)
    if (magic, cpu, kind) != (0xFEEDFACF, 0x01000007, 6):
        raise ValueError("iCBE wrapper is not a thin x86_64 dylib")
    offset = 32
    found = []
    for _ in range(count):
        command, size = struct.unpack_from("<II", data, offset)
        if command == 0x8000001F:
            name_offset = struct.unpack_from("<I", data, offset + 8)[0]
            found.append(data[offset + name_offset:offset + size].split(b"\0", 1)[0].decode())
        offset += size
    if len(found) != 1:
        raise ValueError("expected one iCBE re-export")
    return found[0]


def verify_base(base: Path) -> dict:
    record = json.loads((base / "manifest.json").read_text())
    if record.get("family") == "haswell":
        from intel_hd4000_oclp_base import PSP_SHA256
        if record.get("psp_sha256") != PSP_SHA256 or record.get("target_build") != "26B131":
            raise ValueError("Haswell OCLP base differs")
    elif (sha(base / "manifest.json") != OCLP_BASE_MANIFEST or
          record.get("pci_id") != "8086:0166" or record.get("target_build") != "26B131" or
          len(record.get("entries", [])) != 21):
        raise ValueError("HD 4000 OCLP base differs")
    for relative, item in record["files"].items():
        path = base / relative
        if item["type"] == "file" and sha(path) != item["sha256"]:
            raise ValueError(f"OCLP base file differs: {relative}")
        if item["type"] == "symlink" and os.readlink(path) != item["target"]:
            raise ValueError(f"OCLP base link differs: {relative}")
    return record


def build(hao: Path, base: Path, runtime: Path, framebuffer: Path,
          sdk: Path, output: Path, family: str = "ivybridge") -> dict:
    global DRIVER_BUNDLE, GL_BUNDLE, DRIVER, GL_MACOS, WEAK_DEPS
    if family == "haswell":
        DRIVER_BUNDLE = Path("System/Library/Extensions/AppleIntelHD5000GraphicsMTLDriver.bundle")
        GL_BUNDLE = Path("System/Library/Extensions/AppleIntelHD5000GraphicsGLDriver.bundle")
        DRIVER = DRIVER_BUNDLE / "Contents/MacOS/AppleIntelHD5000GraphicsMTLDriver"
        GL_MACOS = GL_BUNDLE / "Contents/MacOS"
        WEAK_DEPS = tuple(s.replace("AppleIntelHD4000", "AppleIntelHD5000") for s in WEAK_DEPS)
    if output.exists() or output.is_symlink():
        raise ValueError(f"output already exists: {output}")
    if not sdk.is_dir():
        raise ValueError("macOS SDK is missing")
    commit = run("/usr/bin/git", "-C", hao, "rev-parse", "HEAD")
    if commit != HAO_COMMIT:
        raise ValueError("HAO source commit differs")
    verify_base(base)
    runtime_build = json.loads((runtime / "build.json").read_text())
    if runtime_build.get("commit") != HAO_COMMIT:
        raise ValueError("HAO runtime source commit differs")
    original_icbe = runtime / GL_MACOS / "iCBE.dylib"
    corrected_runtime = runtime / RUNTIME
    if sha(corrected_runtime) != runtime_build.get("output_sha256"):
        raise ValueError("corrected runtime differs from its HAO build record")
    adapter_record = json.loads((framebuffer / "manifest.json").read_text())
    adapter = framebuffer / "libmetal-framebuffer.dylib"
    if adapter_record.get("hao_commit") != HAO_COMMIT or sha(adapter) != adapter_record["dylib_sha256"]:
        raise ValueError("HD 4000 framebuffer adapter differs")
    if not original_icbe.is_file() or not corrected_runtime.is_file():
        raise ValueError("corrected runtime is incomplete")
    env = dict(os.environ, SDKROOT=str(sdk))
    metalold = hao / "patches/metalold-selectors/build/src/metalold_selectors.m"
    planes = hao / "patches/golden-gate-hd4000-planes/build/hd4000_planes.m"
    argbuf = hao / "tools/metal-argbuf/src"
    editor = hao / "patches/metalold-selectors/src/add_weak_dylib.py"
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".hd4000-core-", dir=output.parent) as temp:
        stage = Path(temp) / "core"
        usr = stage / "usr/lib"
        usr.mkdir(parents=True)
        run("xcrun", "clang", "-arch", "x86_64", "-mmacosx-version-min=13.0",
            "-fobjc-arc", "-Wall", "-Wextra", "-Werror", "-Wno-unused-command-line-argument",
            "-dynamiclib", "-install_name", WEAK_DEPS[0], "-framework", "Foundation",
            "-Wl,-no_warn_inits", "-o", usr / "libmetalold-selectors.dylib", metalold, env=env)
        run("xcrun", "clang", "-arch", "x86_64", "-mmacosx-version-min=13.0",
            "-fobjc-arc", "-Wall", "-Wextra", "-Werror", "-Wno-unknown-attributes",
            "-framework", "Foundation", "-framework", "Metal", "-framework", "IOSurface",
            "-dynamiclib", "-install_name", WEAK_DEPS[3], "-o", usr / "libhd4000-planes.dylib",
            planes, env=env)
        shutil.copyfile(adapter, usr / adapter.name)
        shutil.copytree(base / DRIVER_BUNDLE, stage / DRIVER_BUNDLE, symlinks=True)
        shutil.copytree(base / GL_BUNDLE, stage / GL_BUNDLE, symlinks=True)
        macos = stage / DRIVER_BUNDLE / "Contents/MacOS"
        run("xcrun", "clang", "-arch", "x86_64", "-mmacosx-version-min=11.7",
            "-fobjc-arc", "-O1", "-Wall", "-Wextra", "-Wno-unused-parameter",
            "-Wno-protocol", "-Wno-mismatched-parameter-types", "-Wl,-no_warn_inits",
            "-dynamiclib", argbuf / "device/argbuf.m", argbuf / "device/astc.m",
            argbuf / "device/heap.m", argbuf / "device/argbuf_tramp.s",
            "-framework", "Foundation", "-framework", "Metal", "-late",
            "-install_name", WEAK_DEPS[2], "-o", macos / "libargbuf.dylib", env=env)
        gl_macos = stage / GL_MACOS
        shutil.copyfile(original_icbe, gl_macos / "iCBE-real.dylib")
        wrapper = gl_macos / "iCBE.dylib"
        wrapper_source = argbuf / "compiler/icbe_wrap.c"
        if family == "haswell":
            wrapper_source = Path(temp) / "icbe_wrap.c"
            original = (argbuf / "compiler/icbe_wrap.c").read_text()
            if original.count("AppleIntelHD4000GraphicsGLDriver.bundle") != 1:
                raise ValueError("iCBE wrapper install path differs")
            wrapper_source.write_text(original.replace("AppleIntelHD4000GraphicsGLDriver.bundle",
                                                       "AppleIntelHD5000GraphicsGLDriver.bundle"))
        run("xcrun", "clang", "-arch", "x86_64", "-mmacosx-version-min=11.7",
            "-O1", "-Wall", "-dynamiclib", "-I", argbuf / "compiler", wrapper_source,
            argbuf / "compiler/igil_rewrite.c", argbuf / "compiler/air_hook.c",
            argbuf / "compiler/air_pass.c", "-Wl,-not_for_dyld_shared_cache",
            f"-Wl,-reexport_library,{gl_macos / 'iCBE-real.dylib'}",
            "-install_name", "/" + str(GL_MACOS / "iCBE.dylib"),
            "-o", wrapper, env=env)
        old = reexport_path(wrapper)
        run("/usr/bin/install_name_tool", "-change", old,
            "/" + str(GL_MACOS / "iCBE-real.dylib"), wrapper)
        restored = stage / RUNTIME
        restored.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(corrected_runtime, restored)
        for index, dependency in enumerate(WEAK_DEPS, 1):
            previous = stage / DRIVER if index == 1 else Path(temp) / f"driver-{index-1}"
            new = Path(temp) / f"driver-{index}"
            run(sys.executable, "-I", editor, previous, new, dependency, env=env)
        driver = stage / DRIVER
        shutil.copyfile(Path(temp) / "driver-4", driver)
        links = run("/usr/bin/otool", "-L", driver)
        if any(dependency not in links for dependency in WEAK_DEPS):
            raise ValueError("HD 4000 driver is missing one of its four Metal adapters")
        executable = [usr / "libmetalold-selectors.dylib", usr / adapter.name,
                      usr / "libhd4000-planes.dylib", macos / "libargbuf.dylib",
                      gl_macos / "iCBE-real.dylib", wrapper, driver]
        for path in executable:
            path.chmod(0o755)
            run("/usr/bin/codesign", "--force", "--sign", "-", "--timestamp=none", path)
        for bundle in (stage / DRIVER_BUNDLE, stage / GL_BUNDLE):
            run("/usr/bin/codesign", "--force", "--deep", "--sign", "-", "--timestamp=none", bundle)
            run("/usr/bin/codesign", "--verify", "--strict", "--deep", bundle)
        for path in executable[:3]:
            run("/usr/bin/codesign", "--verify", "--strict", path)
        files = {str(path.relative_to(stage)): sha(path) for path in stage.rglob("*")
                 if path.is_file() and not path.is_symlink()}
        record = {
            "status": "HD 4000 driver-side Metal core built; Golden Gate metallib repairs and image pending",
            "target_build": "26B131", "pci_id": "8086:0166" if family == "ivybridge" else "8086:0d26",
            "family": family, "hao_commit": commit,
            "source_base_manifest_sha256": sha(base / "manifest.json"),
            "runtime_sha256": sha(corrected_runtime),
            "corrected_icbe_sha256": sha(original_icbe),
            "weak_dependencies": WEAK_DEPS, "files": files,
            "build_sdk": str(sdk),
            "build_note": "-Wno-unknown-attributes suppresses an SDK os_log macro warning on this Xcode 26.5 host",
        }
        (stage / "manifest.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
        stage.rename(output)
    return {"status": record["status"], "files": len(files),
            "manifest_sha256": sha(output / "manifest.json")}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hao", type=Path, required=True)
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--runtime", type=Path, required=True)
    parser.add_argument("--framebuffer", type=Path, required=True)
    parser.add_argument("--sdk", type=Path, default=Path("/Library/Developer/CommandLineTools/SDKs/MacOSX26.5.sdk"))
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--family", choices=("ivybridge", "haswell"), default="ivybridge")
    args = parser.parse_args()
    try:
        print(json.dumps(build(args.hao, args.base, args.runtime, args.framebuffer,
                               args.sdk, args.out, args.family), indent=2))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError,
            json.JSONDecodeError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
