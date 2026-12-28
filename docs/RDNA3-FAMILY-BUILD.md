# Common RDNA3 build for Golden Gate 27.2.1 / 26B131

**Experimental source candidate: offline checked; every hardware test OPEN.**
One RX4Darwin-derived GEN=3 build combines Navi31/32/33 kernel and native Metal
paths, corrected Scoped RenderBox and Full-Sync. This is an accelerated
**inherited boot-display SDR trial**, not a claim of a fully working RX-7000
driver. No physical RDNA3 boot, GPU readback or transparent-UI result has been
obtained by this project.

[Model/status table](../stacks/RDNA3.md) · [Source tools and notices](../tools/rdna3/README.md)
· [Qualification evidence](../evidence/rdna3-family-26b131.json)

The reviewed local kernel links against native 26B131 with exact driver and Lilu
member UUIDs. The 95-entry local payload passes 13 Mach-O strict-signature checks
and three strict bundles. CPU/translation tests and that native link do not
establish hardware acceleration or prove that Scoped RenderBox/Full-Sync activate
on a physical card. A newly built binary needs its own native member check below.

## Candidate mappings

| Model to test | PCI ID | Revision | Discovered target required | GG hardware |
| --- | --- | --- | --- | --- |
| RX 7900 XTX | `1002:744c` | `c8` | Navi31 / gfx1100 / GC 11.0.0 | OPEN |
| RX 7900 XT | `1002:744c` | `cc` | Navi31 / gfx1100 / GC 11.0.0 | OPEN |
| RX 7800 XT | `1002:747e` | `c8` | Navi32 / gfx1101 / GC 11.0.3 | OPEN |
| RX 7700 XT | `1002:747e` | `ff` | Navi32 / gfx1101 / GC 11.0.3 | OPEN |
| RX 7600 XT | `1002:7480` | `c0` | Navi33 / gfx1102 / GC 11.0.2 | OPEN |
| RX 7650 GRE | `1002:7480` | `c2` | Navi33 / gfx1102 / GC 11.0.2 | OPEN |
| RX 7600 | `1002:7480` | `cf` | Navi33 / gfx1102 / GC 11.0.2 | OPEN |
| RX 7400 | `1002:7499` | `c0` | Navi33 / gfx1102 / GC 11.0.2 | OPEN |
| RX 7300 | `1002:7499` | `c1` | Navi33 / gfx1102 / GC 11.0.2 | OPEN |

These are the existing source PCI/revision mappings, not nine hardware reports.
Unknown, mobile, Pro and APU variants are excluded by the HAO guard. In
particular RX 7900 GRE / `744c:ce` is excluded; its alternate firmware route is
not qualified. A matching name/ID cannot replace GC discovery, firmware and boot
proofs. This candidate does not include a qualified RADV/Vulkan implementation.

Target: **27.2.1 / 26B131, native Darwin 27.2.0**. Later macOS builds require
separate kernel/provider and user-space review.

## What was implemented

The common base is [RX4Darwin v0.5.0](https://github.com/RX4Darwin/AMDRadeonRDNA4.kext/tree/46310422da175493ecb1198cc0410781b78334eb),
with [NullMoth v3.3's RDNA3 groundwork](https://github.com/nullmoth/nvidia-macos-driver/tree/8e5351e1367fa00663312415f3a371cf7aebfa05/package/rdna3).
The complete reviewed code delta is the [common source patch](../tools/rdna3/patches/0001-common-rdna3-26b131.patch);
[source identities](../tools/rdna3/source-identities.json) cover every changed/new
file. No separate Vermilion/RedNavi driver fork is installed by this route.

- GC11 draw initialization/lowering, runtime-discovered topology, native
  AddrLib layouts, GC11 queues, SDMA6/IH6 and DCN32/321 bindings connect to the
  actual kernel and native Metal consumers. Mode-change consumers and DMUB32
  adapters exist, but complete DML32/modeset/power equivalence is still open.
- Selected [RedNavi](https://github.com/Helemen7/RedNavi/tree/636ab7dfb266de46fe68107bf225f0190327c887)
  clear-state logic emits all 934 GC11 context registers; selected
  [Vermilion](https://github.com/leolivm/vermilion/tree/9f138ed265c7c6e2bee3f239e72534fa3d1e7482)
  address handling supplies canonical upper-half indirect-buffer addresses.
  Board-specific display captures are not treated as generic family support.
- The native PCI subclass matches the supplied provider's 314-slot table.
  The reviewed final kernel has 517 direct imports, no weak imports, and an
  exact native collection proof. The provider-generated IOAccelerator binding
  files were compared semantically with the retained native provider closure.
- Three real LLVM23 translators target gfx1100/1101/1102. The source patch
  retains per-target auxiliary code objects compiled from the original Metal
  source: six each, rather than the inherited GFX12 programs. Kernel and Metal
  choose the target from actual GC discovery. Source, compiler and output hashes
  are in the [shader record](../tools/rdna3/references/builtin-shader-tests.json).
- Explicit mode 2 requires successful **actual** compute readback, client VM,
  triangle readback, client graphics fences with observed writes and a live
  inherited GOP display. Usable runtime/DMA/GFX state, native family bindings,
  AGDC and the accelerator-enable function are also required before registering
  the accelerator and publishing `HAO,RDNA3MetalBackend` protocol 1/mask 15.
- Native Metal, Scoped RenderBox and Full-Sync consume that producer token with
  exact-build/class/PCI/revision guards. Full-Sync is an actual embedded strong
  carrier dependency. It chooses the qualifying device, installs outside its
  constructor, and rechecks queue factories. The adaptation retains the scoped
  status/widget/FileProvider policy, Managed range notifications, SDR/HDR-format
  ring-copy code and completed waiting. It avoids legacy AMD private-layout
  writes and protection-flag changes. Having HDR-format copy code does not
  establish working HDR output on this trial.

Mode `rdna3-bringup=1` remains the survey. Mode `rdna3-bringup=2` plus
`-rdna3-haogg` selects the experimental accelerated boot path; without explicit
opt-in it is inert. Sleep/shutdown/wedge transitions revoke readiness. Existing
process hooks are not uninstalled, and this is not GPU fault recovery.

## 1. Prepare fresh source and dependencies

Run all build steps as an ordinary user on Intel/x86_64. The tested host is
Golden Gate 26B131 with Xcode 26.5 / MacOSX26.5 SDK. Keep source and outputs
outside the graphics repository. The commands require new directory names.

```sh
RDNA3_WORK="$HOME/HAO-RDNA3-26B131-trial"
mkdir -p "$RDNA3_WORK/inputs"
git clone https://github.com/kgp-macPro/HAO-Graphics-Stacks.git "$RDNA3_WORK/graphics"
RDNA3_GFX="$RDNA3_WORK/graphics"
RDNA3_KIT="$RDNA3_GFX/tools/rdna3"
git clone --branch v0.5.0 --depth 1 \
  https://github.com/RX4Darwin/AMDRadeonRDNA4.kext.git "$RDNA3_WORK/source"
git -C "$RDNA3_WORK/source" checkout --detach 46310422da175493ecb1198cc0410781b78334eb
python3.12 -I -B "$RDNA3_KIT/prepare_source.py" --source "$RDNA3_WORK/source"
cd "$RDNA3_WORK/source"
git submodule update --init --depth 1 lib/Lilu lib/MacKernelSDK lib/Mesa
bash tools/build/fetch-linux.sh
bash tools/build/fetch-firmware.sh
python3.12 -I -B "$RDNA3_KIT/prepare_source.py" --source "$RDNA3_WORK/source" --check
```

The patched fetch scripts retain the parent's pinned Linux/firmware commits.
The builder checks Lilu `0515f40b…`, MacKernelSDK `05094e5e…`, Mesa `f5cb8ee0…`,
Linux `6addb4f3…` and linux-firmware `9ff0f3ab…` exactly. Do not initialize
unrelated recursive dependencies or execute an upstream installer.

## 2. Build the isolated AMDGPU compiler

LLVM is a substantial one-time source build. Existing **matching** private
LLVM23 builds may be supplied instead; no global compiler selection changes.
The source archive SHA-256 must be:
`ebe9be46fe8756d58c5b198ffad0fa2a766257add81a4dc52179bfacc7888ee6`.

```sh
RDNA3_DEVELOPER='/Applications/Xcode.app/Contents/Developer'
RDNA3_SDK="$RDNA3_DEVELOPER/Platforms/MacOSX.platform/Developer/SDKs/MacOSX26.5.sdk"
curl --fail --location \
  'https://github.com/llvm/llvm-project/releases/download/llvmorg-23.1.1/llvm-project-23.1.1.src.tar.xz' \
  --output "$RDNA3_WORK/inputs/llvm-project-23.1.1.src.tar.xz"
python3.12 -I -B "$RDNA3_KIT/bootstrap_llvm.py" \
  --archive "$RDNA3_WORK/inputs/llvm-project-23.1.1.src.tar.xz" \
  --developer "$RDNA3_DEVELOPER" --sdk "$RDNA3_SDK" \
  --output "$RDNA3_WORK/llvm" --jobs 8
```

The script creates a local build-tools virtual environment with CMake 4.2.1 and
Ninja 1.13.0 and builds only the required LLVM/Clang/LLD AMDGPU tools/libraries.

## 3. Supply the original UI and AIR inputs

Use the local **v20** directory from [proshkin2019's original post](https://github.com/nullmoth/liberator/issues/88#issuecomment-8030911703).
It must contain `Sources/amd_onequeue.m`, `Sources/rs_copy_metallib.h`,
`Upstream/LICENSE` and `Upstream/NOTICE.md`; all four digests are checked.
The complete upstream synchronization source and embedded copy shader remain
local under their original terms.

Obtain your native 26B131 **x86_64 cache directory with every subcache**, plus
the original RenderBox `Versions/A/Resources`. The cache/image/resource identities
are checked. These Apple inputs are not hosted by this repository.

```sh
git clone --no-checkout https://github.com/kgp-macPro/HAO-X299.git "$RDNA3_WORK/inputs/x299"
git -C "$RDNA3_WORK/inputs/x299" checkout --detach 35ead8ba7fe2f8b02a2eaa63fcb4c60d5bb36a32
git clone --no-checkout https://github.com/lythka/hao-patcher.git "$RDNA3_WORK/inputs/hao-patcher"
git -C "$RDNA3_WORK/inputs/hao-patcher" checkout --detach b3367205d7244fb4289a186cb487fea3f3a40235
curl --fail --location \
  'https://github.com/RX4Darwin/AMDRadeonRDNA4/releases/download/v0.6.0/AMDRadeonRDNA4-0.6.0-RELEASE.zip' \
  --output "$RDNA3_WORK/inputs/AMDRadeonRDNA4-0.6.0-RELEASE.zip"
RDNA3_V20='/path/to/Golden-Gate-RX6000-Graphics-Installer'
RDNA3_CACHE='/path/to/native-26B131/System/Library/dyld'
RDNA3_RESOURCES='/path/to/native-26B131/System/Library/PrivateFrameworks/RenderBox.framework/Versions/A/Resources'
```

The release ZIP SHA-256 is
`73c67b24c089d66a6fbcac9ab89b7b3080dd72cfdcefdd432ca132e540a01d97`.
Only its digest-pinned `rdna4.metallib`, `fsr3.metallib` AIR resources and
FidelityFX notice are reused here. **Its RDNA4 kext/driver is not installed or
substituted for the RDNA3 build.** Kernel, Metal/runtime, AddrLib and all three
translators are built from the reviewed source. The frozen auxiliary shader
arrays retain their independent original source/compiler proof. This hybrid
source/resource build is explicit; it is not a claim of rebuilding every input.

## 4. Build and verify all components

```sh
python3.12 -I -B "$RDNA3_KIT/build_candidate.py" \
  --source "$RDNA3_WORK/source" \
  --release "$RDNA3_WORK/inputs/AMDRadeonRDNA4-0.6.0-RELEASE.zip" \
  --llvm-source "$RDNA3_WORK/llvm/llvm-project-23.1.1.src" \
  --llvm-build "$RDNA3_WORK/llvm/build" \
  --developer "$RDNA3_DEVELOPER" --sdk "$RDNA3_SDK" \
  --gfx "$RDNA3_GFX" --x299 "$RDNA3_WORK/inputs/x299" \
  --hao "$RDNA3_WORK/inputs/hao-patcher" --kit "$RDNA3_V20" \
  --cache "$RDNA3_CACHE" --resources "$RDNA3_RESOURCES" \
  --output "$RDNA3_WORK/candidate"
python3.12 -I -B "$RDNA3_KIT/check_candidate.py" \
  --candidate "$RDNA3_WORK/candidate" \
  --report "$RDNA3_WORK/candidate/recheck.json"
```

The source must have no previous `Build` directory; previous outputs are
preserved. Logs, exact source pins, signatures, manifest and CPU-test results
are retained under `candidate`. Script helpers are copied with `ditto` to
preserve macOS signing metadata. No source or signature check is weakened.
Component licenses, the firmware license/WHENCE and targeted-port notices are
retained beside the payload under `candidate/notices`, with a hash manifest;
keep them with any experimental handoff. This does not alter signed binaries.
Build-path/toolchain/signing metadata can change generated hashes; the manifest
records actual output, and the native checker uses its actual UUIDs. Published
reference hashes are evidence of the original reviewed build, not a way to
declare a different binary already linked or hardware tested.

## 5. Link these exact binaries against the native kernel

Use your retained offline native-26B131 HAO provider root, not the live system.
It needs `System/Library/Kernels/kernel` with SHA-256
`3c9317518535791503970fbec322b9bba70e91f3a233536205ccd77b047ffc83`,
the matched 25G342 KDK/provider closure in `System/Library/Extensions` (System
KPI plug-ins, IOPCIFamily, IOAcceleratorFamily2, IOGraphicsFamily, IONDRVSupport,
IOSurface and AppleGraphicsDeviceControl), and matching local HAO `kmutil` plus
adjacent `kcbuilder.dylib`. These are outputs/inputs of your own offline HAO
assembly, not downloadable Apple assets from this source kit.

Use the unmodified Lilu 1.7.2 DEBUG ZIP with SHA-256
`e95df95d82e8b151047abf359ecd9c853755c59293e19dfcc3907da8fbd8cf89`.

```sh
python3.12 -I -B "$RDNA3_KIT/prepare_kc_proof.py" \
  --provider-root '/path/to/retained/native-26B131-provider-root' \
  --kc-tools '/path/to/retained/kmutil-and-kcbuilder-directory' \
  --candidate "$RDNA3_WORK/candidate" \
  --lilu '/path/to/Lilu-1.7.2-DEBUG.zip' \
  --output "$RDNA3_WORK/kc-link"
sudo python3.12 -I -B "$RDNA3_WORK/kc-link/CHECK-PRIVATE-KC.py"
cp "$RDNA3_WORK/kc-link/exact-kc-proof.json" "$RDNA3_WORK/candidate/kernel-link-proof.json"
python3.12 -I -B "$RDNA3_KIT/check_candidate.py" \
  --candidate "$RDNA3_WORK/candidate" --native-fixture "$RDNA3_WORK/kc-link" \
  --report "$RDNA3_WORK/candidate/native-link-recheck.json"
```

Root is used only for private-fixture ownership required by Apple's linker.
The checker verifies every pinned input and requires the actual RDNA3 and Lilu
fileset UUIDs, not just exit 0. No kext is loaded and no installed volume, EFI,
security setting, snapshot or boot selection is changed. Preserve failed fixtures.

## Stop before physical deployment

The staged output contains:

```text
payload/efi/OC/Kexts/AMDRadeonRDNA4.kext
payload/data/Library/GPUBundles/AMDRadeonRDNA4MTLDriver.bundle
payload/system/System/Library/PrivateFrameworks/RenderBox.framework
```

The upstream RDNA4 names are retained for ABI compatibility; this kext is built
with **GEN=3** and has the explicit RDNA3 guard. No LaunchDaemon, boot argument
or helper is automatically enabled by packaging. Do not run `rdna4-iop`, fan,
upstream package/EFI scripts, or copy this payload onto a working installation
as a substitute for a reviewed handoff.

A physical tester still needs a separate test installation, board-specific
EFI and kernel-collection/OpenCore binding, runtime/translator-service review,
matching Lilu before the plugin, existing HAO Darwin-27 Lilu allowance, and an
independent known-good boot fallback. The explicit mode-2 arguments describe
the implemented trial; they are not instructions to edit a working EFI now.

System snapshot `--deploy` / `--rollback` restores neither Data GPU bundles nor
EFI/runtime-service changes. Those require their own reversible transaction.
No such deployment is performed by these tools. Existing Radeon VII and other
published GPU reference hashes remain unchanged.

## Evidence, open work and credits

The [qualification record](../evidence/rdna3-family-26b131.json) separates real
build/signature/link checks, actual source exercised with CPU models, and
unperformed hardware tests. The original bundle-load probe inspected actual
classes/methods in a rejected process without creating an MTLDevice or opening
a GPU. Model fixtures supplying readiness are not evidence that a physical
kernel has produced it.

Complete DML32 bandwidth/watermark/TTU integration, arbitrary modes, additional
connectors, display power handling, HDR, media, sleep/wake, WMMA/Metal/MPSGraph/
OpenCL readbacks and performance on actual RDNA3 cards remain open. No upstream
Tahoe report or previous HAO Radeon result closes these tests.

Credit: **Sunneva N. Mariu/RX4Darwin; NullMoth's RDNA3 groundwork and RenderBox;
Helemen7/RedNavi; leolivm/Vermilion; AMD/Linux, Mesa/AddrLib and LLVM;
vit9696/Acidanthera Lilu/MacKernelSDK; lythka/HAO; proshkin2019/Full-Sync**.
KGP/Codex implemented this common HAO integration, guards, targeted ports,
builders and offline checks. [Exact notices and retained licenses](../tools/rdna3/NOTICE.md).
