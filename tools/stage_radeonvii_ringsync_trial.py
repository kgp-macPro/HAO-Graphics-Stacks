#!/usr/bin/env python3
"""Build an offline GFX9 ring-sync trial from the physical X299 MPSGraph bundle.

This never writes the running System volume. Derived Liberator source and
Apple-derived outputs stay in the local build directory with their licenses.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path
import plistlib
import shutil
import sys
import tempfile

_common_spec = importlib.util.spec_from_file_location(
    "stage_rx6800xt_ringsync_trial", Path(__file__).with_name("stage_rx6800xt_ringsync_trial.py"))
assert _common_spec and _common_spec.loader
common = importlib.util.module_from_spec(_common_spec)
_common_spec.loader.exec_module(common)


ROOT = Path(__file__).resolve().parents[1]
BUNDLE = Path("System/Library/Extensions/AMDRadeonX5000MTLDriver.bundle")
DRIVER = Path("Contents/MacOS/AMDRadeonX5000MTLDriver")
HELPER = Path("Contents/Frameworks/libHAORingSync.dylib")
SIGNATURE = Path("Contents/_CodeSignature/CodeResources")
DEPENDENCY = "@loader_path/../Frameworks/libHAORingSync.dylib"


GFX9_TAIL = r'''
// HAO 26B131 Radeon VII trial. The X299 onequeue hook remains disabled.
// Only WindowServer's GFX9 render/commit path uses dual-ring synchronization.
static id hao_ring_enc(id cb, SEL cmd, id desc) {
    if (!getenv_ringsync_off()) ring_sync(cb, desc);
    return real_enc(cb, cmd, desc);
}
static void hao_ring_commit(id cb, SEL cmd) {
    ring_committed(cb);
    real_commit(cb, cmd);
}
static BOOL hao_ring_submit(id cb, SEL cmd) {
    ring_committed(cb);
    return real_submit(cb, cmd);
}
static void hao_ring_commit_deadline(id cb, SEL cmd, uint64_t deadline) {
    ring_committed(cb);
    real_commit_dl(cb, cmd, deadline);
}
static BOOL hao_ring_submit_deadline(id cb, SEL cmd, uint64_t deadline) {
    ring_committed(cb);
    return real_submit_dl(cb, cmd, deadline);
}
static void hao_ring_commit_hold(id cb, SEL cmd) {
    ring_committed(cb);
    real_commit_hold(cb, cmd);
}
static volatile int hao_ring_installed;
static int hao_ring_install(void) {
    Class cb = objc_lookUpClass("GFX9_MtlCmdBuffer");
    if (!cb || !class_getInstanceMethod(cb, @selector(renderCommandEncoderWithDescriptor:)) ||
        !class_getInstanceMethod(cb, @selector(commit))) return 0;
    if (!__sync_bool_compare_and_swap(&hao_ring_installed, 0, 1)) return 1;
    real_enc = swap_imp(cb, @selector(renderCommandEncoderWithDescriptor:), hao_ring_enc);
    real_commit = swap_imp(cb, @selector(commit), hao_ring_commit);
    if (class_getInstanceMethod(cb, @selector(commitAndWaitUntilSubmitted)))
        real_submit = swap_imp(cb, @selector(commitAndWaitUntilSubmitted), hao_ring_submit);
    if (class_getInstanceMethod(cb, NSSelectorFromString(@"commitWithDeadline:")))
        real_commit_dl = swap_imp(cb, NSSelectorFromString(@"commitWithDeadline:"), hao_ring_commit_deadline);
    if (class_getInstanceMethod(cb, NSSelectorFromString(@"commitAndWaitUntilSubmittedWithDeadline:")))
        real_submit_dl = swap_imp(cb, NSSelectorFromString(@"commitAndWaitUntilSubmittedWithDeadline:"), hao_ring_submit_deadline);
    if (class_getInstanceMethod(cb, NSSelectorFromString(@"commitAndHold")))
        real_commit_hold = swap_imp(cb, NSSelectorFromString(@"commitAndHold"), hao_ring_commit_hold);
    os_log(OS_LOG_DEFAULT, "hao-ringsync: scoped GFX9 WindowServer hooks installed (encoder %d commit %d)",
           real_enc != NULL, real_commit != NULL);
    return 1;
}
static void *hao_ring_wait(void *unused) {
    (void)unused;
    for (unsigned i = 0; i < 4000; i++) {
        if (hao_ring_install()) return NULL;
        usleep(15000);
    }
    os_log_error(OS_LOG_DEFAULT, "hao-ringsync: GFX9 class not ready; trial inactive");
    return NULL;
}
__attribute__((constructor)) static void hao_ring_init(void) {
    const char *process = getprogname();
    if (!process || strcmp(process, "WindowServer") || getenv("HAO_RINGSYNC_OFF")) return;
    g_is_ws_proc = 1;
    setenv("AMD_RINGSYNC", "CoreDisplay Scanout", 0);
    if (hao_ring_install()) return;
    pthread_t thread;
    if (!pthread_create(&thread, NULL, hao_ring_wait, NULL)) pthread_detach(thread);
}
'''


def checked_input(bundle: Path, x299: Path) -> dict[str, str]:
    if bundle.name != BUNDLE.name or not bundle.is_dir():
        raise ValueError(f"input must be {BUNDLE.name}")
    if any(path.is_symlink() for path in bundle.rglob("*")):
        raise ValueError("input MTL bundle contains a symlink")
    stock = json.loads((x299 / "evidence/vega20-overlay-sha256.json").read_text())["files"]
    physical = json.loads((x299 / "evidence/radeon-mpsgraph-26B131.json").read_text())
    if physical["target_build"] != "26B131":
        raise ValueError("X299 physical MPSGraph reference differs")
    prefix = BUNDLE.name + "/"
    wanted = {name[len(prefix):]: digest for name, digest in stock.items()
              if name.startswith(prefix)}
    wanted.update(physical["payload_sha256"])
    found = {str(path.relative_to(bundle)): common.sha(path)
             for path in bundle.rglob("*") if path.is_file()}
    if found != wanted:
        different = sorted(name for name in found.keys() | wanted.keys()
                           if found.get(name) != wanted.get(name))
        raise ValueError(f"input differs from physically tested Radeon VII MPSGraph bundle: {different}")
    common.run("/usr/bin/codesign", "--verify", "--deep", "--strict", bundle)
    return found


def build(args: argparse.Namespace) -> dict:
    if args.out.exists() or args.out.is_symlink():
        raise ValueError("output must be a new local directory")
    kit = args.kit.resolve()
    bundle = args.bundle.resolve()
    editor = args.hao / "patches/metalold-selectors/src/add_weak_dylib.py"
    common.check_kit(kit)
    if common.sha(editor) != common.EDITOR_SHA:
        raise ValueError("pinned HAO load-command editor differs")
    input_hashes = checked_input(bundle, args.x299.resolve())
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="radeonvii-ringsync-", dir=args.out.parent) as temp:
        stage = Path(temp) / "candidate"
        local_source = stage / "source"
        local_source.mkdir(parents=True)
        original = (kit / "Sources/amd_onequeue.m").read_text()
        marker = "__attribute__((constructor)) static void amd_onequeue_init(void) {"
        if original.count(marker) != 1:
            raise ValueError("unexpected upstream constructor layout")
        source = local_source / "amd_onequeue_hao_gfx9_ringsync.m"
        source.write_text(original[:original.index(marker)] + GFX9_TAIL)
        for name in ("rs_copy_metallib.h", "mpsgraph_fix.h"):
            shutil.copyfile(kit / "Sources" / name, local_source / name)
        shutil.copyfile(kit / "Upstream/LICENSE", local_source / "LIBERATOR-LICENSE")
        shutil.copyfile(kit / "Upstream/NOTICE.md", local_source / "LIBERATOR-NOTICE.md")
        output_bundle = stage / "complete-bundle" / BUNDLE
        for relative in input_hashes:
            src = bundle / relative
            dst = output_bundle / relative
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
            dst.chmod(0o755 if relative == str(DRIVER) or relative.endswith(".dylib") else 0o644)
        helper = output_bundle / HELPER
        common.run(args.clang, "-arch", "x86_64", "-isysroot", args.sdk,
                   "-mmacosx-version-min=26.0", "-O2", "-fno-objc-arc", "-fblocks", "-dynamiclib",
                   "-Werror=implicit-function-declaration", "-Wl,-install_name," + DEPENDENCY,
                   "-I", local_source, "-framework", "Foundation", "-framework", "Metal",
                   "-framework", "IOSurface", "-framework", "CoreFoundation", source, "-o", helper)
        common.run("/usr/bin/lipo", helper, "-verify_arch", "x86_64")
        driver = output_bundle / DRIVER
        patched = stage / "driver-linked.tmp"
        common.run(sys.executable, "-I", editor, driver, patched, DEPENDENCY)
        patched.replace(driver)
        driver.chmod(0o755)
        for path in (helper, driver, output_bundle):
            common.run("/usr/bin/codesign", "--force", "--sign", "-", "--timestamp=none", path)
        common.run("/usr/bin/codesign", "--verify", "--deep", "--strict", output_bundle)
        loaded = common.run("/usr/bin/otool", "-L", driver)
        if DEPENDENCY not in loaded or "libHAOMPSGraphHeap.dylib" not in loaded:
            raise ValueError("new driver lost a required helper dependency")
        files = {}
        for rel, mode in ((DRIVER, "0755"), (HELPER, "0755"), (SIGNATURE, "0644")):
            src = output_bundle / rel
            dst = stage / "overlay/files" / BUNDLE / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
            dst.chmod(int(mode, 8))
            files[str(BUNDLE / rel)] = {"mode": mode, "owner": "root:wheel",
                                      "flags": ["restricted"], "sha256": common.sha(dst)}
        overlay = stage / "overlay"
        (overlay / "manifest.json").write_text(json.dumps({
            "format": 1, "pack": "radeonvii-ringsync-26b131-trial",
            "phase": "installer", "files": files}, indent=2, sort_keys=True) + "\n")
        output_hashes = {str(path.relative_to(output_bundle)): common.sha(path)
                         for path in output_bundle.rglob("*") if path.is_file()}
        unchanged = set(input_hashes) - {str(DRIVER), str(SIGNATURE)}
        if any(output_hashes[name] != input_hashes[name] for name in unchanged):
            raise ValueError("MPSGraph input file unexpectedly changed")
        sdk_version = plistlib.loads((args.sdk / "SDKSettings.plist").read_bytes())["Version"]
        record = {"status": "offline only; Radeon VII physical flicker test pending",
                  "target_build": "26B131", "pci_id": "1002:66af",
                  "toolchain": {"clang_version": common.run(args.clang, "--version").splitlines()[0],
                                "sdk_version": sdk_version,
                                "hao_editor_sha256": common.EDITOR_SHA},
                  "kit_source_sha256": common.SOURCE_HASHES,
                  "derived_source_sha256": common.sha(source),
                  "input_hashes": input_hashes, "output_hashes": output_hashes,
                  "overlay_manifest_sha256": common.sha(overlay / "manifest.json"),
                  "active_hooks": "WindowServer GFX9 render encoder and command buffer commit; dual CoreDisplay rings; no queue hook",
                  "license": "Derived local source and helper retain the upstream PolyForm Noncommercial license"}
        (stage / "source-record.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
        stage.rename(args.out)
    return record


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("kit", "bundle", "hao", "clang", "sdk", "x299", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(build(args), indent=2, sort_keys=True))
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"FAIL: {error}\n")
