#!/usr/bin/env python3
"""Verify two offline HAO extensions role builds and compare every hash-scope entry."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

from build_offline_extensions_role import FAMILIES, EXT, inventory, lock_module, sha


def verify(role: Path, family: str, lock) -> tuple[dict, dict, dict]:
    manifest_path = role / "manifest.json"
    build_path = role / "build.json"
    manifest = json.loads(manifest_path.read_text())
    build = json.loads(build_path.read_text())
    if build["family"] != family or manifest["offline_gpu_role"]["family"] != family:
        raise ValueError(f"family differs: {role}")
    if build["manifest_sha256"] != sha(manifest_path):
        raise ValueError(f"manifest hash differs: {role}")
    if build["hao_role_sha256"] != lock.row_sha256(str(role), without=("build.json",)):
        raise ValueError(f"HAO role hash differs: {role}")
    rows = {row["path"]: row for row in manifest["entries"]}
    if len(rows) != len(manifest["entries"]):
        raise ValueError(f"duplicate manifest path: {role}")
    observed = inventory(role / "payload/extensions" / EXT, str(EXT))
    if rows.keys() != observed.keys():
        raise ValueError(f"manifest and payload paths differ: {role}")
    changed = set(manifest["offline_gpu_role"]["changed_paths"])
    if not changed <= rows.keys():
        raise ValueError(f"changed path absent: {role}")
    for path, actual in observed.items():
        row = rows[path]
        if any(row.get(field) != actual.get(field) for field in
               ("kind", "size", "sha256", "link_target")):
            raise ValueError(f"payload differs: {role}/{path}")
        if family == "navi10-731f":
            # The new role retains original installation metadata while the
            # local extractor stages inherited files/roots with private modes.
            user_roots = [str(EXT / name) for name in manifest["offline_gpu_role"]["source_extension_roots"]]
            same = row["mode"] == actual["mode"]
            staged_file = (actual["kind"] == "file" and actual["mode"] == "600"
                           and row["mode"] in ("644", "755"))
            staged_dir = (actual["kind"] == "directory" and actual["mode"] == "700"
                          and row["mode"] == "755" and
                          any(path == r or path.startswith(r + "/") for r in user_roots))
            if not (same or staged_file or staged_dir):
                raise ValueError(f"Navi 10 staging mode differs: {role}/{path}")
            continue
        if actual["kind"] != "file" or path in changed:
            if row["mode"] != actual["mode"]:
                raise ValueError(f"mode differs: {role}/{path}")
        elif actual["mode"] != "600":
            raise ValueError(f"unexpected stock staging file mode: {role}/{path}")
    details = manifest["offline_gpu_role"]
    for name in sorted(set(details["components"]) | set(details["kernel_kexts"])):
        bundle = role / "payload/extensions" / EXT / name
        if not (bundle / "Contents/Info.plist").is_file():
            continue
        subprocess.run(["/usr/bin/codesign", "--verify", "--deep", "--strict",
                        str(bundle)], check=True, capture_output=True)
    scoped = inventory(role)
    scoped.pop("build.json")
    return build, manifest, scoped


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hao", type=Path, required=True)
    parser.add_argument("--run-a", type=Path, required=True)
    parser.add_argument("--run-b", type=Path, required=True)
    parser.add_argument("--family", choices=FAMILIES, action="append")
    args = parser.parse_args()
    lock = lock_module(args.hao)
    report = {}
    failed = False
    # The separately verified Navi 10 final-role workflow has its own controller.
    # Preserve the original eight-role default for existing reconstruction runs.
    for family in args.family or tuple(f for f in FAMILIES if f != 'navi10-731f'):
        left, left_manifest, left_entries = verify(args.run_a / family, family, lock)
        right, right_manifest, right_entries = verify(args.run_b / family, family, lock)
        differences = []
        for path in sorted(left_entries.keys() | right_entries.keys()):
            if left_entries.get(path) != right_entries.get(path):
                differences.append({"path": path, "run_a": left_entries.get(path),
                                    "run_b": right_entries.get(path)})
        same = (not differences and left["hao_role_sha256"] == right["hao_role_sha256"]
                and left["manifest_sha256"] == right["manifest_sha256"])
        details = left_manifest["offline_gpu_role"]
        report[family] = {"run_a_hash": left["hao_role_sha256"],
                          "run_b_hash": right["hao_role_sha256"],
                          "manifest_sha256": left["manifest_sha256"],
                          "stock_manifest_sha256": details["stock_manifest_sha256"],
                          "input_manifest_sha256": details["input_manifest_sha256"],
                          "components": details["components"],
                          "kernel_kexts": details["kernel_kexts"],
                          "effective_pci_ids": details["effective_pci_ids"],
                          "changed_paths": len(details["changed_paths"]),
                          "changed_entries": [row for row in left_manifest["entries"]
                                              if row["path"] in set(details["changed_paths"])],
                          "removed_paths": details["removed_paths"],
                          "payload_counts": left_manifest["totals"]["extensions"],
                          "symlinks": [{"path": row["path"], "mode": row["mode"],
                                        "target": row["link_target"]}
                                       for row in left_manifest["entries"]
                                       if row["kind"] == "symlink"],
                          "hash_scope_entries": len(left_entries),
                          "matching": same, "differences": differences}
        failed |= not same
    print(json.dumps(report, indent=2, sort_keys=True))
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        sys.exit(f"FAIL: {error}")
