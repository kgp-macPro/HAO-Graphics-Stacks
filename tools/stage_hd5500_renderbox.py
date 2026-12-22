#!/usr/bin/env python3
"""Stage an untested HD 5500 RenderBox driver-side source candidate.

Reuses lythka's pinned framebuffer adapter and guarded Mach-O weak-load edit.
It does not establish that the HD 5500 Metal backend supports the adapter.
"""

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
from build_hd4000_renderbox_adapter import HAO_COMMIT


DRIVER = Path("System/Library/Extensions/AppleIntelBDWGraphicsMTLDriver.bundle/Contents/MacOS/AppleIntelBDWGraphicsMTLDriver")
LIBRARY = Path("usr/lib/libmetal-framebuffer.dylib")
ORIGINAL_SHA256 = "1bcdceb3efc8a8491ce15b8ddbd0cb2e4414ac56f217ab23d3eb9004569c8052"


def run(*items: object) -> str:
    return subprocess.run([str(x) for x in items], check=True,
                          capture_output=True, text=True).stdout.strip()


def build(base: Path, adapter: Path, hao: Path, output: Path) -> dict:
    if output.exists() or output.is_symlink():
        raise ValueError(f"output already exists: {output}")
    source_record = json.loads((base / "manifest.json").read_text())
    if source_record["pci_id"] != "8086:1616" or sha256(base / DRIVER) != ORIGINAL_SHA256:
        raise ValueError("HD 5500 original driver differs from checked OCLP input")
    adapter_record = json.loads((adapter / "manifest.json").read_text())
    if adapter_record["hao_commit"] != HAO_COMMIT or sha256(adapter / LIBRARY.name) != adapter_record["dylib_sha256"]:
        raise ValueError("HD 4000 adapter source build differs from pinned input")
    if run("/usr/bin/git", "-C", hao, "rev-parse", "HEAD") != HAO_COMMIT:
        raise ValueError("HAO Mach-O editor is not at pinned commit")
    editor = hao / "patches/golden-gate-metal-framebuffer/src/add_weak_dylib.py"
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".hd5500-renderbox-", dir=output.parent) as temp:
        stage = Path(temp) / "overlay"
        shutil.copytree(base, stage, symlinks=True)
        driver = stage / DRIVER
        edited = stage / "driver-edited"
        edit_result = run(sys.executable, editor, driver, edited, "/usr/lib/libmetal-framebuffer.dylib")
        edit_result = "+ " + edit_result.split(": + ", 1)[1]
        edited.replace(driver)
        driver.chmod(0o755)
        library = stage / LIBRARY
        library.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(adapter / LIBRARY.name, library)
        library.chmod(0o755)
        bundle = driver.parents[2]
        nested = [path for path in bundle.rglob("*") if path.is_file() and
                  not path.is_symlink() and path != driver and
                  path.read_bytes()[:4] == b"\xcf\xfa\xed\xfe"]
        for path in sorted(nested):
            run("/usr/bin/codesign", "--force", "--sign", "-", "--timestamp=none", path)
        run("/usr/bin/codesign", "--force", "--sign", "-", "--timestamp=none", driver)
        run("/usr/bin/codesign", "--force", "--sign", "-", "--timestamp=none", bundle)
        run("/usr/bin/codesign", "--verify", "--deep", "--strict", bundle)
        run("/usr/bin/codesign", "--verify", "--strict", library)
        linked = run("/usr/bin/otool", "-L", driver)
        if "/usr/lib/libmetal-framebuffer.dylib" not in linked:
            raise ValueError("weak RenderBox adapter dependency missing")
        record = {
            "status": "HD 5500 RenderBox source candidate built; no Intel GPU or RenderBox validation",
            "pci_id": "8086:1616", "target_build": "26B131",
            "base_manifest_sha256": sha256(base / "manifest.json"),
            "hao_commit": HAO_COMMIT,
            "editor_sha256": sha256(editor),
            "edit_result": edit_result,
            "original_driver_sha256": ORIGINAL_SHA256,
            "signed_driver_sha256": sha256(driver),
            "signed_bundle_resources_sha256": sha256(bundle / "Contents/_CodeSignature/CodeResources"),
            "adapter_sha256": sha256(library),
            "qualification": "Run Intel Metal and framebuffer readback on physical 8086:1616 before any install trial",
        }
        source_record["status"] = record["status"]
        source_record["renderbox"] = "untested weak-load adapter variant; see renderbox-candidate.json"
        for path in bundle.rglob("*"):
            if path.is_file() and not path.is_symlink():
                key = str(path.relative_to(stage))
                source_record["files"][key]["sha256"] = sha256(path)
                source_record["files"][key]["transformation"] = "ad hoc signed RenderBox source candidate"
        source_record["files"][str(LIBRARY)] = {
            "source_version": f"HAO {HAO_COMMIT}", "sha256": sha256(library),
            "transformation": "source-built framebuffer adapter",
        }
        (stage / "manifest.json").write_text(json.dumps(source_record, indent=2, sort_keys=True) + "\n")
        (stage / "renderbox-candidate.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
        stage.rename(output)
    return record


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--adapter", type=Path, required=True)
    parser.add_argument("--hao", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(build(args.base, args.adapter, args.hao, args.out), indent=2))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError,
            json.JSONDecodeError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
