#!/usr/bin/env python3
"""Compare independent local ring-sync builds and emit hash-only evidence."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess


DIRECT = ("vega10-687f", "navi21-shared", "navi23-73ff")
CARRIER = ("ivybridge", "haswell", "broadwell", "skylake", "kaby", "ice", "polaris-67xx")
EXT = Path("System/Library/Extensions")
RB = Path("System/Library/PrivateFrameworks/RenderBox.framework")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_overlay(path: Path, expected_digest: str) -> dict:
    manifest_path = path / "manifest.json"
    if sha(manifest_path) != expected_digest:
        raise ValueError(f"overlay manifest differs: {path}")
    manifest = json.loads(manifest_path.read_text())
    if set(manifest) != {"format", "pack", "phase", "files"} or manifest["format"] != 1:
        raise ValueError(f"overlay schema differs: {path}")
    for relative, meta in manifest["files"].items():
        if sha(path / "files" / relative) != meta["sha256"]:
            raise ValueError(f"overlay file differs: {relative}")
    return manifest


def strict_signature(path: Path) -> None:
    subprocess.run(["/usr/bin/codesign", "--verify", "--deep", "--strict", str(path)],
                   check=True, capture_output=True, text=True)


def direct(root: Path, family: str) -> dict:
    record = json.loads((root / "source-record.json").read_text())
    if record["family"] != family or record["status"] != "offline staging only; no physical GPU or ring-sync result":
        raise ValueError(f"{family}: direct record differs")
    manifest = verify_overlay(root / "overlay", record["overlay_manifest_sha256"])
    if manifest["phase"] != "installer" or len(manifest["files"]) != 3:
        raise ValueError(f"{family}: expected installer-phase three-file overlay")
    bundles = list((root / "complete-bundle" / EXT).glob("*MTLDriver.bundle"))
    if len(bundles) != 1:
        raise ValueError(f"{family}: expected one Metal bundle")
    bundle = bundles[0]
    files = {str(p.relative_to(bundle)): sha(p) for p in bundle.rglob("*") if p.is_file()}
    if files != record["output_hashes"]:
        raise ValueError(f"{family}: complete Metal bundle hashes differ")
    strict_signature(bundle)
    expected = {str(EXT / bundle.name / rel) for rel in (
        "Contents/Frameworks/libHAORingSync.dylib",
        f"Contents/MacOS/{bundle.name.removesuffix('.bundle')}",
        "Contents/_CodeSignature/CodeResources")}
    if set(manifest["files"]) != expected:
        raise ValueError(f"{family}: direct overlay path set differs")
    return {"family": family, "carrier": "Metal driver", "role_sha256": record["role_sha256"],
            "overlay_manifest_sha256": record["overlay_manifest_sha256"],
            "output_hashes": files, "source_sha256": record["derived_source_sha256"],
            "license": record["license"]}


def carrier(root: Path, family: str) -> dict:
    record = json.loads((root / "source-record.json").read_text())
    if record["family"] != family or not record["status"].startswith("offline staging only"):
        raise ValueError(f"{family}: carrier record differs")
    first = verify_overlay(root / "first-install-overlay", record["first_install_manifest_sha256"])
    post = verify_overlay(root / "post-install-overlay", record["post_install_manifest_sha256"])
    if first["phase"] != "live-capable" or post["phase"] != "live-capable":
        raise ValueError(f"{family}: RenderBox phase differs")
    if len(first["files"]) != 5 or len(post["files"]) != 4:
        raise ValueError(f"{family}: expected five-file first and four-file update overlay")
    if set(first["files"]) - set(post["files"]) != {str(RB / "Versions/A/Resources/default.metallib")}:
        raise ValueError(f"{family}: post-install resource scope differs")
    framework = root / "complete-framework" / RB
    strict_signature(framework)
    for name, digest in record["output_sha256"].items():
        if sha(framework / "Versions/A" / name) != digest:
            raise ValueError(f"{family}: complete framework file differs: {name}")
    return {"family": family, "carrier": "scoped RenderBox rbfix.dylib",
            "role_sha256": record["role_sha256"],
            "input_renderbox_manifest_sha256": record["input_renderbox_manifest_sha256"],
            "first_install_manifest_sha256": record["first_install_manifest_sha256"],
            "post_install_manifest_sha256": record["post_install_manifest_sha256"],
            "output_hashes": record["output_sha256"],
            "source_sha256": record["derived_source_sha256"], "license": record["license"]}


def main(args: argparse.Namespace) -> None:
    results = {}
    for family in DIRECT + CARRIER:
        roots = ((args.direct_a / family, args.direct_b / family) if family in DIRECT else
                 (args.polaris_a, args.polaris_b) if family == "polaris-67xx" else
                 (args.carrier_a / family, args.carrier_b / family))
        check = direct if family in DIRECT else carrier
        first, second = (check(root, family) for root in roots)
        if first != second:
            keys = sorted(k for k in first.keys() | second.keys() if first.get(k) != second.get(k))
            raise ValueError(f"{family}: independent output differs in {keys}")
        first["independent_rebuild_matches"] = True
        first["physical_result"] = "none for this exact ring-sync output"
        results[family] = first
    evidence = {"target_build": "26B131", "build_host": "Intel X299; no M1",
                "status": "ten offline family ring-sync outputs; no physical result for these exact outputs",
                "licensing": "upstream PolyForm Noncommercial source and derived binaries kept local",
                "results": results}
    args.output.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n")
    print("PASS: 10/10 independent local ring-sync outputs and signatures; hash-only evidence written")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("direct_a", "direct_b", "carrier_a", "carrier_b", "polaris_a", "polaris_b", "output"):
        parser.add_argument("--" + name.replace("_", "-"), dest=name, type=Path, required=True)
    args = parser.parse_args()
    try:
        main(args)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"FAIL: {error}\n")
