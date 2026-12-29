#!/usr/bin/env python3
"""Read-only mounted-image audit of the rebuilt Z790 Navi 21 System volume.

Attaches only the named 100 GiB file image read-only, verifies the five bundle
trees against the staged HAO input and the Golden Gate compiler file, then
detaches the image. No installed system, EFI or physical disk is written.
"""

import argparse
import hashlib
import importlib.util
import os
import json
from pathlib import Path
import plistlib
import runpy
import subprocess
import tempfile
import time


EXPECTED_COMPILER = "f6f396f1de9da15ade127b54adc20a82a2d482e83453bc67a55e34919fb8b89b"
COMPILER = Path("System/Library/PrivateFrameworks/GPUCompiler.framework/Versions/32023/Libraries/libGPUCompilerImplLazy.dylib")
BUNDLES = ("AMDRadeonX6000MTLDriver.bundle", "AMDRadeonX6000Shared.bundle",
           "AMDShared.bundle", "AMDRadeonX6000GLDriver.bundle",
           "AMDRadeonVADriver2.bundle")
EXT = Path("System/Library/Extensions")
IMAGE_BYTES = 100 * (1 << 30)
SELECT_GPT_DISK = runpy.run_path(str(Path(__file__).with_name("finalize_navi21_efi.py")))["attached_whole"]


def fail(message):
    raise SystemExit(message)


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as source:
        for block in iter(lambda: source.read(8 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def detach(device):
    for attempt in range(7):
        result = subprocess.run(["/usr/bin/hdiutil", "detach", device],
                                capture_output=True, text=True)
        if result.returncode == 0:
            return
        if attempt < 6 and ("Resource busy" in result.stderr or result.returncode == 16):
            time.sleep(3)
            continue
        fail(f"Read-only image audit could not detach {device}: {result.stderr.strip()}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--final-root", required=True, type=Path,
                        help="new z790-hao-final-26B131-ATTEMPT folder")
    args = parser.parse_args()
    if os.geteuid() != 0:
        fail('Use sudo on Tahoe for the read-only selected-snapshot mount')
    native_path = Path(__file__).resolve().parents[3] / 'tools/snapshots/snapshot.py'
    native_spec = importlib.util.spec_from_file_location('z790_snapshot_reader', native_path)
    native = importlib.util.module_from_spec(native_spec)
    native_spec.loader.exec_module(native)
    root = args.final_root.resolve(strict=True)
    evidence_path = root / "final-evidence.json"
    if not evidence_path.is_file():
        fail("Final image builder has not completed")
    evidence = json.loads(evidence_path.read_text())
    image = root / "assembly/target.img"
    if (evidence.get("status") != "file-backed final image assembled and EFI bound; physical boot not tested" or
            evidence.get("target") != "z790_navi21" or evidence.get("golden_build") != "26B131" or
            evidence.get("donor_build") != "25G342" or
            Path(evidence.get("image_path", "/missing")).resolve() != image or
            evidence.get("image_bytes") != IMAGE_BYTES or image.stat().st_size != IMAGE_BYTES or
            sha(image) != evidence.get("image_sha256")):
        fail("Final 100 GiB image differs from its completed builder evidence")
    staged = root / "kit-work/share/assembly-inputs/extensions"
    role_manifest = json.loads((staged / "manifest.json").read_text())
    overlay = role_manifest.get("navi21_overlay", {})
    signed = overlay.get("signed_files_sha256", {})
    if role_manifest.get("operation") != "extensions" or len(signed) != 10:
        fail("Image kit lacks the checked Navi 21 extensions role")
    for relative, expected in signed.items():
        path = staged / "payload/extensions" / relative
        if not path.is_file() or sha(path) != expected:
            fail(f"Staged Navi 21 bundle changed before image audit: {relative}")
    attached = subprocess.check_output(
        ["/usr/bin/hdiutil", "attach", "-readonly", "-nomount", "-nobrowse", "-owners", "on",
         "-plist", str(image)], stderr=subprocess.PIPE)
    entities = plistlib.loads(attached).get("system-entities", [])
    whole = SELECT_GPT_DISK(entities)
    try:
        node = whole.removeprefix('/dev/')
        def disk(*args):
            return plistlib.loads(subprocess.check_output(['/usr/sbin/diskutil', *args]))
        if disk('info', '-plist', whole).get('VirtualOrPhysical') != 'Virtual':
            fail('Expected a virtual file-image disk')
        containers = [c for c in disk('apfs', 'list', '-plist')['Containers']
                      if any(disk('info', '-plist', p['DeviceIdentifier']).get('ParentWholeDisk') == node
                             for p in c['PhysicalStores'])]
        if len(containers) != 1:
            fail('Expected one APFS container belonging to this file image')
        systems = [v for v in containers[0]['Volumes'] if 'System' in v.get('Roles', [])]
        if len(systems) != 1:
            fail('Expected one System volume in the file image')
        system_device = systems[0]['DeviceIdentifier']
        selected_snapshot = native.selected(native.snapshots(system_device))
        with tempfile.TemporaryDirectory(prefix='navi21-image-audit-') as tmp:
            with native.mounted(system_device, Path(tmp)/'snapshot', snapshot=selected_snapshot) as system:
                version = plistlib.loads((system/'System/Library/CoreServices/SystemVersion.plist').read_bytes())
                if version.get('ProductBuildVersion') != '26B131':
                    fail('Expected selected snapshot build 26B131')
                verified = {}
                for name in BUNDLES:
                    actual = system / EXT / name
                    expected = staged / "payload/extensions" / EXT / name
                    if not actual.is_dir() or not expected.is_dir():
                        fail(f"Image lacks Navi 21 bundle: {name}")
                    expected_files = {p.relative_to(expected): p for p in expected.rglob("*") if p.is_file()}
                    actual_files = {p.relative_to(actual): p for p in actual.rglob("*") if p.is_file()}
                    if expected_files.keys() != actual_files.keys():
                        fail(f"Image Navi 21 bundle file inventory differs: {name}")
                    for relative, source in expected_files.items():
                        if sha(source) != sha(actual_files[relative]):
                            fail(f"Image Navi 21 file differs: {name}/{relative}")
                    subprocess.run(["/usr/bin/codesign", "--verify", "--strict", str(actual)],
                                   check=True, capture_output=True)
                    verified[name] = len(expected_files)
                compiler = system / COMPILER
                if not compiler.is_file() or sha(compiler) != EXPECTED_COMPILER:
                    fail("Image does not contain the checked 26B131 GPUCompilerImplLazy file")
                report = dict(status="NAVI21_IMAGE_AUDIT_PASSED; no disk written",
                              image_sha256=evidence["image_sha256"],
                              overlay_manifest_sha256=overlay["overlay_manifest_sha256"],
                              compiler_sha256=EXPECTED_COMPILER, bundles=verified,
                              signed_executables=len(signed), selected_snapshot=selected_snapshot)
    finally:
        detach(whole)
    output = root / "navi21-image-audit.json"
    if output.exists():
        fail("Image audit already exists; preserve the earlier report")
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
