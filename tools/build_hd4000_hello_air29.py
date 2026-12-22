#!/usr/bin/env python3
"""Rebuild the 26B131 hello metallib with HAO's AIR-2.9-safe direct path.

This is an offline source experiment. It changes one HAO builder choice in
memory, keeps HAO's metadata and function checks, and never edits HAO source
or an installed System. Physical HD 4000 rendering remains unverified.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile


HAO_COMMIT = "b3367205d7244fb4289a186cb487fea3f3a40235"
BUILDER_SHA = "fb1c5eea28ca80bc5367ace90ecba65337ea707b1d9e2a6a03c0f50cf6316c3d"
SOURCE_SHA = "471dead698e6645bceac2d77278f816298f19fe43c1a91b2b8cf9fc51594a941"
OUTPUT_SHA = "d8156e7d50712002e64ff53ee6ed6acc40776e78ad25265a3bef219574dc7dc8"
METAL_VERSION = "32023.883"
RELATIVE = Path("System/Library/PrivateFrameworks/SetupAssistantSupportUI.framework/Versions/A/Resources/default.metallib")
OLD = "    direct_assembly = fix in (golden_gate, legacy_sync)"
NEW = "    direct_assembly = True  # AIR 2.9 direct-assembly trial"


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def build(hao: Path, system: Path, output: Path) -> dict:
    if output.exists() or output.is_symlink():
        raise ValueError(f"output already exists: {output}")
    commit = subprocess.check_output(["/usr/bin/git", "-C", str(hao), "rev-parse", "HEAD"], text=True).strip()
    if commit != HAO_COMMIT:
        raise ValueError("HAO source commit differs")
    builder = (hao / "cache/metallib/lib/build_metallib.py").resolve()
    library = (system / RELATIVE).resolve()
    if sha(builder) != BUILDER_SHA or sha(library) != SOURCE_SHA:
        raise ValueError("HAO builder or Golden Gate hello library differs")
    version = subprocess.check_output(["xcrun", "metal", "--version"], text=True)
    if METAL_VERSION not in version:
        raise ValueError("this AIR 2.9 trial is pinned to Metal Toolchain 32023.883")
    code = builder.read_text()
    if code.count(OLD) != 1:
        raise ValueError("HAO direct-assembly selection differs")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".hd4000-hello-", dir=output.parent) as temp:
        stage = Path(temp) / "hello"
        original_argv, original_path = sys.argv, sys.path[:]
        try:
            sys.argv = [str(builder), str(library), str(stage)]
            sys.path.insert(0, str(builder.parent))
            exec(compile(code.replace(OLD, NEW), str(builder), "exec"),
                 {"__file__": str(builder), "__name__": "__main__"})
        finally:
            sys.argv, sys.path = original_argv, original_path
        report = json.loads((stage / "report.json").read_text())
        if (report.get("input_sha256") != SOURCE_SHA or
            report.get("output_sha256") != OUTPUT_SHA or
            sha(stage / "default.metallib") != OUTPUT_SHA or
            len(report.get("functions", [])) != 9 or
            report.get("changed") != ["textFragment", "textFragment_watchPreview"] or
            len(report.get("rewritten_definitions", [])) != 8):
            raise ValueError("hello repair output differs from checked AIR 2.9 trial")
        record = {
            "status": "AIR 2.9 hello metallib built; HD 4000 visual test pending",
            "target_build": "26B131", "hao_commit": HAO_COMMIT,
            "metal_toolchain": METAL_VERSION, "source_sha256": SOURCE_SHA,
            "output_sha256": OUTPUT_SHA, "hao_builder_sha256": BUILDER_SHA,
            "builder_change": {"from": OLD.strip(), "to": NEW.strip()},
            "metadata_validation": "HAO assembled_module and refuse_bad_state passed for all changed functions",
        }
        (stage / "manifest.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
        stage.rename(output)
    return {"status": record["status"], "output_sha256": OUTPUT_SHA,
            "manifest_sha256": sha(output / "manifest.json")}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hao", type=Path, required=True)
    parser.add_argument("--system", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(build(args.hao, args.system, args.out), indent=2))
    except (OSError, ValueError, subprocess.CalledProcessError, KeyError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
