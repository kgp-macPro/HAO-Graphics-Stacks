# Experimental Iris Xe 8086:9a49 on Golden Gate 26B131

**Existing HAO installation:** the [Intel route overview](INTEL-EXISTING-HAO.md#other-intel-families-and-separate-xe-ports)
distinguishes this port from the six donor families. If this exact candidate
is already installed, begin with section 5's System/Data/loaded-UUID checks
and retain matching outputs; a rebuild does not follow merely from an
existing installation. A different stack is not admitted by installing the
UI overlay. The HD 630/HD 5500 collector and Kaby compiler repair do not apply.

This is the source build and separate-test-installation route for **Tiger Lake
Iris Xe, physical and effective PCI `8086:9a49`**, initially requested for a
Surface Laptop 4 / Core i5-1135G7. It supplies the kernel port, three TGL kernel
extensions, the complete Xe userspace package, scoped RenderBox and final
Full-Sync. **No accelerated Golden Gate boot on that Surface or another Xe
machine has been demonstrated with this candidate.** An offline link and CPU
replay are not a display, Metal, HDR or sleep/wake hardware result.

The target is **macOS Golden Gate 27.2.1, build `26B131`, whose native Darwin
kernel version is `27.2.0`**. Those version numbers describe different layers
of the same system. Do not install these companions on Tahoe or assume an
upgrade to macOS 27.3/27.3.1 is covered. Every later build needs a new kernel,
Metal/RenderBox comparison and qualification before its version is admitted.
No Data-preserving macOS update procedure is established here.

This is a separate experimental port. The six existing Intel family references,
AMD references and their physical test results are unchanged.

## What the HAO port changes

The starting points are [WhateverXe 0.9.0](https://github.com/b00t0x/WhateverXe/releases/tag/0.9.0)
(source `6a928354b034fa6f43eafba795d0293a6d8ea37c`) and
[WhateverXe Graphics 0.4.6](https://github.com/b00t0x/WhateverXe-Graphics/releases/tag/v0.4.6)
(source `85767abfcebaa200b4fee22a1a198d08c9bdb1b0`). The package is expanded
without executing its installer scripts. Only its **Common and Tahoe**
components are used.

- The [WEX source patch](../tools/iris_xe/whateverxe-0.9.0-goldengate.patch)
  adds a separate Golden Gate kernel contract. The original native kernel's
  `IOProtectCacheMode` call supplies a 64-bit protection local at `rbp-0x38`
  and flags at `rbp-0x2c`; the Tahoe call uses different locals. The port
  checks the actual instruction placement, resolved callee and cleanup;
  it retains the existing checked pmap bridges. It does not merely increase
  the plugin's maximum OS version.
- Kernel activation requires **native Darwin 27.2.0**, `-wex-haogg`, and both
  physical and effective PCI identity `9a498086`. The early firmware callback,
  host dispatch, DVMT selection and Compat register/DSB and binding exports
  independently observe that boundary. Existing older-OS
  contracts remain available. Unrelated experimental Tahoe cache/hang trials
  are not enabled.
- The [compiler route](../tools/iris_xe/xe_compiler_route.c) retains upstream
  Darwin 21–25 routes and adds exactly native Darwin 27.2.0 to the AIR-v4 route.
  The [userspace adapter builder](../tools/iris_xe/stage_userspace.py) changes
  three locked companion programs: compiler adapter, Metal impostor and VA
  adapter. All three native OS predicates retain their parser and reject
  other major/minor/patch values and an invalid terminator.
- The native Golden Gate RenderPass descriptor has one extra trailing
  character in its private type encoding, while its size remains 208 bytes
  and the legacy prefix layout is unchanged in the measured ABI. The port
  supplies that **exact** encoding and retains the other native type, size,
  image and backend checks. The upstream legacy 192-byte copy is retained:
  the new tail feature is **not represented** and needs workload testing.
- Local ad-hoc sealing replaces the released signature chain in new copies.
  Every nested code object is sealed before its enclosing bundle. Complete
  backend SHA-256 expectations are updated to the newly sealed dependencies;
  the complete-file comparisons and executable code checks remain active.
  No trust store or host security setting is changed. Kernel UUIDs bind to
  final stripped bytes and the matching dSYM retains the same UUID.
- [Scoped RenderBox and Full-Sync](../tools/iris_xe/build_renderbox.py) use
  the published corrected HAO UI scope and proshkin2019's pinned v20 engine.
  They each carry an independent `8086:9a49` device guard. Full-Sync runs in
  WindowServer through the RenderBox carrier; the TGL Metal driver is not
  edited to insert that helper. AMD GFX10 heap/offset adaptations are excluded.
  The original native 26B131 RenderBox resources are retained.

The output separates storage and installation responsibilities:

| Output | Location in the test installation | Route |
| --- | --- | --- |
| TGL Graphics, TGL Framebuffer, rebuilt TGL Compat | System `Library/Extensions` | Fresh image extensions role and final collection link |
| Rebuilt WhateverXe | Trial EFI, after Lilu | Owner-reference derivative, bound to this experiment |
| 81 files in five GPUBundles roots | Data `/Library/GPUBundles` | Locked offline-assembly post recipe |
| Scoped RenderBox and final Full-Sync | System RenderBox framework | Separate native `--deploy` / `--rollback` trial after accelerated boot |

**A System snapshot does not roll back Data or EFI.** Preserve the working
Tahoe installation and its original EFI on an independently bootable disk.
Do not use the userspace snapshot helper to install kexts, a KC or GPUBundles.
There is no supported live conversion of an arbitrary existing Tahoe/Xe stack
into this new Golden Gate kernel/GPUBundles combination.

## 1. Prepare sources and locked inputs on the Intel build host

Use Xcode **26.5**, Apple clang **21.0.0**, macOS SDK **26.5**, Python 3.12+
for these tools and Python 3.14 for the pinned HAO pipeline. A newer Tahoe
host does not change the required **25G342 donor and matching KDK**. Keep
plenty of free APFS storage; the image assembly has substantially larger
requirements than the graphics package alone.

Start in a new private work directory. Set `GFX` and `X299` to current clones
of the two public repositories:

```sh
WORK="$HOME/hao-xe9a49-trial"
mkdir "$WORK"
GFX="$HOME/HAO-Graphics-Stacks"
X299="$HOME/HAO-X299"
PY=python3.14
mkdir "$WORK/inputs"

git clone https://github.com/b00t0x/WhateverXe.git "$WORK/WhateverXe"
git -C "$WORK/WhateverXe" fetch origin 6a928354b034fa6f43eafba795d0293a6d8ea37c
git -C "$WORK/WhateverXe" checkout --detach 6a928354b034fa6f43eafba795d0293a6d8ea37c

git clone https://github.com/acidanthera/MacKernelSDK.git "$WORK/MacKernelSDK"
git -C "$WORK/MacKernelSDK" fetch origin 3f750085caa17ec3a7880f11c11bf4f48cd6a164
git -C "$WORK/MacKernelSDK" checkout --detach 3f750085caa17ec3a7880f11c11bf4f48cd6a164

curl -fL https://github.com/b00t0x/WhateverXe-Graphics/releases/download/v0.4.6/WhateverXe-Graphics-0.4.6.pkg \
  -o "$WORK/inputs/WhateverXe-Graphics-0.4.6.pkg"
curl -fL https://github.com/acidanthera/Lilu/releases/download/1.7.2/Lilu-1.7.2-DEBUG.zip \
  -o "$WORK/inputs/Lilu-1.7.2-DEBUG.zip"
shasum -a 256 "$WORK/inputs/WhateverXe-Graphics-0.4.6.pkg" \
  "$WORK/inputs/Lilu-1.7.2-DEBUG.zip"
```

Require respectively:

```text
70d5045937c3d34dabf6c5b7faf001bec904f6c64b6c1d4d0d350bea62200933
e95df95d82e8b151047abf359ecd9c853755c59293e19dfcc3907da8fbd8cf89
```

The DEBUG Lilu archive supplies build headers, not a request to replace the
owner's runtime Lilu with DEBUG. The trial reference requires runtime Lilu
1.7.2 or newer and enables it before WhateverXe.

Prepare a **private** HAO Patcher checkout at
`b3367205d7244fb4289a186cb487fea3f3a40235`. Apply the published Intel-host
patch, then the additive board-reference patch:

```sh
git clone https://github.com/lythka/hao-patcher.git "$WORK/hao-patcher"
HAO="$WORK/hao-patcher"
git -C "$HAO" fetch origin b3367205d7244fb4289a186cb487fea3f3a40235
git -C "$HAO" checkout --detach b3367205d7244fb4289a186cb487fea3f3a40235
git -C "$HAO" apply --check "$X299/patches/0001-hao-patcher-x299-local.patch"
git -C "$HAO" apply "$X299/patches/0001-hao-patcher-x299-local.patch"
git -C "$HAO" apply --check "$GFX/tools/iris_xe/hao-board-reference.patch"
git -C "$HAO" apply "$GFX/tools/iris_xe/hao-board-reference.patch"
```

The second patch reuses the already published board-reference implementation
while retaining the X299 reference route. It does not select a Z790 target,
EFI, disk writer or GPU role.

Produce/register the common HAO inputs using the pinned
[HAO input producers](https://github.com/lythka/hao-patcher/blob/b3367205d7244fb4289a186cb487fea3f3a40235/docs/inputs.md)
and [Intel input/build instructions](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/BUILD.md#produce-and-register-the-x299-inputs):
25G342 native/extensions/boot/DriverKit/Recovery roles, matching KDK, Python
runtimes/site, `fl`, PatcherSupportPkg, local Intel helpers, HAO Runtime
`5a7d3fc49758f1555042a5a6f0fb6523a56b124b`, kernel repairs/binding/Commpage,
CodeID/display/WindowServer/CoreSpotlight/CoreWiFi and OpenCore inputs.
Replace historical local row paths with your real produced inputs and hashes;
never assign a reference hash to different bytes. Do **not** run the X299
EFI registrar, X299 image recipe or its board-bound staging launcher for the
Surface. The Surface target and role registration are supplied below.

Obtain the licensed [v20 Kit from proshkin2019's release comment](https://github.com/nullmoth/liberator/issues/88#issuecomment-8030911703)
and extract it without running `install.sh`. The builder verifies the source,
shader header, license and notice hashes rather than relying on a ZIP wrapper.
Obtain the native **26B131** x86_64 dyld cache and the original RenderBox
`Versions/A/Resources` from your own target inputs. They are **not** the
25G342 donor cache or resources. See the
[existing native-resource and family build route](RINGSYNC-FAMILY-BUILD.md).
The builder validates the native resource pins. Do not substitute family
shader files or an unknown RenderBox baseline.

## 2. Build and verify the complete candidate

Fill the six input paths below with their actual locations. `STOCK_ROLE`
means the verified stock 25G342 extensions role, before adding another Intel
family or the Xe kexts. Keep its staged permissions intact.

```sh
CLANG="/Applications/Xcode.app/Contents/Developer/Toolchains/XcodeDefault.xctoolchain/usr/bin/clang"
SDK="/Applications/Xcode.app/Contents/Developer/Platforms/MacOSX.platform/Developer/SDKs/MacOSX.sdk"
STOCK_ROLE="/absolute/path/to/stock-25G342-extensions-role"
NATIVE_CACHE="/absolute/path/to/26B131-x86_64-cache-directory"
RB_RESOURCES="/absolute/path/to/26B131/RenderBox.framework/Versions/A/Resources"
V20_KIT="/absolute/path/to/Golden-Gate-RX6000-Graphics-Installer"
CANDIDATE="$WORK/candidate-1"

"$PY" -I -B "$GFX/tools/iris_xe/build.py" \
  --wex-source "$WORK/WhateverXe" --mac-kernel-sdk "$WORK/MacKernelSDK" \
  --graphics-package "$WORK/inputs/WhateverXe-Graphics-0.4.6.pkg" \
  --lilu-debug "$WORK/inputs/Lilu-1.7.2-DEBUG.zip" \
  --stock-role "$STOCK_ROLE" --hao "$HAO" --x299 "$X299" \
  --kit "$V20_KIT" --cache "$NATIVE_CACHE" --resources "$RB_RESOURCES" \
  --clang "$CLANG" --sdk "$SDK" --output "$CANDIDATE"

"$PY" -I -B "$GFX/tools/iris_xe/check.py" --candidate "$CANDIDATE"
```

Require a completed `candidate.json`, 81 userspace files, strict signatures,
24,010 compiler-route comparisons and 6,912 native predicate replays. Preserve
all build logs and records. An existing output is refused. Repeating the
command with a new output directory must reproduce the payloads, including
kernel UUIDs and the RenderBox overlays. Local build artifacts, extracted
Apple programs and derived Kit sources stay private.

For stock-role staging differences, first use the [read-only stock comparison
and guarded mode-only recovery](INTEL-BUILD-REPRODUCIBILITY.md#check-or-correct-a-stock-role).
Do not blanket-chmod an already built candidate or change reference hashes.

The [validation record](../evidence/iris-xe-9a49-26b131.json) identifies the
independent builds, original-kernel replays, exact-UUID offline link and the
explicit unperformed hardware work. Optional upstream replay omissions are
listed rather than counted as passing GPU tests.

## 3. Prepare the owner-specific trial EFI and assembly

Use a **copy of the Surface's own working Tahoe EFI** as read-only input.
No generic QEMU, X299 or Z790 EFI is a substitute. Its original disk and EFI
remain the independent fallback. Do not publish serials, private keys or a
complete private EFI archive.

Set `OWNER_EFI` to the directory containing `OC` and `BOOT`, and use the
`ocvalidate` matching the OpenCore archive registered in HAO. The generated
trial config must validate against that archive's schema. A schema mismatch,
missing enabled kext or enabled WhateverGreen stops preparation; it is not
silently removed or migrated. The GPUBundles source comes entirely from the
new pinned package, independently of the owner's unknown previous versions.

```sh
OWNER_EFI="/absolute/path/to/private-Surface-EFI-copy/EFI"
OCVALIDATE="/absolute/path/to/matching-OpenCore/ocvalidate"
PREPARED="$WORK/surface-prepared-1"

"$PY" -I -B "$GFX/tools/iris_xe/prepare_assembly.py" \
  --hao "$HAO" --candidate "$CANDIDATE" --efi "$OWNER_EFI" \
  --ocvalidate "$OCVALIDATE" --output "$PREPARED"

"$PY" -I -B "$GFX/tools/iris_xe/register_assembly.py" \
  --hao "$HAO" --prepared "$PREPARED"

for row in xe9a49_extensions xe9a49_userspace surface_xe9a49_reference_efi; do
  "$PY" -I -B "$HAO/pipeline/lock.py" path \
    "$HAO/pipeline/inputs/25G342" "$row" || break
done

"$PY" -I -B "$HAO/pipeline/patches.py" plan \
  "$HAO/pipeline/sets/surface_xe9a49.txt" \
  "$HAO/pipeline/targets/surface_xe9a49.json" 26B131/25G342 \
  --locks "$HAO/pipeline/inputs/golden/26B131:$HAO/pipeline/inputs/25G342:$HAO/pipeline/inputs/common"
```

The preparer writes a **new trial reference** only. It retains the owner's
ACPI, hardware wiring and SMBIOS, inserts the exact rebuilt WhateverXe after
Lilu, scopes its OpenCore entry to Darwin 27.2.0, and supplies
`-wex-haogg -lilubetaall -allow3d -disablegfxfirmware`. It obtains
`apfs_aligned.efi` from the **hash-checked native Tahoe donor role**, not the
kernel-repair configuration artifact. It removes `prev-lang:kbd` from
`NVRAM/Add` and puts it once in `NVRAM/Delete` in that trial copy.
The original EFI's complete file inventory is checked before/after.

Registration creates new target/profile/set/assembly files and three new
locked artifact rows in the private HAO checkout. Existing destinations are
refused. The new set omits `opencore-generic`; standard HAO binds its actual
collections/Commpage/HaoExec and preserves the additional Xe boot arguments.
The final Data post recipe installs only the five locked GPUBundles roots
into the **separate matching assembly volume group**. It refuses live Data,
wrong UUIDs, mismatched kernel files, partial/conflicting GPU roots or an
unrelated System build. It never uses a System snapshot for these files.

## 4. Stage and assemble a separate test installation

First stage a relocatable kit without starting a VM. These folders must be
new, on APFS storage with sufficient space and ownership enabled:

```sh
STAGE="$WORK/kit-stage-1"
RECORD="$WORK/kit-record-1"

"$PY" -B "$HAO/pipeline/golden-run" \
  "$HAO/pipeline/assemblies/surface_xe9a49-26B131.json" \
  --stage-kit --link-on-target --no-cryptex-cache \
  --work "$STAGE" --record "$RECORD"

KIT="$STAGE/share"
LOCAL="$WORK/file-image-assembly-1"
sudo /bin/sh "$KIT/assembly-source/golden-assemble.sh" \
  "$KIT" "$LOCAL" --no-cryptex-cache
```

Without a `--disk` argument the second command builds **`LOCAL/target.img`**;
it does not erase a physical disk. Require successful final kernel/KC/EFI
binding and assembly status. Attach the completed file image read-only, identify its mounted System/Data
volumes, then inspect both final collections before a physical trial:

```sh
hdiutil attach -readonly -nobrowse -imagekey diskimage-class=CRawDiskImage "$LOCAL/target.img"
diskutil apfs list
IMAGE_SYSTEM="/actual/mount/point/of/the-completed-image-System"
IMAGE_DATA="/actual/mount/point/of/the-completed-image-Data"

"$PY" -I -B "$GFX/tools/iris_xe/check_installed_gpu.py" \
  --candidate "$CANDIDATE" --system "$IMAGE_SYSTEM" --data "$IMAGE_DATA"
"$PY" -I -B "$GFX/tools/iris_xe/check_collections.py" \
  --candidate "$CANDIDATE" \
  --collection "$IMAGE_SYSTEM/System/Library/KernelCollections/BootKernelExtensions.kc" \
  --collection "$IMAGE_SYSTEM/System/Library/KernelCollections/SystemKernelExtensions.kc" \
  --report "$WORK/final-image-xe-collections.json"
```

The source/link tests do not qualify the owner's complete EFI or final image.
If HAO refuses a repair/Commpage binding or these checks fail, keep the working
Tahoe EFI and stop that build; report the exact failure. Do not copy old
collections or force an old binding profile onto the new KC.

For a physical test, assemble the same verified kit onto a **dedicated,
backed-up external test SSD**. The following operation erases the selected
external disk. Identify it by model, size and serial; do not copy any disk
number from another machine. HAO's disk guard still applies.

```sh
diskutil list external physical
TEST_DISK="REPLACE_WITH_YOUR_VERIFIED_EXTERNAL_TEST_DISK_IDENTIFIER"
diskutil info "$TEST_DISK"

# Continue only for the intended expendable external test SSD.
TEST_LOCAL="$WORK/external-assembly-1"
sudo /bin/sh "$KIT/assembly-source/golden-assemble.sh" \
  "$KIT" "$TEST_LOCAL" --no-cryptex-cache \
  --disk "$TEST_DISK" --confirm-disk "$TEST_DISK" --external
```

Run the same final GPU/Data/KC checks against that completed disk. Boot its
**generated HAO trial EFI**, whose kernel repairs are bound to its own final
collections, leaving the original Tahoe boot disk/EFI intact. For first
Setup Assistant, temporarily disconnect other Windows/Linux drives and extra
FAT16/FAT32/exFAT **data** volumes where possible; keep the test target and
its FAT EFI connected. See the [first-setup record](../ports/z790-navi21/firstboot/LANGUAGE-CHOOSER-EFI-TRIAL.md).

## 5. Verify the accelerated GPU baseline before RenderBox

After booting the intended test Golden Gate installation, reset path variables
to the locations visible from that OS. Do not assume the Tahoe user's home
path is mounted at the same location.

```sh
PY=/usr/local/lib/hao/python/bin/python3.12
GFX="/actual/mounted/path/to/HAO-Graphics-Stacks"
HAO="/actual/mounted/path/to/pinned-private-hao-patcher"
CANDIDATE="/actual/mounted/path/to/candidate-1"

sw_vers
uname -r
"$PY" -I -B "$GFX/tools/iris_xe/check_installed_gpu.py" \
  --candidate "$CANDIDATE" --system / --data /System/Volumes/Data --loaded
system_profiler SPDisplaysDataType
ioreg -l -w0 -p IOService > "$HOME/xe9a49-ioreg-private.txt"
```

Require macOS 27.2.1 / `26B131`, Darwin `27.2.0`, matching loaded Xe UUIDs,
the accelerated internal display and the new `WhateverXeDeviceSelection`
property confirming physical **and** effective `9a498086`. A spoofed Kaby,
Ice Lake or another Xe ID is outside this candidate. Keep the IORegistry
file private; redact identifying data before sharing evidence.

Compile the supplied GPU readback probe using a working Xcode/CLT on the test
OS, with the candidate's generated guard source. The program refuses a
non-9a49 default Metal device:

```sh
GUARD="$CANDIDATE/renderbox/scoped-source/source"
xcrun clang -arch x86_64 -fno-objc-arc -fblocks \
  -framework Foundation -framework Metal -framework IOKit \
  -framework CoreFoundation -I "$GUARD" \
  "$GFX/tools/iris_xe/metal_readback.m" "$GUARD/IntelPCIDeviceGuard.m" \
  -o "$HOME/xe9a49-metal-readback"
"$HOME/xe9a49-metal-readback"
```

Require runtime shader compilation, compute **1024/1024** and render
**256/256**. These are small hardware tests, not benchmark, MPSGraph, video or
HDR qualification. Preserve this bootable GPU baseline as the fixed System
fallback before the next stage.

## 6. Scoped RenderBox plus final Full-Sync: native snapshot trial

For a fresh base without this scoped framework, use the combined **five-file
first-install** overlay. This includes scoped RenderBox and final Full-Sync
in one snapshot. Do not install the obsolete ring-only intermediate.

```sh
"$PY" -I -B "$GFX/tools/iris_xe/check.py" --candidate "$CANDIDATE"
OVERLAY="$CANDIDATE/renderbox/full-sync-first-overlay"
SNAPSHOT="$GFX/tools/snapshots/snapshot.py"
STATE="$HOME/xe9a49-full-sync-state-1"
FRAMEWORK=/System/Library/PrivateFrameworks/RenderBox.framework

diskutil info /
diskutil apfs listSnapshots /
FALLBACK_UUID="REPLACE_WITH_ACTUAL_STABLE_SNAPSHOT_UUID"
FALLBACK_XID=REPLACE_WITH_ACTUAL_STABLE_XID

sudo "$PY" -I -B "$SNAPSHOT" --check --hao "$HAO" \
  --overlay "$OVERLAY" --state "$STATE" --expected-build 26B131 \
  --fallback-uuid "$FALLBACK_UUID" --fallback-xid "$FALLBACK_XID"
```

Use the actual **Snapshot UUID**, not the UUID-shaped part of its bless name.
The plan must account for exactly these five RenderBox paths, each under
`System/Library/PrivateFrameworks/RenderBox.framework/Versions/A/`:
`RenderBox`, `rbfix.dylib`, `libHAORingSync.dylib`,
`Resources/default.metallib`, `_CodeSignature/CodeResources`.
No GPU driver, GPUBundles, kext, KC or EFI path belongs in this plan.

```sh
sudo "$PY" -I -B "$SNAPSHOT" --deploy --state "$STATE"
```

Record the new candidate UUID/XID, finish other work, then restart normally.
The helper does not reboot. After that boot:

```sh
sudo "$PY" -I -B "$SNAPSHOT" --verify --state "$STATE"
codesign --verify --deep --strict --verbose=2 "$FRAMEWORK"
"$PY" -I -B "$GFX/tools/iris_xe/check_installed_gpu.py" \
  --candidate "$CANDIDATE" --system / --data /System/Volumes/Data --loaded
"$HOME/xe9a49-metal-readback"
log show --last boot --style compact \
  --predicate 'process == "WindowServer" AND eventMessage CONTAINS "hao-v20-metal"'
```

Report actual activation, desktop/Spotlight/Apps/widget/live-icon behavior,
Metal readbacks and benchmark outcomes. For visual comparisons set
**System Settings → Accessibility → Display → Reduce Transparency = OFF**
and **Increase Contrast = OFF**. Do not infer the Radeon VII's flicker-free
result or another GPU's HDR outcome for Iris Xe.

Rollback selects the recorded GPU-baseline UUID directly:

```sh
sudo "$PY" -I -B "$SNAPSHOT" --rollback --state "$STATE"
```

Restart only after work is finished, then verify the fallback:

```sh
sudo "$PY" -I -B "$SNAPSHOT" --verify --which fallback --state "$STATE"
```

This rollback affects the selected **System snapshot**. The separately built
trial EFI and Data GPUBundles remain; the untouched Tahoe disk/EFI is the
independent whole-installation fallback. See [native snapshot details](SNAPSHOT-ROLLBACK.md).

For an already verified installation of **this exact Xe GPU/Data candidate**,
repeat the installed/loaded/readback checks before considering a RenderBox
trial. The four-file `full-sync-update-overlay` is only for the matching
installed **scoped-only** output generated by this build; compare its exact
RenderBox file hashes first. The five-file route above is the documented
starting point for a newly assembled test system.

## Sources, credits and test boundaries

b00t0x's WhateverXe/Graphics and their contributors supply the Xe kernel,
Compat and complete userspace foundation; inherited WhateverGreen/Lilu work
retains vit9696/Acidanthera attribution and licenses. HAO Patcher/Runtime are
lythka and contributors' work. NullMoth/Liberator supplied the RenderBox
foundation; KGP/Codex implemented the corrected HAO scope and this Xe port.
proshkin2019 supplied the v20 synchronization engine. The HAO adaptation does
not ship Liberator/a2x or modify their signal handlers. See [credits](../CREDITS.md)
and [source notices](../tools/iris_xe/NOTICE.md).

The published deliverable is **source, exact-input builders, checks, recipe
preparation and instructions**, not Apple-derived binary downloads. The
recorded result remains offline until the Surface's loaded-driver,
accelerated desktop and readback evidence is supplied. OpenGL/OpenCL, VA,
HDR, sleep/wake, external displays, power and stability each need their own
physical tests. Do not close those items based on CPU test counts.
