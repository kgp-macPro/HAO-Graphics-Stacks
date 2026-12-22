#!/usr/bin/env python3
"""Stage pinned HD 4000 donor inputs and source-built RenderBox adapter.

HAO's intel-hd4000 pack must still apply its ordered Metal and shader edits.
This package is not a replacement for that pack or a bootable image.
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
from intel_igpu_preflight import sha256
from build_hd4000_renderbox_adapter import HAO_COMMIT


COMPONENTS = {
    "11.7.10-23.4": (
        "AppleIntelFramebufferCapri.kext", "AppleIntelHD4000Graphics.kext",
    ),
    "11.7.10": (
        "AppleIntelHD4000GraphicsGLDriver.bundle",
        "AppleIntelHD4000GraphicsMTLDriver.bundle",
        "AppleIntelHD4000GraphicsVADriver.bundle",
        "AppleIntelIVBVA.bundle", "AppleIntelGraphicsShared.bundle",
    ),
}
PCI_TOKEN = "0x01668086"


def build(dmg_root: Path, adapter: Path, hao: Path, out: Path) -> dict:
    if out.exists() or out.is_symlink():
        raise ValueError(f"output already exists: {out}")
    commit = subprocess.run(["/usr/bin/git", "-C", str(hao), "rev-parse", "HEAD"],
                            check=True, capture_output=True, text=True).stdout.strip()
    if commit != HAO_COMMIT:
        raise ValueError("HAO source is not at pinned HD 4000 commit")
    adapter_record = json.loads((adapter / "manifest.json").read_text())
    if adapter_record["hao_commit"] != commit or sha256(adapter / "libmetal-framebuffer.dylib") != adapter_record["dylib_sha256"]:
        raise ValueError("HD 4000 framebuffer adapter differs from pinned source build")
    selected = {}
    for version, names in COMPONENTS.items():
        for name in names:
            path = dmg_root / version / "System/Library/Extensions" / name
            if not path.is_dir():
                raise ValueError(f"missing OCLP HD 4000 donor: {version}/{name}")
            selected[name] = (version, path)
    binding = {}
    for name in COMPONENTS["11.7.10-23.4"]:
        info = selected[name][1] / "Contents/Info.plist"
        data = plistlib.loads(info.read_bytes())
        personalities = [label for label, item in data.get("IOKitPersonalities", {}).items()
                         if PCI_TOKEN in (item.get("IOPCIPrimaryMatch", "") + " " +
                                          item.get("IOPCIMatch", "")).lower().split()]
        if not personalities:
            raise ValueError(f"{name} does not match Intel 8086:0166")
        binding[name] = {"info_sha256": sha256(info), "personalities": personalities}
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".hd4000-", dir=out.parent) as temp:
        stage = Path(temp) / "candidate"
        records = {}
        for name, (version, source) in selected.items():
            destination = stage / "System/Library/Extensions" / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(source, destination, symlinks=True)
            records[name] = {
                "oclp_version": version,
                "files": {str(path.relative_to(destination)): sha256(path)
                          for path in destination.rglob("*") if path.is_file() and not path.is_symlink()},
            }
        library = stage / "usr/lib/libmetal-framebuffer.dylib"
        library.parent.mkdir(parents=True)
        shutil.copyfile(adapter / library.name, library)
        record = {
            "status": "HD 4000 core donor and RenderBox adapter staged; HAO pack/image pending",
            "pci_id": "8086:0166", "target_build": "26B131",
            "hao_commit": commit, "hao_pack": "intel-hd4000",
            "hao_recipe": "golden-gate-metal-framebuffer after metalold-selectors",
            "oclp_binding": binding, "oclp_components": records,
            "adapter_sha256": sha256(library),
            "physical_references": ["lythka MacBookPro9,2", "StefanAlMare MacBookPro9,1 dual GPU"],
            "qualification": "Use HAO ordered pack; verify actual active iGPU and RenderBox pixels on each target",
        }
        (stage / "manifest.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
        stage.rename(out)
    return {"status": record["status"], "components": len(records),
            "adapter_sha256": record["adapter_sha256"],
            "manifest_sha256": sha256(out / "manifest.json")}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--oclp-dmg-root", type=Path, required=True)
    parser.add_argument("--adapter", type=Path, required=True)
    parser.add_argument("--hao", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(build(args.oclp_dmg_root, args.adapter, args.hao, args.out), indent=2))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError,
            plistlib.InvalidFileException, json.JSONDecodeError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
