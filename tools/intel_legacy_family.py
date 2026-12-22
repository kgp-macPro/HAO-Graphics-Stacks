#!/usr/bin/env python3
"""Build the pinned OCLP graphics selection for Haswell or Broadwell offline."""
from __future__ import annotations
import argparse, hashlib, json, os, plistlib, shutil, sys
from pathlib import Path
from intel_hd4000_oclp_base import put, sha, PSP_SHA256, PROFILE_COMMIT
from intel_hd5500_overlay import build as broadwell_base

FAMILY_DRIVERS = {
    "haswell": ("AppleIntelHD5000Graphics.kext", "AppleIntelFramebufferAzul.kext"),
    "broadwell": ("AppleIntelBDWGraphics.kext", "AppleIntelBDWGraphicsFramebuffer.kext"),
    "skylake": ("AppleIntelSKLGraphics.kext", "AppleIntelSKLGraphicsFramebuffer.kext"),
}

def build(family, psp, mounted, hao, out):
    if sha(psp) != PSP_SHA256:
        raise ValueError("PSP archive does not match the pinned public input")
    if family == "broadwell":
        broadwell_base(mounted, out)
    elif family == "skylake":
        out.mkdir(parents=True,exist_ok=False)
        for version,names in {
            "12.5-23.4": ["AppleIntelSKLGraphics.kext", "AppleIntelSKLGraphicsFramebuffer.kext"],
            "12.5-25": ["AppleIntelSKLGraphicsMTLDriver.bundle"],
            "12.5": ["AppleIntelSKLGraphicsGLDriver.bundle", "AppleIntelSKLGraphicsVADriver.bundle", "AppleIntelSKLGraphicsVAME.bundle", "AppleIntelGraphicsShared.bundle"],
        }.items():
            for name in names:
                target=out/"System/Library/Extensions"/name;target.parent.mkdir(parents=True,exist_ok=True)
                shutil.copytree(mounted/version/"System/Library/Extensions"/name,target,symlinks=True)
        rel=Path("System/Library/Frameworks/OpenCL.framework")
        (out/rel).parent.mkdir(parents=True,exist_ok=True)
        shutil.copytree(mounted/"12.5"/rel,out/rel,symlinks=True)
    else:
        # Select the common 3802 entries, not Ivy's Big Sur GVA/OpenCL layer.
        profile=json.loads((hao/"tools/oclp-hardware/profiles/mbp92.json").read_text())
        if profile["source_commit"]!=PROFILE_COMMIT or profile["psp_sha256"]!=PSP_SHA256:
            raise ValueError("OCLP source profile differs")
        out.mkdir(parents=True,exist_ok=False)
        records={}
        for item in profile["entries"]:
            if item["patch"] in ("Metal 3802 Common", "Metal 3802 .metallibs Tahoe", "Monterey OpenCL", "Tahoe Graphics"):
                put(mounted/item["support_package_relative_path"],out/item["destination"].lstrip("/"),records,{})
        ext=out/"System/Library/Extensions"
        ext.mkdir(parents=True)
        parts={
            "12.5-23.4": ["AppleIntelHD5000Graphics.kext", "AppleIntelFramebufferAzul.kext"],
            "12.5": ["AppleIntelHD5000GraphicsGLDriver.bundle", "AppleIntelHD5000GraphicsMTLDriver.bundle", "AppleIntelHD5000GraphicsVADriver.bundle", "AppleIntelHSWVA.bundle", "AppleIntelGraphicsShared.bundle"],
        }
        for version,names in parts.items():
            for name in names:
                target=ext/name
                if target.exists(): shutil.rmtree(target)
                shutil.copytree(mounted/version/"System/Library/Extensions"/name,target,symlinks=True)
        for name in ("AppleGVA.framework","AppleGVACore.framework"):
            shutil.copytree(mounted/"12.5/System/Library/PrivateFrameworks"/name,
                            out/"System/Library/PrivateFrameworks"/name,symlinks=True,dirs_exist_ok=True)
        for rel in ("System/Library/Frameworks/CoreMediaIO.framework", "System/Library/LaunchDaemons/com.apple.cmio.AppleCameraAssistant.plist"):
            src=mounted/"14.0 Beta 1"/rel;dst=out/rel;dst.parent.mkdir(parents=True,exist_ok=True)
            if src.is_dir():shutil.copytree(src,dst,symlinks=True,dirs_exist_ok=True)
            else:shutil.copyfile(src,dst)
    binding={}
    for name in FAMILY_DRIVERS[family]:
        info=plistlib.loads((out/"System/Library/Extensions"/name/"Contents/Info.plist").read_bytes())
        ids=set()
        for p in info.get("IOKitPersonalities",{}).values():
            for key in ("IOPCIPrimaryMatch","IOPCIMatch"):
                ids.update(x.lower() for x in p.get(key,"").split())
        binding[name]=sorted(ids)
    common=set.intersection(*(set(x) for x in binding.values()))
    if not common:raise ValueError("accelerator and framebuffer have no common PCI binding")
    files={}
    for p in sorted(out.rglob("*")):
        if p.name=="manifest.json":continue
        rel=str(p.relative_to(out))
        if p.is_symlink():files[rel]={"type":"symlink","target":os.readlink(p)}
        elif p.is_file():files[rel]={"type":"file","sha256":sha(p)}
    record={"family":family,"target_build":"26B131","psp_sha256":PSP_SHA256,
            "status":"ordered OCLP GPU source layer built; target hardware untested",
            "kernel_binding":binding,"common_pci_binding":sorted(common),"files":files}
    (out/"manifest.json").write_text(json.dumps(record,indent=2,sort_keys=True)+"\n")
    return {"family":family,"entries":len(files),"manifest_sha256":sha(out/"manifest.json")}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--family",choices=tuple(FAMILY_DRIVERS),required=True)
    for name in ("psp","mounted","hao","out"):p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    try:print(json.dumps(build(a.family,a.psp,a.mounted,a.hao,a.out),indent=2))
    except (OSError,ValueError) as e:sys.exit(str(e))
