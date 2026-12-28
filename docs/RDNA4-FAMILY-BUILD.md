# RDNA4 family build for Golden Gate 27.2.1 / 26B131

**Published source candidate: offline verified; hardware tests OPEN.**
One source/build route combines the common Navi 44/Navi 48 core driver,
corrected Scoped RenderBox and RDNA4-specific Full-Sync. The code and
hash-only reference manifests are public; generated Apple frameworks,
shaders and synchronization helpers remain local build outputs.

[Family overview](../stacks/RDNA4.md) · [Source tools and notices](../tools/rdna4/README.md)
· [Offline qualification record](../evidence/rdna4-family-26b131.json)

The native 26B131 kernel collection link includes the exact RDNA4 and Lilu
member UUIDs. Two complete full-stack builds have identical 98-entry payloads;
13 x86_64 Mach-O signatures and three strict bundles pass. This does not
establish an accelerated boot, visible flicker fix, HDR, media, sleep/wake,
OpenCL or MPSGraph result on any RDNA4 card. The existing physical Radeon VII
installation and all older GPU references are unchanged.

## One family build

The candidate uses one `AMDRadeonRDNA4.kext`, one Metal bundle and both
Navi 44 / Navi 48 firmware sets. There is no separate driver build per SKU.

| Family member to test | PCI ID | Upstream distinction | HAO Golden Gate result |
|---|---|---|---|
| Radeon RX 9070 XT | `1002:7550` | revision C0, Navi 48 / gfx1201 | Hardware OPEN |
| Radeon RX 9070 | `1002:7550` | revision C3, Navi 48 / gfx1201 | Hardware OPEN |
| Radeon RX 9070 GRE | `1002:7550` | revision C2, Navi 48 / gfx1201 | Hardware OPEN |
| Radeon AI PRO R9700 | `1002:7551` | Navi 48 / gfx1201 | Hardware OPEN |
| Radeon RX 9060 XT 8/16 GB | `1002:7590` | Navi 44 / gfx1200 | Hardware OPEN |
| Radeon RX 9060 | `1002:7590` | Upstream currently names/counts it as RX 9060 XT | Unqualified model identification; OPEN |

PCI revision **C8 is rejected**: the pinned upstream fetch script does not
provide its required kicker firmware. Other unknown/mobile RX 9000 variants
are not qualified by this table. Admission of a PCI ID is not a physical
verification of every board using that ID.

Target OS: Golden Gate 27.2.1, **26B131**, native **Darwin 27.2.0**.
Future 27.3/27.3.1 builds require a separate native-kernel/provider review.

## Source and actual HAO changes

Upstream: [RX4Darwin / AMDRadeonRDNA4 v0.6.0](https://github.com/RX4Darwin/AMDRadeonRDNA4/releases/tag/v0.6.0),
commit [`9b20d0f5b663a4a4289957cc9f3b9eda45f700d9`](https://github.com/RX4Darwin/AMDRadeonRDNA4/tree/9b20d0f5b663a4a4289957cc9f3b9eda45f700d9).
The complete integration diff is [`patches/0001-hao-26b131-family.patch`](../tools/rdna4/patches/0001-hao-26b131-family.patch).

1. `src/kext/common/plugin.cpp` and `hao_contract.hpp` admit native
   Darwin 27.2.0 only with the explicit `-rdna4-haogg` boot argument. This
   check precedes PCI routing, log/sysctl setup and GPU callbacks. The Lilu
   plugin's maximum major version is raised to 27; the independent exact
   guard still applies. `rdna4-off=1` retains its original early exit.
2. The physical PCI check accepts AMD 7550/7551/7590 and rejects revision C8.
   Both firmware sets are compiled into the same kext; no new firmware
   implementation or firmware modification is involved.
3. `src/kext/kext.mk` uses `-fno-stack-check`. Xcode 26.5 otherwise emits
   a weak userspace `____chkstk_darwin` import in `pvgpu.o`; the native
   kernel has no provider for that import and kmutil refuses it. This is
   corrected at compilation. The build rejects remaining weak imports and
   rebuilds objects when the kernel build rules change.
   `RDNA4PvNub` also declares the provider's named tail callback
   `powerStateWillChangeToGated` at virtual slot 313. The provider has 314
   slots while the pinned SDK stopped at 313; the callback uses the same
   acknowledgement as the upstream nub's existing power adapter. No SDK
   header or Apple provider is modified. The builder checks the resulting
   314-slot table before staging it. Ten ordinary subclass/base layouts
   were checked against the exact providers, in addition to the sixteen
   generated accelerator classes.
   `src/kext/compute/runtime.cpp` changes the two HIGH-priority allocations
   to public `thread_call_allocate`. Its documented default is exactly
   `THREAD_CALL_PRIORITY_HIGH`, so no priority or callback parameter changes.
   See [Apple's thread-call API](https://github.com/apple-oss-distributions/xnu/blob/main/osfmk/kern/thread_call.h).
   The final candidate requires no `com.apple.kpi.private` dependency.
   Raw kernel symbol presence does not establish that an import is reachable
   through the kext's declared KPI libraries. Fixture preparation checks all
   527 imports against the actual direct KPI/provider sets, including
   indirect aliases, before linking.
4. `rdna4-iop` is rebuilt with an exact kernel/build/boot-argument check and
   an active `RDNA4ComputeService` check before it reads or writes global
   display preferences or restarts WindowServer. Without this guard the
   upstream helper could change `useIOP` even when no RDNA4 card was active.
   Its `-n` option remains read-only. The target predicate and kernel/device
   predicates are exercised directly by 13,097 CPU test cases.
5. Packaging is a local staged payload. Optional fan/Gadget/installer
   integration is omitted. Nested Mach-O objects and both outer bundles
   are signed and verified strictly, including a ZIP round trip before
   handoff. No upstream installer or EFI-changing helper is executed.

The 16 generated IOAccelerator/AppleGraphicsDeviceControl class descriptions
and 531 thunks were regenerated from our retained 26B131/25G342 provider
closure. All six generated files match semantically; four differ only in
their first provenance comment. The [qualification record](../evidence/rdna4-family-26b131.json) retains the
provider-review counts; the generated provider headers remain in the pinned
upstream source.

This is a **hybrid source build**, explicitly recorded in `local source-record.json`:

- Rebuilt: kernel, runtime framework, Metal driver, VideoToolbox plug-in,
  rdna4-iop/run/logd helpers, and the 26-function `rdna4.metallib` on Golden Gate.
- Pinned from the digest-verified upstream release: LLVM-based
  `air2amdgpu`, RADV, the Anti-Lag library and `fsr3.metallib`, with their
  matching license notices. We have not rebuilt LLVM/Mesa/FSR3 from source
  in this trial.

The official RELEASE ZIP SHA-256 is:

```text
73c67b24c089d66a6fbcac9ab89b7b3080dd72cfdcefdd432ca132e540a01d97
```

## Build from a fresh source checkout

These commands prepare files only. Run the build as your ordinary user.
Keep the GPU source and all generated outputs outside this repository.
The commands use the public `tools/rdna4` directory as `RDNA4_KIT`.
The tested build host is Intel/x86_64 Golden Gate `26B131` with Xcode 26.5;
other host/toolchain combinations have not been qualified for this candidate.

```sh
RDNA4_GFX="$HOME/HAO-Graphics-Stacks"
git clone https://github.com/kgp-macPro/HAO-Graphics-Stacks.git "$RDNA4_GFX"
RDNA4_KIT="$RDNA4_GFX/tools/rdna4"
RDNA4_WORK="$HOME/HAO-RDNA4-26B131-trial"
mkdir -p "$RDNA4_WORK"
git clone --branch v0.6.0 --depth 1 \
  https://github.com/RX4Darwin/AMDRadeonRDNA4.git \
  "$RDNA4_WORK/source"
cd "$RDNA4_WORK/source"
git checkout --detach 9b20d0f5b663a4a4289957cc9f3b9eda45f700d9
git submodule update --init --depth 1 lib/Lilu lib/MacKernelSDK lib/Mesa
bash tools/build/fetch-linux.sh
bash tools/build/fetch-firmware.sh
git apply --check "$RDNA4_KIT/patches/0001-hao-26b131-family.patch"
git apply "$RDNA4_KIT/patches/0001-hao-26b131-family.patch"
git add -N src/kext/common/hao_contract.hpp \
  src/gpubundle/helpers/rdna4-iop/hao_user_contract.h
git diff --stat --ignore-submodules=all HEAD
```

`git add -N` records the two new files for exact diff comparison; it does
not create a commit. Do not fetch unrelated recursive submodules: the
LLVM/RADV/FSR3 binary provenance is deliberate for this candidate.

Download the exact official release input; the builder verifies its digest
before using any component:

```sh
curl --fail --location \
  'https://github.com/RX4Darwin/AMDRadeonRDNA4/releases/download/v0.6.0/AMDRadeonRDNA4-0.6.0-RELEASE.zip' \
  --output "$RDNA4_WORK/AMDRadeonRDNA4-0.6.0-RELEASE.zip"
shasum -a 256 "$RDNA4_WORK/AMDRadeonRDNA4-0.6.0-RELEASE.zip"
```

Tested toolchain: Xcode 26.5, Apple clang 21.0.0, MacOSX26.5 SDK. Set the
Xcode path for this invocation; no global `xcode-select` change is needed.
The build requires the host's Metal compiler service for source-to-metallib
compilation. This is CPU/off-device compilation, not a graphics hardware test.

```sh
RDNA4_DEVELOPER='/Applications/Xcode.app/Contents/Developer'
RDNA4_SDK="$RDNA4_DEVELOPER/Platforms/MacOSX.platform/Developer/SDKs/MacOSX26.5.sdk"
python3.12 -I -B "$RDNA4_KIT/build_candidate.py" \
  --source "$RDNA4_WORK/source" \
  --release "$RDNA4_WORK/AMDRadeonRDNA4-0.6.0-RELEASE.zip" \
  --developer "$RDNA4_DEVELOPER" --sdk "$RDNA4_SDK" \
  --output "$RDNA4_WORK/candidate" --jobs 8
python3.12 -I -B "$RDNA4_KIT/check_candidate.py" \
  --candidate "$RDNA4_WORK/candidate" \
  --report "$RDNA4_WORK/candidate/recheck.json"
```

The output preserves build logs, an exact file/mode/symlink manifest, source
pins, original release-component hashes, architecture/UUID/signature results
and guard-test output. A different signing environment may yield a different
final binary hash; the report records the actual result rather than treating
an unrelated pre-existing Intel/AMD reference hash as this driver's identity.
The upstream Metal executable embeds `__DATE__` / `__TIME__` in a diagnostic
string. The public builder fixes its userspace `SOURCE_DATE_EPOCH` to
`1798458591` (the reference stamp, `Dec 28 2026 11:49:51`), so a fresh compile
reproduces the reviewed payload rather than changing UUID/signature hashes
with the clock. This is diagnostic build metadata only; the kernel build is
unchanged. The public builder reproduced all 78 core reference entries.

## Native-kernel link check

The link fixture uses locally retained Apple inputs, never redistributed in
this repository. Its provider root must contain the native 26B131 kernel with SHA-256
`3c9317518535791503970fbec322b9bba70e91f3a233536205ccd77b047ffc83`,
the 25G342 provider closure, matching private kmutil/kcbuilder tools and the
pinned Lilu 1.7.2 DEBUG archive. These are separate local inputs, not
Apple downloads supplied by this repository. The provider root is an offline
HAO build root with `System/Library/Kernels/kernel` and the matching Intel
KDK/provider closure in `System/Library/Extensions` (including `System.kext`
KPI plug-ins, IOPCIFamily, IOAcceleratorFamily2, IOGraphicsFamily,
IONDRVSupport, IOSurface and AppleGraphicsDeviceControl). Preserve their HAO
runtime modes and symlinks. Use the reviewed `25G342` KDK/provider input, not
an unrelated installed OS's extensions. `kc-tools` contains the local HAO
assembly's matching `kmutil` and adjacent `kcbuilder.dylib`. Do not replace
installed tools. The checker verifies the exact native-kernel hash and all
527 imports against the explicitly declared providers before linking.

The Lilu archive must have SHA-256
`e95df95d82e8b151047abf359ecd9c853755c59293e19dfcc3907da8fbd8cf89`.

```sh
python3.12 -I -B "$RDNA4_KIT/prepare_kc_proof.py" \
  --provider-root '/path/to/retained/native-26B131-provider-root' \
  --kc-tools '/path/to/retained/kmutil-and-kcbuilder-directory' \
  --candidate "$RDNA4_WORK/candidate" \
  --lilu '/path/to/Lilu-1.7.2-DEBUG.zip' \
  --output "$RDNA4_WORK/kc-link"
sudo python3.12 -I -B "$RDNA4_WORK/kc-link/CHECK-PRIVATE-KC.py"
cp "$RDNA4_WORK/kc-link/exact-kc-proof.json" "$RDNA4_WORK/candidate/kernel-link-proof.json"
```

Root execution changes ownership only inside this fixture. In an ordinary-user
diagnostic attempt on this host, Apple's tool returned exit 0 but omitted even
Lilu. That attempt is preserved as failed evidence; it does not qualify as a
successful link. The root check links the exact RDNA4/Lilu members and explicit graphics
providers against the native kernel, then compares their embedded UUIDs.
The checker requires the actual RDNA4 and Lilu fileset entries with their exact
UUIDs; `kmutil` exit 0 without the RDNA4 member is a failure, not a PASS.
It does not load a kext, mount an installed volume, write EFI/Data/System,
select a snapshot or restart the computer. Preserve failed fixtures rather
than overwriting evidence.

## Core payload and hardware handoff boundary

The staged output contains:

```text
payload/efi/OC/Kexts/AMDRadeonRDNA4.kext
payload/data/Library/GPUBundles/AMDRadeonRDNA4MTLDriver.bundle
payload/data/Library/LaunchDaemons/org.rdna4.air2amdgpu.plist
payload/data/Library/LaunchDaemons/org.rdna4.iop.plist
```

**Stop here before physical deployment.** The local build is ready for
native-link review and a subsequent machine-specific test handoff, not an
automatic installer. A real RDNA4 machine still needs a reviewed test EFI,
its correct Golden Gate kernel-collection/OpenCore binding, the required
provider set, a separate test installation and its own known-good fallback.
The installed X299/Radeon VII is not a suitable RDNA4 hardware test.

RDNA4 uses its own Lilu plugin and Metal/IOAccelerator implementation. A
test EFI must order the matching Lilu before RDNA4, permit Lilu on Darwin
27 (normally the existing HAO `-lilubetaall`), and add `-rdna4-haogg` for
the admitted trial. Upstream's `rdna4-off=1` is available for isolation.
Do not run the upstream `.pkg` or `efi.sh` as a substitute for the HAO
test handoff: those tools edit EFI and boot arguments themselves.

The driver retains an early, pattern-checked IOPCIFamily ReBAR adjustment;
its setting must be reviewed with the test board's actual BAR configuration.
A native-link PASS does not prove display modes, firmware bring-up, sleep,
HDR, acceleration, compute performance, or these runtime hooks on hardware.

Data and EFI need their **own** reversible transaction. The usual HAO
System `--deploy` / `--rollback` mechanism does not undo a Data-volume
GPU bundle, a LaunchDaemon, EFI changes or `useIOP` preferences. No such
transaction has been run or implicitly replaced by these source tools.

Keep the existing corrected scoped RenderBox/Full-Sync on the working X299
as it is. The [RDNA4-specific additions](#scoped-renderbox-and-full-sync) now use its native
device/encoder classes, strict build/PCI checks and public Metal operations;
they do not reuse X5000/X6000 binary offsets or GFX10 member-layout patches.
The combined candidate is offline verified and remains hardware untested.

For a physical result, capture the OS/build, GPU PCI ID/revision, display,
active RDNA4 IORegistry service and Metal device, actual Metal render and
compute readback, transparent UI behaviour, SDR/HDR, sleep/wake and media
results. The compiled VideoToolbox plug-in is not a media test; OpenCL and
MPSGraph are not qualified by the current offline results.

## Credits and licenses

- [Sunneva N. Mariu / RX4Darwin](https://github.com/RX4Darwin/AMDRadeonRDNA4)
  and contributors: the RDNA4 driver, native Metal/runtime/display work and
  test suite, under the retained BSD-3-Clause license.
- [vit9696 / Acidanthera Lilu](https://github.com/acidanthera/Lilu) and
  [MacKernelSDK](https://github.com/acidanthera/MacKernelSDK): plugin/runtime
  and kernel build foundation, under their respective retained licenses.
- [lythka / HAO](https://github.com/lythka/hao): the Golden Gate host and
  assembly foundation used for this private adaptation.
- [NullMoth / Liberator](https://github.com/nullmoth/liberator) for the
  RenderBox foundation and [proshkin2019](https://github.com/proshkin2019)
  for v20 synchronization; our corrected scoped profile and RDNA4 adaptation
  are documented with exact sources in [the source and distribution section](#sources-credits-and-distribution).
- AMD, Linux amdgpu/linux-firmware, Mesa, LLVM, Microsoft tessellator and
  FidelityFX: the upstream dependencies and firmware. Their notices remain
  in the kext and Metal bundle; the binary inputs are identified individually.
- HAO-specific guards, compiler/build integration and evidence tooling:
  original project additions, MIT. These additions do not replace the
  upstream copyright or firmware license.

## Scoped RenderBox and Full-Sync

One common Navi 44/Navi 48 build covers the PCI IDs and model boundaries in
[the model table above](#one-family-build): AMD `7550`, `7551`, `7590`, with revision
`C8` excluded. Both additions require the native `RDNA4MTLDevice` class,
matching physical PCI ancestry, Golden Gate build `26B131`, and native Darwin
`27.2.0`. A missing or malformed identity leaves them inactive.

**Scoped RenderBox** uses our corrected status/UI/widget/FileProvider profile.
IconServices, Control Center and MenuBarAgent retain the status path. Dock,
Notification Center, other listed UI hosts and WidgetKit extensions retain
the scoped UI path. System Settings and its UI extensions remain excluded.
`fileproviderd` does not inspect bundle metadata or create a Metal device in
its early load path. WindowServer does not activate this RenderBox adapter.
The native 26B131 shaders and resource plists are byte-identical to their
pinned inputs; the adapter handles audited destination/coverage reads.

**Full-Sync** is carried directly by the native RDNA4 Metal bundle as
`Contents/Frameworks/libHAORingSync.dylib`. One relative weak-load entry is
added to its existing MH_BUNDLE executable and the bundle is re-signed.
The helper is required by the candidate inventory despite the weak load.
The original executable instructions and previous dependency order are
unchanged. This is separate from the UI-scoped RenderBox carrier.

Full-Sync activates **only in WindowServer**. Its constructor makes no Metal
call while the driver dependency is loading; a worker waits for the native
classes and validates required methods and the device before hooking:

- One command queue per native RDNA4 device, including all three queue factories.
- Managed-buffer range tracking and flush before command submission.
- Public Metal render copies for Scanout and Assembly rings, covering the
  BGRA8 and RGBA16 paths in the CPU model.
- Completion polling with a configured 25 ms wait budget. This is not a
  real-time wall-clock guarantee; the modeled test took about 28.85 ms with
  scheduler overhead while the fake command completed after 80 ms.
- Callback reentrancy handling and idempotent installation.

The adaptation maps the native RDNA4 device, command-buffer, render-encoder,
compute-encoder and buffer classes. It contains no GFX10 ivar-offset or
pipeline-layout writes. Resource protection flags are not changed; protected
surfaces are skipped. The legacy rbdest loader and signal hooks are removed.
`HAO_RDNA4_SYNC_OFF` disables activation when present in WindowServer's
environment. Old v20 test variables do not bypass the activation checks.

The kernel driver and entire EFI payload remain byte-identical to the
already linked core candidate. The existing native-kernel proof therefore
applies without another privileged link run.

## Exact local inputs

First build the [core candidate](#build-from-a-fresh-source-checkout)
and complete its native exact-member link proof. The full-stack builder
requires that proof rather than treating a collection-tool exit code as proof.

Supply these source checkouts in separate directories; the commands below
only read them:

| Input | Tested commit |
|---|---|
| HAO Graphics Stacks | `53f7dde9b46e4d5c68b3c428cdb4bc2eec6ded3c` |
| HAO-X299 | `35ead8ba7fe2f8b02a2eaa63fcb4c60d5bb36a32` |
| HAO Patcher | `b3367205d7244fb4289a186cb487fea3f3a40235` |

Prepare the pinned read-only dependency checkouts once, outside the GPU
source. Keep the current public Graphics checkout for the new RDNA4 tools;
the older Graphics checkout below supplies only the reviewed shared engine.

```sh
mkdir -p "$RDNA4_WORK/inputs"
RDNA4_SYNC_GFX="$RDNA4_WORK/inputs/graphics-sync"
RDNA4_X299="$RDNA4_WORK/inputs/x299-renderbox"
RDNA4_HAO="$RDNA4_WORK/inputs/hao-patcher"
git clone --no-checkout https://github.com/kgp-macPro/HAO-Graphics-Stacks.git "$RDNA4_SYNC_GFX"
git -C "$RDNA4_SYNC_GFX" checkout --detach 53f7dde9b46e4d5c68b3c428cdb4bc2eec6ded3c
git clone --no-checkout https://github.com/kgp-macPro/HAO-X299.git "$RDNA4_X299"
git -C "$RDNA4_X299" checkout --detach 35ead8ba7fe2f8b02a2eaa63fcb4c60d5bb36a32
git clone --no-checkout https://github.com/lythka/hao-patcher.git "$RDNA4_HAO"
git -C "$RDNA4_HAO" checkout --detach b3367205d7244fb4289a186cb487fea3f3a40235
```

The builder checks the corrected RenderBox sources/profile, HAO Mach-O
editor and v20 source/shader inputs against their exact digests. The complete
toolchain and input identities are in the
local `component-record.json`. Public output identities are in the
[reference manifests](../tools/rdna4/references/full-manifest.json).

Use the locally supplied **v20** directory containing `Sources/amd_onequeue.m`,
`Sources/rs_copy_metallib.h`, `Upstream/LICENSE` and `Upstream/NOTICE.md`.
Obtain it from [proshkin2019's original v20 post](https://github.com/nullmoth/liberator/issues/88#issuecomment-8030911703)
and retain its complete notices; the builder verifies all four input digests.
Supply your own matched native 26B131 x86_64 dyld cache directory (including
all subcaches) and original RenderBox Resources directory. The extraction
stage validates native cache/image/shader identities. These Apple inputs are
not distributed in a source kit.

## Build both UI components

Set these paths to your retained inputs. Run as an ordinary user. The output
must be a new directory; previous builds are preserved. Xcode selection is
local to the invocation, with no global `xcode-select` change.

```sh
RDNA4_WORK="$HOME/HAO-RDNA4-26B131-trial"
RDNA4_SYNC_GFX="$RDNA4_WORK/inputs/graphics-sync"
RDNA4_X299="$RDNA4_WORK/inputs/x299-renderbox"
RDNA4_HAO="$RDNA4_WORK/inputs/hao-patcher"
RDNA4_V20='/path/to/Golden-Gate-RX6000-Graphics-Installer'
RDNA4_CACHE='/path/to/native-26B131/System/Library/dyld'
RDNA4_RESOURCES='/path/to/native-26B131/System/Library/PrivateFrameworks/RenderBox.framework/Versions/A/Resources'
RDNA4_DEVELOPER='/Applications/Xcode.app/Contents/Developer'
RDNA4_CLANG="$RDNA4_DEVELOPER/Toolchains/XcodeDefault.xctoolchain/usr/bin/clang"
RDNA4_SDK="$RDNA4_DEVELOPER/Platforms/MacOSX.platform/Developer/SDKs/MacOSX26.5.sdk"

python3.12 -I -B "$RDNA4_KIT/build_renderbox_full_sync.py" \
  --core "$RDNA4_WORK/candidate" \
  --gfx "$RDNA4_SYNC_GFX" --x299 "$RDNA4_X299" --hao "$RDNA4_HAO" \
  --kit "$RDNA4_V20" --cache "$RDNA4_CACHE" \
  --resources "$RDNA4_RESOURCES" \
  --clang "$RDNA4_CLANG" --sdk "$RDNA4_SDK" \
  --output "$RDNA4_WORK/full-stack"
```

The result contains the complete candidate and three separate overlays:

| Directory | Contents | Boundary |
|---|---|---|
| `candidate/payload/system/.../RenderBox.framework` | Complete signed native framework and scoped helper | System |
| `candidate/payload/data/Library/GPUBundles/...` | Full RDNA4 bundle with Full-Sync | Data |
| `system-first-overlay` | RenderBox, rbfix, native default.metallib, CodeResources | Four-file first install; matching native framework resources/symlinks required |
| `system-update-overlay` | RenderBox, rbfix, CodeResources | Three-file update; retains the exact native shader/resources |
| `data-sync-update` | Metal main executable, Full-Sync helper, CodeResources | Three-file update of this exact core RDNA4 bundle |

The first-install overlay has four files because Full-Sync is carried in the
**Data-volume Metal bundle**, rather than a fifth RenderBox file. Neither
System overlay is a substitute for the complete base framework.

## Offline verification

These commands use modeled objects, file/signature checks or the compiler's
CPU-only CLI. They neither load the RDNA4 driver nor open a GPU device.
The two matching full-stack builds independently compile/extract the UI
components against the same already-qualified core payload. This is distinct
from a physical driver test or a claim that every toolchain produces identical
kernel and driver binaries.

```sh
python3.12 -I -B "$RDNA4_KIT/check_candidate.py" \
  --candidate "$RDNA4_WORK/full-stack/candidate" \
  --report "$RDNA4_WORK/full-stack/candidate/recheck.json"

python3.12 -I -B "$RDNA4_KIT/test_renderbox_full_sync.py" \
  --components "$RDNA4_WORK/full-stack" \
  --clang "$RDNA4_CLANG" --sdk "$RDNA4_SDK" \
  --output "$RDNA4_WORK/ui-model-tests"

python3.12 -I -B "$RDNA4_KIT/test_sync_shaders.py" \
  --components "$RDNA4_WORK/full-stack" \
  --output "$RDNA4_WORK/copy-shader-tests"
```

For an independent rebuild, repeat the build command with a new output
`"$RDNA4_WORK/full-stack-rebuilt"`, then compare all bytes, permissions,
symlinks, carrier dependencies, original code and overlay identities:

```sh
python3.12 -I -B "$RDNA4_KIT/verify_full_stack.py" \
  --core "$RDNA4_WORK/candidate" \
  --components "$RDNA4_WORK/full-stack" \
  --rebuild "$RDNA4_WORK/full-stack-rebuilt" \
  --report "$RDNA4_WORK/full-stack-integration.json"
```

An additional negative test loads the actual two signed helpers into a
`fileproviderd`-named test program. A Metal-factory interposer counts calls
and returns nil, preventing real GPU access even if a scope regression occurs:

```sh
mkdir "$RDNA4_WORK/inactive-load-test"
DEVELOPER_DIR="$RDNA4_DEVELOPER" SDKROOT="$RDNA4_SDK" \
  "$RDNA4_CLANG" -arch x86_64 -isysroot "$RDNA4_SDK" \
  -mmacosx-version-min=26.0 -fno-objc-arc \
  -framework Foundation -framework Metal \
  "$RDNA4_KIT/rdna4_ui/tests/inactive_load.m" \
  -o "$RDNA4_WORK/inactive-load-test/fileproviderd"
"$RDNA4_WORK/inactive-load-test/fileproviderd" \
  "$RDNA4_WORK/full-stack/candidate/payload/data/Library/GPUBundles/AMDRadeonRDNA4MTLDriver.bundle/Contents/Frameworks/libHAORingSync.dylib" \
  "$RDNA4_WORK/full-stack/candidate/payload/system/System/Library/PrivateFrameworks/RenderBox.framework/Versions/A/rbfix.dylib"
```

Observed results in this workspace:

- 98-entry payload identical across two complete builds; 13 x86_64 Mach-O
  signatures and three strict signed outer bundles pass.
- 8,233 device/build/ownership cases for each guard, plus 20 process/widget/
  FileProvider scope cases. Queue, Managed flush, Scanout/Assembly copy,
  callback and wait-budget model checks pass.
- Both actual signed helpers load off scope with zero Metal-factory calls;
  neither the exported install entry point nor old v20 test variables activate them.
- Both Full-Sync copy shaders translate through the pinned upstream gfx1201
  native-draw compiler CLI. This does not establish a native gfx1200 result
  or physical Navi 44/Navi 48 correctness.
- Relative to the core payload, the only existing files changed are the
  Metal main executable (one dependency/signature edit) and its CodeResources.
  Additions are the Full-Sync dylib and complete System RenderBox framework.
  Kernel and EFI contents are unchanged.

## Hardware handoff and rollback boundary

**Stop before deployment.** This is an offline-verified source candidate, with no
automatic installer or machine-specific EFI/collection handoff yet. Test on
a separate RDNA4 machine/installation with its own verified fallback. A
first RX 9070 XT success would not establish results for all family members.

For the first test, record the physical PCI ID/revision, board, CPU,
display connection and intended `26B131` baseline. An existing Tahoe success
is useful context, not a Golden Gate result. Review that machine's HAO
boot/collection binding before installing this driver. The X299 and Z790
reference EFIs cannot be substituted for an arbitrary RDNA4 machine.

System changes must use the established native snapshot `--deploy` /
`--rollback` workflow with an explicit stable fallback. That transaction
does **not** undo a Data-volume GPU bundle, LaunchDaemons, `useIOP` preference
changes or EFI. These require their own recorded backup/restore steps before
any physical deployment. No such transaction has been executed by this kit.

Physical validation must establish active native RDNA4 services, rendered
pixels and compute readback, actual Scoped RenderBox/Full-Sync activation,
transparent Spotlight/Apps/Control Center and other UI, SDR/HDR, media,
display modes, sleep/wake and sustained stability. OpenCL and MPSGraph are
separate open tests. No current report claims full functionality or a
hardware-confirmed flicker fix on RDNA4.

## Sources, credits and distribution

- [Sunneva N. Mariu / RX4Darwin AMDRadeonRDNA4](https://github.com/RX4Darwin/AMDRadeonRDNA4):
  common RDNA4 driver, native Metal/runtime/display implementation and compiler
  route; retained BSD-3-Clause and dependency notices.
- [NullMoth / Liberator](https://github.com/nullmoth/liberator): the original
  RenderBox work on which our corrected scoped adaptation is based.
- [proshkin2019's v20 synchronization work](https://github.com/nullmoth/liberator/issues/88#issuecomment-8030911703):
  the upstream synchronization source and copy shader. Its original license
  and notices are retained in the local derived build.
- [HAO-X299 corrected scoped RenderBox profile](https://github.com/kgp-macPro/HAO-X299/blob/35ead8ba7fe2f8b02a2eaa63fcb4c60d5bb36a32/tools/renderbox/profiles/ScopedRenderBoxFix-FileProvider-20261220.m):
  UI/status/widget scope and the FileProvider early-load correction.
- [lythka / HAO](https://github.com/lythka/hao),
  [Acidanthera / Lilu](https://github.com/acidanthera/Lilu) and
  [MacKernelSDK](https://github.com/acidanthera/MacKernelSDK): Golden Gate and
  kernel/plugin foundations. Other upstream dependencies retain their notices.
- The new RDNA4 guards, class mapping/activation boundary, builder and
  verification tooling are original HAO integration under
  [LICENSE-HAO-MIT.txt](../tools/rdna4/LICENSE-HAO-MIT.txt).

The extracted Apple framework, shaders and generated System overlays remain
local. The v20 source, shader and derived helper also remain in local build
storage. This source publication contains the builders, original guard/test
files, pinned upstream patch, notices and reference manifests. It requires the
local upstream/Apple inputs and includes no extracted framework or generated
binary payload. No binary GitHub Release or automatic installer is claimed.
