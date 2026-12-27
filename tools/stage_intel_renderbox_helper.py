#!/usr/bin/env python3
"""Compile PCI-gated Intel RenderBox source helpers from pinned X299 code.

These are source-build candidates only. A complete four-file overlay needs
the matching 26B131 RenderBox cache and physical framebuffer probe results.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stage_navi21_renderbox import X299_FILES, PROFILE, PROFILE_SHA256, replace, sha
from intel_build_environment import build_environment


TARGETS = {
    "hd4000": "0166",
    "hd5500": "1616",
    "hd630": "5912",
    "uhd630-coffee": "3e92",
    "uhd630-comet": "9bc5",
    "ivybridge-family": "0162 0166",
    "haswell-family": "0412 0a26 0a2e 0d22 0d26",
    "broadwell-family": "1612 1616 161e 1622 1626 162b",
    "skylake-family": "1912 1916 191b 191e 1926 1927 1932 193b",
    "kaby-family": "5912 5916 591b 591c 591e 5923 5926 5927 87c0 3e91 3e92 3e98 3e9b 3ea5 3ea6 9bc4 9bc5 9bc8",
    "ice-family": "8a51 8a52 8a53 8a5a 8a5c",
}
GUARD_FILES = ("IntelPCIDeviceGuard.h", "IntelPCIDeviceGuard.m")


def build(x299: Path, output: Path, variant: str, sdk: Path, clang: Path | None = None) -> dict:
    if output.exists() or output.is_symlink():
        raise ValueError(f"output already exists: {output}")
    source = x299 / "tools/renderbox"
    for relative, expected in X299_FILES.items():
        if sha(source / relative) != expected:
            raise ValueError(f"X299 RenderBox source differs: {relative}")
    if sha(source / PROFILE) != PROFILE_SHA256:
        raise ValueError("X299 scoped RenderBox profile differs")
    if not sdk.is_dir():
        raise ValueError("macOS SDK is missing")
    if clang is None:
        clang = Path(subprocess.check_output(
            ["/usr/bin/xcrun", "--find", "clang"], text=True).strip())
    environment, toolchain = build_environment(clang, sdk)
    output.mkdir(parents=True)
    staged = output / "source"
    staged.mkdir()
    for relative in (*X299_FILES, PROFILE):
        destination = staged / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / relative, destination)
    guard_source = Path(__file__).with_name("amd_family")
    device_ids = TARGETS[variant].split()
    for old, new in zip(("AMDPCIDeviceGuard.h", "AMDPCIDeviceGuard.m"), GUARD_FILES):
        content = (guard_source / old).read_text()
        content = content.replace("AMDPCIDeviceGuard.h", "IntelPCIDeviceGuard.h")
        content = content.replace("HAOAMDDeviceAllowed", "HAOIntelDeviceAllowed")
        content = content.replace("vendor != 0x1002", "vendor != 0x8086")
        content = content.replace("return NO; /* HAO_DEVICE_ALLOWLIST */",
                                  "return " + " || ".join(f"product == 0x{value}" for value in device_ids) + ";")
        (staged / new).write_text(content)
    profile = staged / PROFILE
    replace(staged / "AgentRenderBoxFix.m",
            '[device.name isEqualToString:@"AMD Radeon VII"]', "HAOIntelDeviceAllowed(device)", 1)
    replace(profile, '[device.name isEqualToString:@"AMD Radeon VII"]',
            "HAOIntelDeviceAllowed(device)", 2)
    replace(staged / "RenderBoxSpecialization.inc",
            '[dev.name isEqualToString:@"AMD Radeon VII"]', "HAOIntelDeviceAllowed(dev)", 1)
    replace(staged / "RenderBoxSpecialization.inc", '#import "DestinationRead.h"',
            '#import "DestinationRead.h"\n#import "IntelPCIDeviceGuard.h"', 1)
    replace(staged / "RenderBoxSpecialization.inc", "_x299_explicit",
            f"_{variant.replace('-', '_')}_explicit", 1)
    replace(profile,
            '    "/Users/kgp/Applications/Brave Browser Apps.localized/YouTube.app/Contents/MacOS/app_mode_loader",\n',
            "", 1)
    replace(profile,
            '    "/Applications/About This Hack-glass.app/Contents/MacOS/About This Hack-glass",\n',
            "", 1)
    replace(profile,
            '/* UI hosts observed on the physical X299. Keep widgets and dynamic icons. */',
            '/* Golden Gate UI hosts selected for a conservative Intel trial. */', 1)
    replace(profile,
            '/* Local A/B candidate only. These processes do not need the widget adapter. */\n'
            'static const char *const excludedPaths[] = {\n'
            '    "/System/Applications/Maps.app/Contents/MacOS/Maps",\n'
            '    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",\n'
            '    "/Applications/extFS for Mac.app/Contents/Resources/FSMenuApp.app/Contents/MacOS/FSMenuApp",\n'
            '    "/Applications/extFS for Mac.app/Contents/MacOS/FSApp",\n'
            '};\n\n',
            '', 1)
    replace(profile,
            '    for (size_t i = 0; i < sizeof(excludedPaths)/sizeof(excludedPaths[0]); ++i) {\n'
            '        if (!strcmp(resolved, excludedPaths[i])) {\n'
            '            os_log_with_type(OS_LOG_DEFAULT, OS_LOG_TYPE_DEFAULT,\n'
            '                             "HAO X299 global RenderBox skipped process=%{public}s", getprogname());\n'
            '            return;\n'
            '        }\n'
            '    }\n',
            '', 1)
    replace(profile,
            '/* A/B: keep the widget adapter, but do not activate it in Settings UI hosts. */',
            '/* Keep Settings UI hosts out of the first Intel trial. */', 1)
    profile.write_text(profile.read_text().replace("HAO X299", f"HAO Intel {variant}")
                       .replace("Radeon VII unavailable", "Intel PCI device unavailable"))
    prepare = staged / "prepare.py"
    replace(prepare, "'x299-renderbox-26b131'",
            f"'{variant}-renderbox-26b131-candidate'", 1)
    replace(prepare, "'-framework', 'Foundation',",
            "'-I', str(SOURCE), '-framework', 'Foundation',", 1)
    replace(prepare, "'-framework', 'CoreFoundation',",
            "'-framework', 'CoreFoundation', '-framework', 'IOKit',", 1)
    replace(prepare, "SOURCE / 'AgentRenderBoxFix.m', SOURCE / 'DestinationRead.m'",
            f"SOURCE / '{PROFILE}', SOURCE / 'DestinationRead.m'", 1)
    replace(prepare, "SOURCE / 'DestinationRead.m', '-o', adapter",
            "SOURCE / 'DestinationRead.m', SOURCE / 'IntelPCIDeviceGuard.m', '-o', adapter", 1)
    replace(prepare, "    if args.output.exists() or args.output.is_symlink():",
            "    if args.scoped_helper:\n"
            "        raise ValueError('External helper is not accepted for Intel candidates')\n"
            "    if args.output.exists() or args.output.is_symlink():", 1)
    # Keep the pinned X299 source intact. Only the generated Intel preparer
    # receives the explicit ad-hoc CMS reservation, independent of host defaults.
    replace(prepare, "run('/usr/bin/codesign', '--force', '--sign', '-'",
            "run('/usr/bin/codesign', '--force', '--sign', '-', '--signature-size', '8'", 2)
    helper = output / "rbfix.dylib"
    compiled = subprocess.run(
        ["xcrun", "clang", "-arch", "x86_64", "-mmacosx-version-min=26.0",
         "-O2", "-fobjc-arc", "-dynamiclib", "-install_name", "@loader_path/rbfix.dylib",
         "-I", str(staged), "-framework", "Foundation", "-framework", "Metal",
         "-framework", "CoreFoundation", "-framework", "IOKit", str(profile),
         str(staged / "DestinationRead.m"), str(staged / GUARD_FILES[1]),
         "-o", str(helper)], capture_output=True, text=True, env=environment, umask=0o022,
    )
    if compiled.returncode:
        raise ValueError(f"Intel RenderBox helper compilation failed: {compiled.stderr[-2000:]}")
    subprocess.run(["/usr/bin/codesign", "--force", "--sign", "-", "--timestamp=none",
                    "--signature-size", "8", str(helper)], check=True,
                   capture_output=True, env=environment)
    subprocess.run(["/usr/bin/codesign", "--verify", "--strict", str(helper)],
                   check=True, capture_output=True)
    record = {
        "status": "PCI-gated Intel RenderBox helper built; full overlay and physical result pending",
        "variant": variant, "pci_id": "8086:" + device_ids[0],
        "target_build": "26B131",
        "helper_sha256": sha(helper),
        "source_sha256": {str(path.relative_to(staged)): sha(path)
                          for path in staged.rglob("*") if path.is_file()},
        "x299_source_sha256": X299_FILES,
        "x299_profile_sha256": PROFILE_SHA256,
        "qualification": "Run exact-device framebuffer readback before adapting RenderBox on physical Intel GPU",
        "toolchain": toolchain,
    }
    if len(device_ids) > 1:
        record["pci_ids"] = ["8086:" + value for value in device_ids]
    (output / "manifest.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
    return {key: record[key] for key in ("status", "variant", "pci_id", "helper_sha256")}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--x299", type=Path, required=True)
    parser.add_argument("--variant", choices=tuple(TARGETS), required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--clang", type=Path,
                        help="explicit Xcode 26.5 clang; the reference version is always checked")
    parser.add_argument("--sdk", type=Path, default=Path(
        "/Library/Developer/CommandLineTools/SDKs/MacOSX26.5.sdk"))
    args = parser.parse_args()
    try:
        print(json.dumps(build(args.x299, args.output, args.variant, args.sdk, args.clang), indent=2))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
