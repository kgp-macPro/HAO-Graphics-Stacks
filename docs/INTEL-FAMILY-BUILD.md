# Intel family source builds for Golden Gate 26B131

**Existing HD 630 or HD 5500 HAO installation:** use the
[existing-installation continuation](INTEL-EXISTING-HAO.md) before following
the offline build below. A fresh graphics artifact does not mean a clean
OS installation. Preserve a matching accelerated GPU base; install only
the final combined userspace overlay after reviewing the actual baseline.

**Iris Xe update:** a separate [8086:9a49 kernel and graphics test candidate](IRIS-XE-9A49-BUILD.md)
now exists, including scoped RenderBox and final Full-Sync. Its offline builds
and exact-UUID KC link pass; physical Xe tests remain open. This page's six
Apple/OCLP donor profiles and their reference hashes remain unchanged.

**Additional Xe-LP candidates:** the separate [GG2 build/assembly and native
snapshot guide](XE-LP-FAMILY-BUILD.md) covers Tiger Lake `8086:9a40` / `9a59`
and UHD 770 `8086:4680` / `a780`, with scoped RenderBox and final Full-Sync.
All four have matching offline builds and exact-UUID collection links;
physical GPU/board tests remain pending.


**Build reproducibility:** use the [explicit Xcode selection, stock-role
permission checks and Kaby recovery/resume guide](INTEL-BUILD-REPRODUCIBILITY.md)
when a reference hash differs. The reference hashes remain unchanged.
The reported 18-path signing-reservation variant, including scoped RenderBox,
was reproduced and recovered locally. Mike's Tahoe `25G5511c` completion
report now confirms recovery, the role and final Full-Sync with unchanged
reference hashes. That completion record remains offline-only; the
[later ZBook status](ZBOOK-UHD630-BUILD.md) reports a repaired desktop boot
with graphics artifacts still under investigation. [Offline completion record](../evidence/zbook-tahoe-host-completion-20261227.json).

The [public ZBook continuation](ZBOOK-UHD630-BUILD.md) contains both source
helpers, role registration and the final five-file scoped RenderBox/Full-Sync
native snapshot procedure. It retains the existing ZBook EFI and derives
from the reviewed original X299 image recipe. The new image/KC compatibility
and physical boot remain open. It does not supply an EFI for other Intel boards.

**December 24 full synchronization update:** after the GPU/RenderBox base
described here, use the [current full-sync build and native snapshot guide](CHRISTMAS-METAL-SYNC.md)
for the complete WindowServer queue, SDR/HDR ring, commit-time Managed sync
and completed-wait candidate. All 13 outputs were independently rebuilt.
Radeon VII has the verified installed-output result. Dogansan reports
[flicker-free SDR on Z790/RX 6800 XT](DECEMBER-24-RX6800XT-SDR.md), with supplied 12/12 hashes
matching the reference; HDR cursor artifacts remain open. Galisrule reports
[flicker-free SDR on Z370/RX 6900 XT](RX6900XT-FULL-SYNC-RESULT.md), with Metal/OpenCL passed,
HDR untested and desktop sluggishness still open. His native/signature and
12/12 output checks are supplied tester output; the manifest/helper hashes
match, while a complete new installed Metal hash list remains pending.
The other ten outputs await their own full-sync hardware tests.

This is the **offline build route**. It assembles graphics payloads and signed
RenderBox snapshot overlays from source on an Intel X299. Hardware acceptance
is still pending; the output is a source candidate for a board-specific HAO
image, not a complete macOS image or a universal EFI.
The build pins [lythka's HAO HD 4000 profile and Metal repair source](https://github.com/lythka/hao/tree/b3367205d7244fb4289a186cb487fea3f3a40235)
and the specified Dortania/OCLP donor selections. StefanAlMare's
[MacBookPro9,1 Golden Gate work](https://github.com/StefanAlMare/GoldenGate-HAO)
provides an independent desktop and hardware reference, while his earlier
Finder/Dock/Foundation/APFS adaptations are credited in the separate
[X299 provenance](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/PROVENANCE.md).
No Stefan GPU binary is a build input to these Intel family packages.
The [cross-family parity and installation matrix](STACK-PARITY-26B131.md)
records the current shared baseline. The [six Intel HD/UHD/Iris ring-sync
and RenderBox builds](RINGSYNC-FAMILY-BUILD.md) are now reproducible offline;
they are separately staged userspace overlays, not physical Intel results.

## Families and device profiles

There are five additional driver families beyond the existing HD 4000 work,
so **six Apple/OCLP donor families in this builder**. The separate Iris Xe9a49
port uses its dedicated guide above. Shared tools avoid maintaining a
separate source tree for every retail GPU name.

| Driver family | Models covered by the source profile | Driver / framebuffer |
| --- | --- | --- |
| Ivy Bridge | HD 4000 | HD4000 / Capri |
| Haswell | HD 4200, 4400, 4600, 5000; Iris 5100; Iris Pro 5200 | HD5000 / Azul |
| Broadwell | HD 5300, 5500, 5600, 6000; Iris 6100; Iris Pro 6200 | BDW / BDW |
| Skylake | HD 515, 520, 530; Iris 540, 550; Iris Pro 580 | SKL / SKL |
| Kaby / Coffee / Comet | HD 615, 620, 630; Iris Plus 640, 645, 650, 655; UHD 617, 620, 630 | KBL accelerator, KBL or CFL framebuffer |
| Ice Lake | Iris Plus G4 and G7 (`8a5a`, `8a5c`, `8a51`, `8a52`, `8a53`) | ICL accelerator / ICL LP framebuffer |

Family build and test guides: [Ivy Bridge](intel/IVY-BRIDGE.md),
[Haswell](intel/HASWELL.md), [Broadwell](intel/BROADWELL.md),
[Skylake](intel/SKYLAKE.md),
[Kaby/Coffee/Comet Lake](intel/KABY-COFFEE-COMET.md), and
[Ice Lake](intel/ICE-LAKE.md). The
[boot readiness record](INTEL-BOOT-READINESS.md) separates offline metadata,
target EFI review, BootKC linking and physical boot. All six GPU payloads
now also have independently matched [offline HAO extensions roles](OFFLINE-EXTENSIONS-ROLES.md);
their scoped RenderBox overlays remain separate.

These are **build profiles**, not claims of successful Golden Gate operation
on every listed device. The [machine-readable family map](../tools/intel_gpu_families.json)
records the boundaries. HD 510, HD 610, UHD 610 and other unsupported GT1
variants have no supported profile or RenderBox activation entry. Ice Lake
G1/GT1 (`8a5b`, `8a5d`, `8a70`, `8a71`) is likewise excluded. UHD 770
`4680`/`a780` use the separate [offline-verified GG2 source route](XE-LP-FAMILY-BUILD.md).
Core Ultra exact `8086:7d67` now has a separate
[WTLIntelGfx/XeGfx source build](CORE-ULTRA-200S-7D67-BUILD.md), with Scoped
RenderBox and Full-Sync, exact 26B131 binding and all hardware tests OPEN. It is
not another donor-copy profile or a family-wide 200S/200S Plus result.

PCI IDs, connector maps, `AAPL,ig-platform-id`, memory reservation, laptop
panels, sleep and any existing device-ID mapping remain target specific.
HD 4400 needs its established supported device mapping; UHD 620 must be
identified by its actual CPU generation and PCI ID. Skylake-to-Kaby spoofing
is an existing alternative, but the new native SKL build avoids making it the
only route, especially for Iris Pro 580. See [Dortania's Intel guide](https://dortania.github.io/GPU-Buyers-Guide/modern-gpus/intel-gpu)
and the [pinned OCLP graphics selections](https://github.com/dortania/OpenCore-Legacy-Patcher/tree/fd83bda09bdebc6d128287f5c599b5e0d679b8de/opencore_legacy_patcher/sys_patch/patchsets/hardware/graphics).

## What the build composes

The Ivy Bridge and Haswell variants use the ordered OCLP 3802 compiler layer,
their own graphics drivers, HAO's guarded runtime/compiler repair, selector,
framebuffer, argument-buffer and plane adapters, the complete 11-library
Golden Gate shader repair, repaired hello shaders and the shared compiler
service adapter. Haswell's iCBE re-export points to its **own HD5000 bundle**.
The Live Text runtime with its HD-4000-specific GPU policy is attached only
to the Ivy Bridge payload.

Broadwell and Skylake keep their own OCLP driver selections. They do not
receive the Ivy Bridge runtime, iCBE or driver adapters. Kaby/Coffee/Comet
uses the reconstructed and signed `25G342` Kaby Metal/OpenGL programs and
six userspace bundles. The accelerator and both framebuffer kernel programs
are explicitly copied from the matching KDK, rather than leaving only their
extension metadata in the output. Ice Lake uses the matching `25G342` ICL
accelerator/framebuffer pair, extracted Metal/OpenGL programs and stock
userspace. Its five G4/G7 PCI IDs are checked against both kext personalities.

Each family receives a separately compiled, PCI-gated scoped RenderBox
helper and a native-cache RenderBox executable. The final framework uses the
**26B131 repaired shader library with all 109 original function entries in
order**. OCLP's older RenderBox shader has 82 entries and is superseded here.
This preserves the full build-matched entry set; it does not establish that
the Broadwell, Skylake or later compiler renders it correctly. That is a
required target test.

The assembler signs contained Mach-O programs and complete code objects,
checks signatures, checks load paths, and emits both the GPU payload and a
four-file RenderBox overlay. Framework resource-only merge roots retain their
HAO/OCLP merge semantics: they are applied to the matching HAO baseline,
whose cache supplies the native framework programs. They are not standalone
framework replacements. Kernel dependencies and PCI personalities are
recorded in each manifest; final BootKC symbol resolution, platform acceptance
and attachment remain untested. The current HAO boot route depends on relaxed
platform signing and integrity for modified components, so it cannot satisfy
the requirement to keep those checks effective. See the
[boot readiness record](INTEL-BOOT-READINESS.md). Optional harvested shader/icon
caches are not required as private build inputs; a cold first boot must
generate its own target caches.

## Rebuild on Intel, without an M1

Use Python 3.12 or later and the pinned HAO source commit
`b3367205d7244fb4289a186cb487fea3f3a40235`. Use the current HAO-X299 RenderBox
source accepted by the helper builder's source hashes. The local successful
route uses the macOS 26.5 SDK and Apple Metal tools `32023.883` from a
read-only cached Apple MetalToolchainCryptex asset. The
[Metal tool shim](../tools/metal-asset-shim/xcrun) redirects only Metal tools;
other developer tools continue through the selected Xcode.

Prepare a local JSON file containing these input paths:

```json
{
  "hao": "/path/to/pinned-hao-source",
  "x299": "/path/to/HAO-X299",
  "psp": "/path/to/Universal-Binaries.dmg",
  "psp_root": "/path/to/read-only-mounted-Universal-Binaries",
  "clang": "/Applications/Xcode.app/Contents/Developer/Toolchains/XcodeDefault.xctoolchain/usr/bin/clang",
  "sdk": "/path/to/MacOSX26.5.sdk",
  "system": "/path/to/26B131-System-root",
  "stock_role": "/path/to/25G342-HAO-extensions-role",
  "kdk": "/path/to/KDK_26.7.3_25G342.kdk",
  "donor_cache": "/path/to/25G342/os-cache/dyld_shared_cache_x86_64h",
  "native_cache": "/path/to/26B131/native-cache-directory"
}
```

The controller requires the explicit Xcode `clang` path and checks clang
`21.0.0 (clang-2100.1.1.101)` with SDK `26.5`. Its child processes select
that developer directory without changing global Xcode settings. It records
the actual toolchain in `toolchain.json` and uses subprocess umask `0022`.

The `25G342` cache directory must also hold its `.map` and
`SystemVersion.plist`, as required by the preflight. Use the unmodified stock
extensions role from the HAO assembly inputs. Its pinned staging hash
includes permissions; follow the [stock-role check](INTEL-BUILD-REPRODUCIBILITY.md#check-or-correct-a-stock-role)
if a fresh producer stages its regular files differently. The pinned PSP archive is
SHA-256 `1c290781bc726759ff37a110ffcb7182a6c6fd3d8ebce112d134d482c8de52a3`;
its publicly documented mounting password is `password`. Mount all donor
images read-only. No private binary from an Intel tester is required.

From the graphics repository, with the mounted toolchain and a writable
module cache selected:

```sh
export HAO_METAL_BIN=/path/to/Metal.xctoolchain/usr/bin
export HAO_METAL_MODULE_CACHE=/private/tmp/hao-intel-module-cache
export PATH="$PWD/tools/metal-asset-shim:$PATH"
python3.12 tools/rebuild_intel_families.py \
  --inputs /path/to/intel-inputs.json \
  --output /path/to/new-intel-build
```

The [build controller](../tools/rebuild_intel_families.py) rebuilds OCLP
selections, runtimes, adapters, shader libraries, hello, the compiler service,
Kaby and Ice Lake cache extractions, all RenderBox variants and target probes. It executes
no GPU workload and edits no installed volume, snapshot, EFI or input source.
An optional `--verified-libraries` accepts a previously built 11-library
artifact after checking its complete checksum set; omitting it rebuilds the
libraries from source.

Outputs are `candidates/<family>/payload/gpu`, a separate
`renderbox-overlay`, per-family `manifest.json` and `inputs.lock.json`, and
`family-locks.json` for the whole run. The manifests include bytes, modes and
symlinks. Each candidate also emits `gpu_payload.row` with the actual HAO
`pipeline/lock.py` content hash for its whole payload. `components/` and `logs/` retain the build evidence. A failed stage
stops the controller; a new attempt uses a new output directory.

## Resolve the old hash references explicitly

The old HAO image rows identify previously stored artifacts. Our source build
uses the explicitly recorded local SDK and toolchain. Toolchain and producer
revisions can affect the bytes; without those original stored artifacts, a
file-by-file attribution of every old/new difference is unavailable. Their
references must not be silently changed or reported as matching. The 11/11
checksum check alone only shows internal artifact consistency.

[lock_intel_artifacts.py](../tools/lock_intel_artifacts.py) compares independent
rebuilds using the **actual pinned HAO row-hash rules**, including modes,
folder layout and exclusions. It first materializes hello in HAO's complete
`System/...` layout with `SOURCES`, `SHA256SUMS` and a build record, then
compares the two hello rows. It likewise compares both complete 11-library
folders and the three installable argument-buffer files.

The [reproduced row record](../tools/intel_reproduced_rows.json) now confirms
three out of three independent row rebuilds. It records both the older
reference and the independently reproduced new value, and the verifier emits
**separate local variant rows**. Reproducible new outputs do not become
byte-identical to an older compiler's output by renaming them.

The [independent build record](../tools/intel_build_reference.json) confirms
**6/6 identical GPU payloads and 6/6 identical RenderBox overlays** from two
builds in separate output folders, comparing every file, mode and symlink.
The original five-family controller was run twice; Ice Lake and the updated
Kaby variant were each assembled and compared from separately prepared
components. The expanded six-family controller has not yet been rerun from
start to finish because the read-only PSP mount was unavailable in this
session.
The full HAO row hashes are recorded alongside each family's overlay hash.
Kernel programs and their complete signatures are included. This establishes
repeatability of these source candidates on the X299; physical qualification
remains open for every new target variant.

## Target acceptance

After an authorized integration that keeps platform security checks effective,
record the actual GPU/PCI identity, driver attachment and installed hashes.
Run the supplied framebuffer and compute probes on that exact Metal device,
then OpenCL, video decode/encode, connectors, display hotplug and sleep/wake.
For Haswell/Iris Pro, confirm the intended GPU and eDRAM path. For RenderBox,
check widgets, dynamic icons, first-login UI, application windows and longer
uptime. A successful build or a result from another Intel/AMD device cannot
replace those checks.

## CPU validation on the X299

The HAO metallib CPU suite runs 164 tests (12 require additional inputs and
skip), the framebuffer lowerer suite passes 13 tests, and the Metal-fixes
suite runs 18 tests (one missing-store test skips). The original collective
host harness fails for `half2` because C passes it as an `i32` on macOS x86,
while handwritten vector IR uses a different call boundary. The local
[test adapter](../tools/test_intel_collectives.py) adapts only that CPU ABI
boundary (`half2` as `i32`, `half3`/`half4` as `double`). It preserves the GPU
IR bodies, sparse-mask/lane scenarios and all reference assertions.
The resulting test passes 1,282,528 collective comparisons; the suite also
reports 242,231,936 bit comparisons. This is a CPU semantics check, not an
Intel GPU execution result. The build controller includes these CPU gates.

## Kaby image integration after KDK

For the UHD 630 ZBook continuation, follow the [normal post-KDK/pre-KC
sequence and pre-transfer audit](GPU-ASSEMBLY-ORDER.md). The signed offline
role is retained unchanged; its complete GPU bundles must survive the final
KDK merge, and the Intel compiler/LLVM variant is finalized before collection
linking. Do not defer the first installed-file/signature check until boot.
This correction is scoped to the reviewed Kaby role, not an unverified claim
that every other Intel family needs the same plugin surgery.
