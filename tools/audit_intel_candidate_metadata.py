#!/usr/bin/env python3
"""Audit Intel candidate PCI binding and kext metadata without building a BootKC.

This checks files and dependency declarations against an offline extensions
catalog. It does not check kernel symbol resolution, boot authorization or a
physical device attachment.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import plistlib
import sys
from pathlib import Path

from assemble_intel_family import EXT, KEXTS


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def identities(root: Path) -> dict[str, dict]:
    result = {}
    for path in root.rglob("Info.plist"):
        try:
            info = plistlib.loads(path.read_bytes())
        except (OSError, ValueError, plistlib.InvalidFileException):
            continue
        bundle_id = info.get("CFBundleIdentifier")
        if bundle_id and ".kext" in str(path):
            result[bundle_id] = {"version": info.get("CFBundleVersion"),
                                 "path": str(path.relative_to(root))}
    return result


def pci_matches(personalities: dict) -> set[str]:
    return {entry.lower() for row in personalities.values()
            for key in ("IOPCIPrimaryMatch", "IOPCIMatch")
            for entry in row.get(key, "").split()}


def audit(root: Path, baseline: Path, locks: Path) -> dict:
    catalog = identities(baseline)
    expected = json.loads(locks.read_text())["families"]
    result = {}
    for family, kext_names in KEXTS.items():
        candidate = root / family
        manifest = json.loads((candidate / "manifest.json").read_text())
        if manifest["family"] != family or set(manifest["kernel_kexts"]) != set(kext_names):
            raise ValueError(f"incorrect kext inventory: {family}")
        for field in ("payload_sha256", "renderbox_manifest_sha256", "hao_row_sha256"):
            if manifest[field] != expected[family][field]:
                raise ValueError(f"reference lock differs: {family} {field}")
        payload = candidate / "payload/gpu"
        available = catalog | identities(payload / EXT)
        checks = {}
        for name in kext_names:
            bundle = payload / EXT / name
            info = plistlib.loads((bundle / "Contents/Info.plist").read_bytes())
            recorded = manifest["kernel_kexts"][name]
            binary = bundle / "Contents/MacOS" / info["CFBundleExecutable"]
            for key, actual in (("bundle_id", info["CFBundleIdentifier"]),
                                ("version", info["CFBundleVersion"]),
                                ("dependencies", info.get("OSBundleLibraries", {})),
                                ("personalities", info.get("IOKitPersonalities", {})),
                                ("binary_sha256", sha256(binary))):
                if recorded[key] != actual:
                    raise ValueError(f"manifest and kext differ: {family} {name} {key}")
            unresolved = sorted(dep for dep in recorded["dependencies"]
                                if dep not in available and not dep.startswith("com.apple.kpi."))
            checks[name] = {"bundle_id": recorded["bundle_id"],
                            "pci_matches": sorted(pci_matches(recorded["personalities"])),
                            "declared_dependencies": recorded["dependencies"],
                            "dependencies_absent_from_catalog": unresolved}
        accel = pci_matches(manifest["kernel_kexts"][kext_names[0]]["personalities"])
        fb = set().union(*(pci_matches(manifest["kernel_kexts"][name]["personalities"])
                           for name in kext_names[1:]))
        targets = {"0x" + pci.split(":")[1] + "8086" for pci in manifest["renderbox_pci_ids"]}
        if not targets or not targets <= accel & fb:
            raise ValueError(f"RenderBox target lacks paired kext binding: {family}")
        if any(check["dependencies_absent_from_catalog"] for check in checks.values()):
            raise ValueError(f"declared dependency absent from offline catalog: {family}")
        result[family] = {"renderbox_pci_ids": manifest["renderbox_pci_ids"],
                          "kexts": checks, "metadata_catalog_check": "pass",
                          "bootkc_link": "not tested", "efi_static_check": "no target-board EFI supplied",
                          "hardware_boot": "not tested"}
    return {"format": 1, "scope": "offline metadata only; no BootKC or EFI validation",
            "baseline_kext_ids": len(catalog), "families": result}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--lock", type=Path, required=True)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    result = audit(args.root, args.baseline, args.lock)
    output = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.report:
        args.report.write_text(output)
    print(output, end="")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        sys.exit(str(error))
