# Build the Core Ultra 8086:7d67 / 26B131 candidate

**Existing HAO installation:** this remains the separate component/proof
route in the [Intel overview](INTEL-EXISTING-HAO.md#other-intel-families-and-separate-xe-ports),
not a six-family donor or Kaby upgrade. Reuse matching local inputs/outputs,
retain the exact 26B131 contract and observe the deployment stopping point
below. A working HAO desktop does not validate this new kernel/Data stack;
no generic in-place installer or hardware qualification is supplied here.

**Offline source candidate; all hardware tests OPEN.** These steps produce and
check local files. They do not install a driver, load a kext, modify an EFI,
change snapshots/boot selection or reboot. No Apple binaries are hosted here.
This is not a board-specific boot image or an in-place macOS updater.

## Exact target and version binding

Target: actual Intel `8086:7d67`, Golden Gate **27.2.1 / 26B131**, native Darwin
**27.2.0**. Do not infer this PCI ID from a Core Ultra 200S/200S Plus model name.
The candidate intentionally retains its 26B131 binding. In addition to input
checks, the kernel checks its exact native version, and Metal/Scoped RenderBox/
Full-Sync check the running OS. On another build they decline activation;
removing a build-script check does not enable them. **27.3/27.3.1 and later
builds are unqualified and not admitted.** Existing packages/references are unchanged.

The native kernel SHA-256 is:

```text
3c9317518535791503970fbec322b9bba70e91f3a233536205ccd77b047ffc83
```

This route uses pinned [WTLIntelGfx/XeGfx](https://github.com/watchthelight-labs/WTLIntelGfx/tree/ae3cc3e12f421e47b1c6edc77875bbd8aadf2b0f),
FreeBSD/i915, Intel Mesa ANV and the inherited Metal2Vulkan path. It is separate
from the [WhateverXe GG2 family](XE-LP-FAMILY-BUILD.md).

## Inputs

Use a native Intel x86_64 macOS build host, Python 3.12 and Xcode 26.5
(Apple clang 21, macOS 26.5 SDK). Reserve substantial working space for source,
LLVM tools and compiler builds. Run build stages as your ordinary user.
Only the separate private native-link checker uses sudo.

Prepare these existing local inputs without altering their contents:

| Input | Required contents |
| --- | --- |
| Graphics repository | This checkout, including the shared RDNA3 UI derivation/test fixtures. |
| X299 repository | Current HAO-X299 checkout containing the corrected scoped status/FileProvider source. |
| HAO Patcher | Checkout at `b3367205d7244fb4289a186cb487fea3f3a40235`; used only to extract the local native RenderBox carrier. |
| v20 Kit | Your own extracted Golden-Gate-RX6000-Graphics-Installer Kit. The four source/shader/license hashes are checked by `tools/metal_sync_engine.py`. |
| Native dyld cache | Complete 26B131 x86_64 dyld cache directory and subcaches; the extractor verifies its exact cache UUID and native RenderBox hash. |
| RenderBox resources | Original matching 26B131 `RenderBox.framework/Versions/A/Resources`; not another OS's shaders. |
| Native provider root | Offline 26B131 tree containing `System/Library/Kernels/kernel`, `System/Library/CoreServices/SystemVersion.plist` and the native graphics provider kexts under `System/Library/Extensions` (including their dependency closure). |
| Native reference KC | Existing offline native 26B131 collection for reading Apple KPI exports; its embedded kernel UUID must match the raw native kernel. |
| Native collection tools | Matching `kmutil` and `kcbuilder.dylib` from 26B131, kept together in a local directory. |

Provider inputs include the native IOPCIFamily, IOGraphicsFamily,
IOAcceleratorFamily2, IOSurface and AppleGraphicsControl dependencies requested
by the five source kexts. `prepare-kc` resolves declared dependencies from the
supplied tree and stops if one is absent. It copies whole outer kexts when a
provider is a nested plugin. Do not substitute Tahoe providers or installed
collections from another build.

## 1. Configure a new work directory

Edit the input paths below. `CORE_WORK` must not exist yet and must not overlap
an input tree. Paths may contain spaces. Keep the work directory for reports.

```sh
git clone https://github.com/kgp-macPro/HAO-Graphics-Stacks.git
cd HAO-Graphics-Stacks
PYTHON=python3.12
CORE_WORK="$PWD/../core-ultra-7d67-work"
XCODE_DEV="/path/to/Xcode.app/Contents/Developer"
X299_SOURCE="/path/to/HAO-X299"
HAO_SOURCE="/path/to/pinned/hao-patcher"
V20_KIT="/path/to/Golden-Gate-RX6000-Graphics-Installer"
NATIVE_CACHE="/path/to/26B131/System/Library/dyld"
RB_RESOURCES="/path/to/26B131/RenderBox.framework/Versions/A/Resources"
NATIVE_ROOT="/path/to/offline-26B131-root"
NATIVE_KC="/path/to/native-26B131/BootKernelExtensions.kc"
KC_TOOLS="/path/to/26B131-collection-tools"

"$PYTHON" -I -B tools/core_ultra/build.py configure \
  --work "$CORE_WORK" \
  --developer "$XCODE_DEV" \
  --sdk "$XCODE_DEV/Platforms/MacOSX.platform/Developer/SDKs/MacOSX26.5.sdk" \
  --x299 "$X299_SOURCE" --hao "$HAO_SOURCE" --kit "$V20_KIT" \
  --cache "$NATIVE_CACHE" --resources "$RB_RESOURCES" \
  --native-root "$NATIVE_ROOT" --native-kc "$NATIVE_KC" --kc-tools "$KC_TOOLS"
```

The HAO checkout is read, not patched. A clean separate pinned checkout can be
created with `git clone https://github.com/lythka/hao-patcher.git` followed by
`git -C hao-patcher checkout --detach b3367205d7244fb4289a186cb487fea3f3a40235`.
Do not change a checkout holding your existing work just to select this pin.

## 2. Fetch and build

The fetch stage pins every source revision from [sources.json](../tools/core_ultra/sources.json),
checks archive hashes from [archives.json](../tools/core_ultra/archives.json)
and applies the published source patches. LLVM 20/MacPorts and Rust tools
remain inside the new work directory; no Homebrew/MacPorts/system installation
is performed. Cargo uses the pinned lockfile and a private Cargo home.

Run each command only after the previous one passes:

```sh
"$PYTHON" -I -B tools/core_ultra/build.py fetch --work "$CORE_WORK"
"$PYTHON" -I -B tools/core_ultra/build.py tools --work "$CORE_WORK"
"$PYTHON" -I -B tools/core_ultra/build.py kernel --work "$CORE_WORK"
"$PYTHON" -I -B tools/core_ultra/build.py userspace --work "$CORE_WORK"
"$PYTHON" -I -B tools/core_ultra/build.py ui --work "$CORE_WORK"
"$PYTHON" -I -B tools/core_ultra/build.py package --work "$CORE_WORK"
"$PYTHON" -I -B tools/core_ultra/build.py test --work "$CORE_WORK"
"$PYTHON" -I -B tools/core_ultra/build.py check --work "$CORE_WORK"
```

Logs are in `$CORE_WORK/logs`; a failed stage identifies its log. Preserve the
failed work directory for diagnosis rather than overwriting existing results.
Optional configure-time `--source-cache` and `--archive-cache` inputs accelerate
repeat builds. Source-cache entries are named as in `sources.json`; they are
read through Git object alternates and must be retained for that build.

The CPU ANV tests create temporary POSIX shared memory. An execution environment
that denies `shm_open` can cause `VK_ERROR_MEMORY_MAP_FAILED`; permit temporary
shared memory for that CPU test instead of changing the driver or using sudo.
The isolated test model aborts on physical `IOServiceOpen` and the probe does not
submit GPU work. It is excluded from the install payload.

## 3. Link the exact outputs into private native collections

```sh
"$PYTHON" -I -B tools/core_ultra/build.py prepare-kc --work "$CORE_WORK"
sudo "$PYTHON" -I -B "$CORE_WORK/kc-proof/CHECK-PRIVATE-KC.py"
```

Use an absolute Python path with sudo if your shell's Python is not visible to
root. This checker changes ownership only in its pinned private copy; Apple's
collection builder otherwise may silently omit unowned kexts. Exit zero alone
is not enough: every expected member UUID must match the actual collection.
The checker tests **firmware** and **panel** alternatives separately and writes
`kc-proof/exact-kc-root.json`. It never loads those collections or selects them
for boot. Preserve a completed proof; do not rerun it over its output folders.

## Outputs and stopping point

| Local output | Purpose |
| --- | --- |
| `candidate/payload/kernel` | XeGfx, XeGfxAccel, XeGfxAGDC and XeGfxIntelFB firmware-display candidate. |
| `candidate/payload/optional-panel` | NMIntelFB alternative; never combine both framebuffer candidates. |
| `candidate/payload/data/Library/GPUBundles/HAOWTLMetal.bundle` | Metal carrier plus mandatory Full-Sync and closed runtime compiler/ANV dependency tree. Data placement is the inherited third-party GPU-bundle discovery route, not a system Apple Metal bundle replacement. |
| `candidate/payload/system/System/Library/PrivateFrameworks/RenderBox.framework` | Locally reconstructed native carrier and corrected scoped status/FileProvider helper. |
| `candidate/manifest.json`, `candidate/runtime-closure.json` | This build's complete inventory, signatures/dependency identities and evidence. |
| `out/final-check.json`, `kc-proof/exact-kc-root.json` | Package/CPU checks and exact native collection proof. |

**Stop here before physical deployment.** No board-specific Z890 assembly,
EFI, bootable image or tested installation procedure is supplied. The package
is a complete offline component candidate, not proof of an accelerated desktop.
A physical trial still needs the actual board's HAO kernel/collection/EFI
integration and a preserved fallback. Existing six-family Intel, GG1/GG2 and
AMD packages are not replaced by this route.

## What the port changes

The source patches keep the upstream i915/XNU foundation and add a concrete
26B131/7d67 contract. Real GT, engine and store probe stages must pass before
claiming the device. The accelerator publishes a separate versioned backend
token only after its start path succeeds. Those tokens report initialization,
not display correctness or hardware qualification.

The Metal classes are renamed from NVMTL to **HAOWTL** to avoid process-global
Objective-C collisions. The carrier requires the actual qualified service;
NVIDIA-specific codec/ANGLE, legacy OpenGL vblank and global environment/config
constructors remain inactive. A rejected ARC initialization performs basic
superclass initialization before returning nil, avoiding an uninitialized
Metal-device destruction path.

Full-Sync is an explicit strong `LC_LOAD_DYLIB` dependency of the carrier.
It uses the reviewed v20 queue, SDR/HDR ring and Managed-range mechanisms via
the HAO public-Metal adaptation, without AMD-private protection/layout writes.
Scoped RenderBox retains the corrected status/FileProvider scope and selects
only the qualified HAOWTL device. Neither component is claimed active on real
hardware by an offline test.

Mesa/libdrm/LLVM runtime libraries are relocated to a closed sibling dependency
tree. The ICD JSON is a bundle resource rather than an unsigned file placed in
its code directory. The CPU noop simulator is a test-only artifact outside the
payload. Firmware, Apple inputs and embedded Kit shaders remain local.

## Evidence and remaining work

See the [dated evidence](../evidence/core-ultra-7d67-26b131.json) and
[source references](../tools/core_ultra/references/). Native linking, signatures,
CPU models, real Full-Sync AIR translation and simulated ANV pipeline compilation
are offline checks. The simulated device name is not a physical GPU result.
Actual acceleration/Metal readback, WindowServer activation, connectors/modeset,
HDR, sleep/wake, video, MPSGraph/OpenCL and performance are **all OPEN**.
No reproducible bit-for-bit match across build directories is claimed merely
because the sources and build tools are pinned.

## Credits and licenses

Primary driver credit: **watchthelight / WTLIntelGfx/XeGfx**, FreeBSD/i915 and
Intel contributors. The inherited NullMoth carrier/display work, steelbrain's
Metal2Vulkan, Mesa/ANV/libdrm, Khronos, LLVM/Rust/MacPorts, NVIDIA header authors,
lythka/HAO, vit9696/Acidanthera, NullMoth/RenderBox and proshkin2019/Full-Sync
retain their component attribution and licenses. KGP/Codex implemented this
HAO port and offline verification. See [retained licensing boundaries](../tools/core_ultra/NOTICE.md).
