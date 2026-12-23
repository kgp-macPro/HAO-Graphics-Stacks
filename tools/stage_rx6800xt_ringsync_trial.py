#!/usr/bin/env python3
"""Build a local RX 6800/6900 XT ring-sync overlay on the tested HAO MPSGraph bundle.

The upstream Liberator Community Kit source is an explicit input and retains
its own PolyForm Noncommercial license. Derived source and Apple binaries stay
in the local output. This tool never patches an installed volume or snapshot.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import plistlib
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
BUNDLE = Path("System/Library/Extensions/AMDRadeonX6000MTLDriver.bundle")
DRIVER = Path("Contents/MacOS/AMDRadeonX6000MTLDriver")
HELPER = Path("Contents/Frameworks/libHAORingSync.dylib")
SIGNATURE = Path("Contents/_CodeSignature/CodeResources")
DEPENDENCY = "@loader_path/../Frameworks/libHAORingSync.dylib"
SOURCE_HASHES = {
    "Sources/amd_onequeue.m": "aae4e7b96446654cc0de7484314256d77dc23b6b8c1bafde7bfd1bc16d46e9d0",
    "Sources/rs_copy_metallib.h": "f16072ed0b5e514152f57c61828914af06eb3efcc493e6b54b1ad14272284285",
    "Sources/mpsgraph_fix.h": "aae4d3030f0d2aaab0759bf75ab9b5e2376bc2da394b2ba60661b975859c3172",
    "Upstream/LICENSE": "1b5c7a92697863d38fd2779af76732acfb8f521b758781eab057ad966701b0b7",
    "Upstream/NOTICE.md": "306ca7fe1b2547ce402347f2a73103037213c4b4dddc944e816a2c915e3e20f3",
}
EDITOR_SHA = "dd9d2f11bcd449f855adebdd12afdf21418c78a59095e011a96e2deeff9a40ac"
BASE_DRIVER_SHA = "9f791003efaeacac97f621f43d151f062f25493f659e225ac7f930d34695a64b"


def sha(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def run(*argv: object) -> str:
    result = subprocess.run([str(x) for x in argv], capture_output=True, text=True)
    if result.returncode:
        raise ValueError(f"{argv[0]} failed: {(result.stderr or result.stdout)[-2000:]}")
    return result.stdout


def check_kit(kit: Path) -> None:
    for relative, expected in SOURCE_HASHES.items():
        path = kit / relative
        if not path.is_file() or path.is_symlink() or sha(path) != expected:
            raise ValueError(f"Community Kit source differs: {relative}")


def checked_bundle(bundle: Path) -> tuple[dict, dict]:
    if bundle.name != BUNDLE.name or not bundle.is_dir():
        raise ValueError("input must be the shared Navi 21 MPSGraph MTL bundle")
    if any(path.is_symlink() for path in bundle.rglob("*")):
        raise ValueError("input MTL bundle contains a symlink")
    expected = json.loads((ROOT / "evidence/navi21-shared-mpsgraph-physical-20261220.json").read_text())
    if expected["os_build"] != "26B131" or expected["pci_id"].lower() != "1002:73bf":
        raise ValueError("physical MPSGraph reference differs")
    wanted = {str(Path(name).relative_to(BUNDLE)): digest
              for name, digest in expected["output_sha256"].items()}
    found = {str(path.relative_to(bundle)): sha(path)
             for path in bundle.rglob("*") if path.is_file()}
    if found != wanted or found[str(DRIVER)] != BASE_DRIVER_SHA:
        differing = sorted(k for k in found.keys() | wanted.keys() if found.get(k) != wanted.get(k))
        raise ValueError(f"input differs from physically tested 11-file MPSGraph bundle: {differing}")
    run("/usr/bin/codesign", "--verify", "--deep", "--strict", bundle)
    return expected, found


SCOPED_TAIL = r'''
// HAO 26B131 RX 6800 XT trial: only WindowServer's GFX10 queue and
// render/commit path is active. The other upstream v14 features above are
// compiled for source traceability but never installed by this constructor.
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
    Class dev = objc_lookUpClass("GFX10_MtlDevice");
    Class cb = objc_lookUpClass("GFX10_MtlCmdBuffer");
    if (!dev || !cb) return 0;
    if (!class_getInstanceMethod(dev, @selector(newCommandQueue)) ||
        !class_getInstanceMethod(cb, @selector(renderCommandEncoderWithDescriptor:)) ||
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
    real_plain = swap_imp(dev, @selector(newCommandQueue), fake_plain);
    if (class_getInstanceMethod(dev, @selector(newCommandQueueWithMaxCommandBufferCount:)))
        real_count = swap_imp(dev, @selector(newCommandQueueWithMaxCommandBufferCount:), fake_count);
    if (class_getInstanceMethod(dev, NSSelectorFromString(@"newCommandQueueWithDescriptor:")))
        real_desc = swap_imp(dev, NSSelectorFromString(@"newCommandQueueWithDescriptor:"), fake_desc);
    os_log(OS_LOG_DEFAULT, "hao-ringsync: scoped GFX10 WindowServer hooks installed (encoder %d commit %d queue %d)",
           real_enc != NULL, real_commit != NULL, real_plain != NULL);
    return 1;
}
static void *hao_ring_wait(void *unused) {
    (void)unused;
    for (unsigned i = 0; i < 4000; i++) {
        if (hao_ring_install()) return NULL;
        usleep(15000);
    }
    os_log_error(OS_LOG_DEFAULT, "hao-ringsync: GFX10 classes not ready; trial inactive");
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


def scoped_source(kit: Path, source: Path, model: str) -> None:
    original = (kit / "Sources/amd_onequeue.m").read_text()
    marker = "__attribute__((constructor)) static void amd_onequeue_init(void) {"
    if original.count(marker) != 1 or original.count('objc_getClass("GFX10_MtlCmdBuffer")') < 1:
        raise ValueError("unexpected upstream hook layout")
    tail = SCOPED_TAIL.replace("RX 6800 XT trial", f"{model} trial")
    source.write_text(original[:original.index(marker)] + tail)


def build(args: argparse.Namespace) -> dict:
    if args.out.exists() or args.out.is_symlink():
        raise ValueError("output must be a new local directory")
    model = "RX 6900 XT" if args.model == "rx6900xt" else "RX 6800 XT"
    kit = args.kit.resolve()
    bundle = args.bundle.resolve()
    editor = args.hao / "patches/metalold-selectors/src/add_weak_dylib.py"
    check_kit(kit)
    if sha(editor) != EDITOR_SHA:
        raise ValueError("pinned HAO load-command editor differs")
    _, input_hashes = checked_bundle(bundle)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=f"{args.model}-ringsync-", dir=args.out.parent) as temp:
        stage = Path(temp) / "candidate"
        local_source = stage / "source"
        local_source.mkdir(parents=True)
        scoped_source(kit, local_source / "amd_onequeue_hao_ringsync.m", model)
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
        new_helper = output_bundle / HELPER
        run(args.clang, "-arch", "x86_64", "-isysroot", args.sdk,
            "-mmacosx-version-min=26.0", "-O2", "-fno-objc-arc", "-fblocks", "-dynamiclib",
            "-Werror=implicit-function-declaration", "-Wl,-install_name," + DEPENDENCY,
            "-I", local_source, "-framework", "Foundation", "-framework", "Metal",
            "-framework", "IOSurface", "-framework", "CoreFoundation",
            local_source / "amd_onequeue_hao_ringsync.m", "-o", new_helper)
        run("/usr/bin/lipo", new_helper, "-verify_arch", "x86_64")
        driver = output_bundle / DRIVER
        patched = stage / "driver-linked.tmp"
        run(sys.executable, "-I", editor, driver, patched, DEPENDENCY)
        patched.replace(driver)
        driver.chmod(0o755)
        for path in (new_helper, driver, output_bundle):
            run("/usr/bin/codesign", "--force", "--sign", "-", "--timestamp=none", path)
        run("/usr/bin/codesign", "--verify", "--deep", "--strict", output_bundle)
        loaded = run("/usr/bin/otool", "-L", driver)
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
                                       "flags": ["restricted"], "sha256": sha(dst)}
        overlay = stage / "overlay"
        (overlay / "manifest.json").write_text(json.dumps({
            "format": 1, "pack": f"{args.model}-ringsync-26b131-trial",
            "phase": "installer", "files": files}, indent=2, sort_keys=True) + "\n")
        output_hashes = {str(path.relative_to(output_bundle)): sha(path)
                         for path in output_bundle.rglob("*") if path.is_file()}
        unchanged = set(input_hashes) - {str(DRIVER), str(SIGNATURE)}
        if any(output_hashes[name] != input_hashes[name] for name in unchanged):
            raise ValueError("MPSGraph input file unexpectedly changed")
        sdk_version = plistlib.loads((args.sdk / "SDKSettings.plist").read_bytes())["Version"]
        record = {"status": f"offline only; {model} physical flicker test pending",
                  "target_build": "26B131", "pci_id": "1002:73bf", "gpu_model": model,
                  "toolchain": {"clang_version": run(args.clang, "--version").splitlines()[0],
                                "sdk_version": sdk_version, "hao_editor_sha256": EDITOR_SHA},
                  "kit_source_sha256": SOURCE_HASHES, "derived_source_sha256": sha(local_source / "amd_onequeue_hao_ringsync.m"),
                  "input_hashes": input_hashes, "output_hashes": output_hashes,
                  "overlay_manifest_sha256": sha(overlay / "manifest.json"),
                  "active_hooks": "WindowServer GFX10 queue, render encoder, command buffer commit; dual CoreDisplay rings",
                  "license": "Derived local source and helper retain the upstream PolyForm Noncommercial license"}
        (stage / "source-record.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
        stage.rename(args.out)
    return record


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("kit", "bundle", "hao", "clang", "sdk", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--model", choices=("rx6800xt", "rx6900xt"), default="rx6800xt",
                        help="target model label; both use the same exact 11-file input and GFX10 hooks")
    args = parser.parse_args()
    try:
        print(json.dumps(build(args), indent=2, sort_keys=True))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"FAIL: {error}\n")
