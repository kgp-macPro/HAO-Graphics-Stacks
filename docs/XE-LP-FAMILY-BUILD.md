# Experimental Xe-LP GG2 family builds for Golden Gate 26B131

**Existing HAO installation:** see the [Intel route overview](INTEL-EXISTING-HAO.md#other-intel-families-and-separate-xe-ports).
If the exact GG2 candidate is already present, section 4's System/Data and
loaded-UUID checks establish the starting point before section 5's combined
UI overlay. Retain matching outputs and the owner-specific target. An
unrelated existing stack needs its own kernel/Data integration; do not use
the Kaby compiler repair or label this hardware `kaby` in another collector.

**Offline verified, not hardware-tested.** The four candidates below have
matching independent builds, CPU/source checks and exact-member offline
kernel links. Each target still needs its own board/image integration and
physical accelerated-boot, display and workload qualification. The original
[9a49 candidate](IRIS-XE-9A49-BUILD.md) and its references are unchanged.

All four final targets have two matching, strictly signed offline builds.
The [source-only validation record](../evidence/xe-lp-family-26b131.json) records
the exact candidate/role/overlay identities, 3,854 compared entries per
target, two 235-pass CPU suites, independent review and explicit omissions.
All four corrected private root link checks have now passed against the
native 26B131 kernel. Each saved collection contains the three exact
candidate Xe UUIDs; the collections and reports were parsed again read-only.
This establishes an offline link, not an accelerated boot or a final board image.

This separate source build targets macOS **27.2.1 / 26B131**, whose native
kernel is **Darwin 27.2.0**. Later macOS/Darwin builds are outside the
qualified contract. A Data-preserving update route is not supplied.

| `--family` | Required physical AND effective PCI | Pinned upstream backend |
| --- | --- | --- |
| `tigerlake-9a40` | `8086:9a40` | Tiger Lake / TGLGT2 / XeD |
| `tigerlake-9a59` | `8086:9a59` | Tiger Lake / TGLGT2 / XeD |
| `alderlake-4680` | `8086:4680` | Alder Lake-S / ADLSSmall / XeD |
| `raptorlake-a780` | `8086:a780` | Raptor Lake-S / ADLSSmall / XeD |

Z690/Z790 identifies a motherboard platform, not the installed GPU. The CPU
must actually expose the listed iGPU; an F/KF CPU without it is not a target.
EU counts, revision, firmware wiring and connector topology are detected or
validated by the upstream family paths, not inferred from a marketing name.
Do not spoof one GPU to another candidate ID. Other Tiger Lake IDs, other
UHD 770 IDs, mobile Display13, Arc and Core Ultra are outside this guide.

## Source and component boundaries

The source basis remains [WhateverXe 0.9.0, commit
6a928354](https://github.com/b00t0x/WhateverXe/tree/6a928354b034fa6f43eafba795d0293a6d8ea37c),
[WhateverXe Graphics 0.4.6](https://github.com/b00t0x/WhateverXe-Graphics/releases/tag/v0.4.6),
MacKernelSDK `3f750085caa17ec3a7880f11c11bf4f48cd6a164`, Lilu DEBUG 1.7.2
as a **build dependency**, HAO `b3367205d7244fb4289a186cb487fea3f3a40235`,
the stock `25G342` extensions role, and the original **26B131** x86_64 cache
and RenderBox resources. Xcode 26.5 / clang 21 / SDK 26.5 are the reproduced
toolchain; the selected Developer directory is process-local.

The [source patch](../tools/xe_family/whateverxe-0.9.0-goldengate-family.patch)
retains GG1's measured native pmap/protection-call contract and compiler/ABI
adapters. Its shared kernel guard explicitly admits unspoofed physical and
effective `9a49`, `9a40`, `9a59`, `4680` or `a780` only with HAO opt-in on the
recognized Golden Gate kernel. Per-target accelerator/framebuffer
personalities and **independent** RenderBox and WindowServer Full-Sync
guards select just the requested target. The original published GG1 bytes
are not replaced. Tahoe-only cache, hang and recovery experiments remain
Tahoe-only.

The independent review found why backend rejection alone is insufficient:
the released native accelerator can enter its panic branch when an
unqualified physical owner reaches its original SKU probe. GG2 therefore
adds a separate **Golden Gate owner/selected-route token**, distinct from
the released accepted-plugin ABI1 token. Accepted GG plugin init clears it;
the host publishes it only after actual `XE::processKernel` selection and
`requiresIntelProvider()`. Compat start requires both tokens on GG. The
pinned drivers' required Compat dependency supplies the loading-refusal
boundary for rejected, missing or late owner callbacks. `-wex-tgl-off`
cannot start that dependency; `-wex-noaccel` retains the qualified framebuffer
route while the normal accelerator guard rejects acceleration. Existing
known older-OS activation is retained, no EFI-only static dependency is added,
and actual boot/loaded-driver timing still requires physical qualification.

The two Tiger Lake targets retain upstream GT2 firmware, fuse/resource,
DVMT and display decisions. The desktop targets select the ADLS small-GT
backend, Combo-PHY topology and retained Compat binding contract. Their
display wiring is not copied from the Surface or an X299/Z790 reference EFI.
The original native 26B131 RenderBox shader resources remain unchanged.
The legacy RenderPass copy does not implement the extra native tail feature;
its workload implications require hardware tests.

| Component | Destination in the separate test installation |
| --- | --- |
| TGL Graphics, TGL Framebuffer, rebuilt TGL Compat | System extensions role; final assembly collection link |
| Rebuilt WhateverXe | New owner-reference **trial** EFI after runtime Lilu |
| 81 Common/Tahoe files in five GPUBundles roots | Data `/Library/GPUBundles`, via offline assembly post recipe |
| Scoped RenderBox plus final Full-Sync | Separate native System-snapshot trial after accelerated boot |

**A System snapshot does not restore Data or EFI.** Preserve the working
installation and its EFI on an independently bootable disk. No live
conversion of an arbitrary Tahoe/Xe installation is provided here.

## 1. Prepare locked inputs

Use a new private APFS workspace and current source clones. The source
commands below prepare the common pinned tools. Produce the stock HAO
inputs with the [Intel input producers](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/BUILD.md#produce-and-register-the-x299-inputs):
25G342 native/extensions/boot/DriverKit/Recovery roles and matching KDK,
HAO Runtime, Python/site, fl/PatcherSupportPkg, local Intel helpers and the
native 26B131 kernel/cache/resources. Retain the actual generated lock rows.
This shares input production, not an X299/Surface target or EFI. Do not run
the X299 EFI registrar or choose its board-bound assembly launcher here.

Start with source clones in new directories, or use your existing clean
checkouts containing this guide and `tools/xe_family`. These commands obtain
the two project repositories; they do not install anything:

```sh
git clone https://github.com/kgp-macPro/HAO-Graphics-Stacks.git "$HOME/HAO-Graphics-Stacks"
git clone https://github.com/kgp-macPro/HAO-X299.git "$HOME/HAO-X299"
```

Obtain proshkin2019's licensed
[v20 Kit](https://github.com/nullmoth/liberator/issues/88#issuecomment-8030911703)
without running its installer. The builder checks source/license content
pins. Local derived Kit code and Apple payloads stay private.

Set these variables to your own prepared inputs:

```sh
PY=python3.14
GFX="$HOME/HAO-Graphics-Stacks"
X299="$HOME/HAO-X299"
WORK="$HOME/hao-xe-family-trial"
HAO="$WORK/hao-patcher"
FAMILY=tigerlake-9a40
DEVICE="${FAMILY##*-}"
CLANG="/Applications/Xcode.app/Contents/Developer/Toolchains/XcodeDefault.xctoolchain/usr/bin/clang"
SDK="/Applications/Xcode.app/Contents/Developer/Platforms/MacOSX.platform/Developer/SDKs/MacOSX.sdk"
STOCK_ROLE="/absolute/path/to/stock-25G342-extensions-role"
NATIVE_CACHE="/absolute/path/to/26B131-x86_64-cache-directory"
NATIVE_KERNEL="/absolute/path/to/26B131/native/kernel"
TAHOE_KERNEL="/absolute/path/to/25G342/KDK/System/Library/Kernels/kernel"
RB_RESOURCES="/absolute/path/to/26B131/RenderBox.framework/Versions/A/Resources"
V20_KIT="/absolute/path/to/Golden-Gate-RX6000-Graphics-Installer"
```

Prepare the sources and archives in that new work directory; do not
execute the Graphics package or v20 installers:

```sh
mkdir "$WORK"
mkdir "$WORK/inputs"
git clone https://github.com/b00t0x/WhateverXe.git "$WORK/WhateverXe"
git -C "$WORK/WhateverXe" checkout --detach 6a928354b034fa6f43eafba795d0293a6d8ea37c
git clone https://github.com/acidanthera/MacKernelSDK.git "$WORK/MacKernelSDK"
git -C "$WORK/MacKernelSDK" checkout --detach 3f750085caa17ec3a7880f11c11bf4f48cd6a164
git clone https://github.com/lythka/hao.git "$HAO"
git -C "$HAO" checkout --detach b3367205d7244fb4289a186cb487fea3f3a40235
git -C "$HAO" apply --check "$X299/patches/0001-hao-patcher-x299-local.patch"
git -C "$HAO" apply "$X299/patches/0001-hao-patcher-x299-local.patch"
git -C "$HAO" apply --check "$GFX/tools/xe_family/hao-board-reference.patch"
git -C "$HAO" apply "$GFX/tools/xe_family/hao-board-reference.patch"
curl -fL https://github.com/b00t0x/WhateverXe-Graphics/releases/download/v0.4.6/WhateverXe-Graphics-0.4.6.pkg \
  -o "$WORK/inputs/WhateverXe-Graphics-0.4.6.pkg"
curl -fL https://github.com/acidanthera/Lilu/releases/download/1.7.2/Lilu-1.7.2-DEBUG.zip \
  -o "$WORK/inputs/Lilu-1.7.2-DEBUG.zip"
shasum -a 256 "$WORK/inputs/WhateverXe-Graphics-0.4.6.pkg" "$WORK/inputs/Lilu-1.7.2-DEBUG.zip"
```

Require archive hashes `70d5045937c3d34dabf6c5b7faf001bec904f6c64b6c1d4d0d350bea62200933`
and `e95df95d82e8b151047abf359ecd9c853755c59293e19dfcc3907da8fbd8cf89`
respectively. The builder checks them again. Register the actual common HAO
producer outputs in this private HAO checkout before preparing the target.
The runtime Lilu remains the owner's validated release, version 1.7.2+;
the DEBUG archive supplies build headers only.

Stock staged file modes are part of the role identity;
use the [guarded stock-role checks](INTEL-BUILD-REPRODUCIBILITY.md) for a
disagreement rather than changing reference hashes or blanket-chmodding.

## 2. Build independently twice and compare

```sh
for RUN in run-a run-b; do
  "$PY" -I -B "$GFX/tools/xe_family/build.py" --family "$FAMILY" \
    --wex-source "$WORK/WhateverXe" --mac-kernel-sdk "$WORK/MacKernelSDK" \
    --graphics-package "$WORK/inputs/WhateverXe-Graphics-0.4.6.pkg" \
    --lilu-debug "$WORK/inputs/Lilu-1.7.2-DEBUG.zip" \
    --stock-role "$STOCK_ROLE" --hao "$HAO" --x299 "$X299" \
    --kit "$V20_KIT" --cache "$NATIVE_CACHE" --resources "$RB_RESOURCES" \
    --clang "$CLANG" --sdk "$SDK" --output "$WORK/$RUN/$FAMILY" || break
done
CANDIDATE="$WORK/run-a/$FAMILY"
"$PY" -I -B "$GFX/tools/xe_family/compare.py" \
  --run-a "$CANDIDATE" --run-b "$WORK/run-b/$FAMILY"
"$PY" -I -B "$GFX/tools/xe_family/test_renderbox_guards.py" \
  --family "$FAMILY" --candidate "$CANDIDATE" --clang "$CLANG" --sdk "$SDK"
```

Require both completed candidate checks, exact target personalities and
both UI guards, 81 userspace files, strict signatures, and a complete
independent payload comparison including modes and symlinks. The build
also runs the actual copied compiler/OS predicates: 24,010 compiler-route
comparisons and 6,912 native companion-predicate comparisons per build.
The UI-guard test models IOKit ancestry; it does not access the current GPU.
Preserve logs. Every output directory must be new.

To repeat the kernel CPU suite with the pinned toolchain and native-kernel
inputs, set `NATIVE_KERNEL`, `TAHOE_KERNEL` and `HDE_SOURCE` to the exact
26B131 kernel, `25G342` KDK kernel and Lilu `hde/hde64.c`. The local
replay used Lilu source `e4748cc081bf060302c7d3c44a643ce1d11b7e1d`:

```sh
git clone https://github.com/acidanthera/Lilu.git "$WORK/Lilu-source"
git -C "$WORK/Lilu-source" checkout --detach e4748cc081bf060302c7d3c44a643ce1d11b7e1d
HDE_SOURCE="$WORK/Lilu-source/hde/hde64.c"
```

```sh
DEVELOPER_DIR="${CLANG%/Toolchains/*}" SDKROOT="$SDK" \
  "$PY" -B "$CANDIDATE/WhateverXe/tools/test.py" --jobs 4 \
  --kernel "GoldenGate=$NATIVE_KERNEL" --kernel "Tahoe=$TAHOE_KERNEL" \
  --hde-source "$HDE_SOURCE" --output "$WORK/cpu-$FAMILY"
```

Report CPU and optional original-input replay results separately. The
released Graphics kexts are not necessarily byte-identical to optional
tests' original `c004fc1a...` donor. Never replace a test's original-input
hash to make a released/locally re-signed binary pass. Executable-memory
fixture restrictions and missing original inputs are not hardware results.

## 3. Prepare the owner-specific offline assembly

Use a copy of the owner's independently working board EFI, with its matching
`ocvalidate`. The preparer retains ACPI, SMBIOS and unrelated settings in a
**new trial derivative**. It refuses enabled WhateverGreen, requires runtime
Lilu 1.7.2+, inserts rebuilt WhateverXe after Lilu for Darwin 27.2.0, supplies
the four Xe boot flags and the locked aligned APFS driver, and checks that
the original EFI inventory did not change. There is no supplied universal
Z690/Z790 or Tiger Lake EFI.

```sh
OWNER_EFI="/absolute/path/to/private-owner-EFI-copy/EFI"
OCVALIDATE="/absolute/path/to/matching-OpenCore/ocvalidate"
PREPARED="$WORK/prepared-$FAMILY"
"$PY" -I -B "$GFX/tools/xe_family/prepare_assembly.py" \
  --hao "$HAO" --candidate "$CANDIDATE" --efi "$OWNER_EFI" \
  --ocvalidate "$OCVALIDATE" --output "$PREPARED"
"$PY" -I -B "$GFX/tools/xe_family/register_assembly.py" \
  --hao "$HAO" --prepared "$PREPARED"
for ROW in "xelp${DEVICE}_extensions" "xelp${DEVICE}_userspace" "xelp_${DEVICE}_reference_efi"; do
  "$PY" -I -B "$HAO/pipeline/lock.py" path "$HAO/pipeline/inputs/25G342" "$ROW" || break
done
"$PY" -I -B "$HAO/pipeline/patches.py" plan \
  "$HAO/pipeline/sets/xelp_${DEVICE}.txt" \
  "$HAO/pipeline/targets/xelp_${DEVICE}.json" 26B131/25G342 \
  --locks "$HAO/pipeline/inputs/golden/26B131:$HAO/pipeline/inputs/25G342:$HAO/pipeline/inputs/common"
```

For a separate **file image**, stage and assemble through the pinned HAO
pipeline; these commands do not select a physical destination disk:

```sh
STAGE="$WORK/kit-stage-$FAMILY"
RECORD="$WORK/kit-record-$FAMILY"
"$PY" -B "$HAO/pipeline/golden-run" \
  "$HAO/pipeline/assemblies/xelp_${DEVICE}-26B131.json" \
  --stage-kit --link-on-target --no-cryptex-cache --work "$STAGE" --record "$RECORD"
KIT="$STAGE/share"
```

Require final HAO collection/binder/EFI checks. Never transplant a collection
from another image. The locked Data post recipe installs only the matching
five GPUBundles roots in the separate assembly volume group. It refuses live
Data, incorrect UUIDs and partial/conflicting roots.

For an optional private collection-only proof before assembling the image,
`prepare_link_probe.py`
also requires the **expanded pinned 25G342 KDK** and HAO's pinned Intel KDK
preparer. The extensions role is a staged artifact: it has runtime modes in
its manifest and may contain Apple dependency metadata without executables.
Copying its raw files alone is insufficient for a collection link.

The helper restores manifest runtime modes in its new private copy, runs the
same Intel KDK preparation/merge used by `golden-pristine.sh`, verifies the
complete pinned release-overlay inventory and preserves all three candidate
Xe bundles exactly. Its x86_64 executable-dependency preflight respects
`OSBundleLibraries_x86_64` as a replacement for the generic dictionary; it
does not invent ARM-only dependencies or remove declared dependencies.
Neither the source KDK nor the role payload is changed.

On the Intel build host, prepare local copies of the staged HAO kernel hook's
Tahoe linker and collection builder. The hook's source repoints only this
copied `kmutil` to its neighboring copied library; signing is local. These
commands do not change `/usr/bin/kmutil` or the installed builder:

```sh
set -- "$KIT"/hooks/*-darwin27-kernel
[ "$#" -eq 1 ] && [ -f "$1/inputs/tahoe_kmutil" ] && \
  [ -f "$1/inputs/tahoe_kc_builder" ] || { echo "STOP: identify the one staged kernel hook"; exit 1; }
KERNEL_HOOK="$1"
KC_TOOLS="$WORK/offline-kc-tools"
mkdir "$KC_TOOLS"
install -m 755 "$KERNEL_HOOK/inputs/tahoe_kmutil" "$KC_TOOLS/kmutil"
install -m 644 "$KERNEL_HOOK/inputs/tahoe_kc_builder" "$KC_TOOLS/kcbuilder.dylib"
"$PY" -I -B "$KERNEL_HOOK/kmutil_builder.py" \
  "$KC_TOOLS/kmutil" @executable_path/kcbuilder.dylib
codesign --force --sign - --timestamp=none --signature-size 0 "$KC_TOOLS/kcbuilder.dylib"
codesign --force --sign - --timestamp=none --signature-size 0 "$KC_TOOLS/kmutil"
codesign --verify --strict "$KC_TOOLS/kcbuilder.dylib"
codesign --verify --strict "$KC_TOOLS/kmutil"
```

```sh
PROOF="$WORK/private-kc-proof-$FAMILY"
OWNED_KMUTIL="$KC_TOOLS/kmutil"
OWNED_KCBUILDER="$KC_TOOLS/kcbuilder.dylib"
"$PY" -I -B "$GFX/tools/xe_family/prepare_link_probe.py" \
  --candidate "$CANDIDATE" --kernel "$NATIVE_KERNEL" \
  --kmutil "$OWNED_KMUTIL" --kcbuilder "$OWNED_KCBUILDER" \
  --kdk "$KIT/kdk/KDK_26.7.3_25G342.kdk" \
  --kdk-preparer "$KIT/assembly-source/kdk_intel_payload.py" \
  --output "$PROOF"
sudo "$PY" -I -B "$PROOF/check-private-kc.py"
```

This command creates collections solely under that private root and verifies
the three exact embedded Xe UUIDs. It never mounts a volume, installs a
collection or changes boot selection. A link remains **pending** until that
command actually passes. A failed earlier proof must be preserved; use a new
output directory after correcting its preparation. Final assembled-image
collections still need their own verification with `check_collections.py`.

Now assemble the separate file image from the staged kit:

```sh
LOCAL="$WORK/file-image-$FAMILY"
sudo /bin/sh "$KIT/assembly-source/golden-assemble.sh" "$KIT" "$LOCAL" --no-cryptex-cache
```

## 4. Qualify accelerated boot before UI deployment

First-setup checks still apply: clear retained `prev-lang:kbd` using the
actual trial EFI, disconnect additional Windows/Linux drives and nonessential
storage, and leave additional FAT16/FAT32/exFAT **data** volumes unmounted.
Keep the target's required FAT EFI connected.

On the separate target installation, check the exact native kernel,
installed GPU/Data inventory and loaded Xe UUIDs:

```sh
"$PY" -I -B "$GFX/tools/xe_family/check_installed_gpu.py" \
  --candidate "$CANDIDATE" --system / --data /System/Volumes/Data --loaded
/usr/sbin/ioreg -rd1 | /usr/bin/awk '/WhateverXeGraphicsABI|HAOXeGoldenGateOwner/'
```

Require accepted-plugin ABI1 and the GG2 schema1 owner record with the
selected matching physical/effective PCI identity. An absent/invalid owner
record is a startup-qualification failure; do not bypass the Compat check.
These are runtime records, separate from a successful private collection link.

Record original/effective PCI identity, CPU, board, revision, RAM layout,
panel/connector wiring and snapshot details. Compile `metal_readback.m`
with that candidate's generated guard, not a 9a49 guard:

```sh
GUARD="$CANDIDATE/renderbox/scoped-source/source"
"$CLANG" -arch x86_64 -isysroot "$SDK" -fobjc-arc -I "$GUARD" \
  -framework Foundation -framework Metal -framework IOKit \
  "$GFX/tools/xe_family/metal_readback.m" "$GUARD/IntelPCIDeviceGuard.m" \
  -o "$HOME/xelp-$DEVICE-metal-readback"
"$HOME/xelp-$DEVICE-metal-readback"
```

Require an accelerated display and correct render **and** compute readback.
The test and UI helpers refuse a non-target default Metal device. Mixed-GPU
selection is not qualified by these offline results.

## 5. Separate scoped RenderBox + final Full-Sync snapshot

Use the five-file first-install overlay after the GPU/Data checks pass.
The current native helper is the **`--deploy` / `--rollback`** workflow;
do not use `hao patch --live` for this trial. Select a verified stable
System snapshot from this very test installation as the fixed fallback.

```sh
OVERLAY="$CANDIDATE/renderbox/full-sync-first-overlay"
SNAPSHOT="$GFX/tools/snapshots/snapshot.py"
STATE="$HOME/xelp-$DEVICE-full-sync-state-1"
diskutil info /
diskutil apfs listSnapshots /
FALLBACK_UUID="REPLACE_WITH_ACTUAL_SNAPSHOT_UUID"
FALLBACK_XID=REPLACE_WITH_ACTUAL_STABLE_XID
sudo "$PY" -I -B "$SNAPSHOT" --check --hao "$HAO" \
  --overlay "$OVERLAY" --state "$STATE" --expected-build 26B131 \
  --fallback-uuid "$FALLBACK_UUID" --fallback-xid "$FALLBACK_XID"
sudo "$PY" -I -B "$SNAPSHOT" --deploy --state "$STATE"
```

The plan must contain exactly `RenderBox`, `rbfix.dylib`,
`libHAORingSync.dylib`, `Resources/default.metallib`, and
`_CodeSignature/CodeResources`, all under RenderBox `Versions/A`. It must
contain no kext, GPU driver, GPUBundles, collection or EFI path.
Record candidate/fallback UUIDs and XIDs, finish work, then restart manually.
The helper does not reboot. After the candidate boot:

```sh
sudo "$PY" -I -B "$SNAPSHOT" --verify --state "$STATE"
codesign --verify --deep --strict --verbose=2 /System/Library/PrivateFrameworks/RenderBox.framework
"$PY" -I -B "$GFX/tools/xe_family/check_installed_gpu.py" \
  --candidate "$CANDIDATE" --system / --data /System/Volumes/Data --loaded
"$HOME/xelp-$DEVICE-metal-readback"
log show --last boot --style compact \
  --predicate 'process == "WindowServer" AND eventMessage CONTAINS "hao-v20-metal"'
```

Test Spotlight, Apps, Dock, Finder, widgets, dynamic icons and menu panels
with Reduce Transparency and Increase Contrast off. Record SDR and HDR
separately, then MPSGraph, OpenCL, application workloads and sleep/wake.
Do not infer their outcome from another GPU's result. To select the fixed
existing stable System snapshot again:

```sh
sudo "$PY" -I -B "$SNAPSHOT" --rollback --state "$STATE"
```

Finish other work before restarting manually. Data and EFI remain separate
fallback responsibilities. Preserve every failed comparison and its logs.

## Credits and limits

The underlying Xe work belongs to **b00t0x/WhateverXe and WhateverXe
Graphics**, retaining vit9696/WhateverGreen and Acidanthera dependencies.
HAO remains **lythka and contributors'** work. **NullMoth/Liberator** provided
the RenderBox foundation, **KGP/Codex** the corrected HAO process scope and
this integration, and **proshkin2019** the v20 Full-Sync engine.
See [source/license boundaries](../tools/xe_family/NOTICE.md). No Apple
program, Kit source/embedded shader, generated binary, private EFI or machine
state is distributed. Offline success is not a physical GPU result.
