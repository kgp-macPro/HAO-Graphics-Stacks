# Optional shared Navi 21 OpenCL and MPSGraph trial

**RX 6900 XT / Z370 full-sync result:** [galisrule reports flicker-free SDR](RX6900XT-FULL-SYNC-RESULT.md), Golden Gate `26B131`, XID **280278**, with **Reduce Transparency and Increase Contrast both off**. Geekbench 7.1.0 **Metal 138,539** and **OpenCL 119,209** each completed **11/11 valid workloads**; Metal render/compute, private-heap, MPSGraph and OpenCL readbacks passed. The tester reports **12/12 Metal files**, strict signatures and native/fallback verification, with the **24/24 OpenCL set and existing scoped RenderBox retained**. **HDR is untested; reported desktop sluggishness and startup display delay remain open.** The supplied manifest/helper hashes match our reference; the complete new installed Metal hash list and original benchmark files have not been supplied.

The compute-only and ring-only results below are earlier checkpoints. Use the linked full-sync report for the current RX 6900 XT visual result and open issues.

**Status: complete source candidate; MPSGraph physically tested on one RX 6800 XT and one RX 6900 XT.** This candidate derives from
[dogansan's RX 6800 XT PR #1](https://github.com/kgp-macPro/HAO-Graphics-Stacks/pull/1).
The original RX 6800 XT physical patch is documented by its exact input,
patch/sign block, and installed hashes. The shared variant builds a complete
11-file bundle from public source and locally obtained Apple inputs. Dogansan
tested that exact 11-file output on his `1002:73bf` RX 6800 XT. The source
candidate and remaining UI artifacts are documented here. Galisrule later
reported an [RX 6900 XT MPSGraph snapshot trial](../evidence/navi21-rx6900xt-mpsgraph-physical-20261223.json)
using the same 11-file output.
His physical Z790 result applies to `1002:73bf` with the exact Metal name
`AMD Radeon RX 6800 XT`, the hashes in his manifests, and his tested
snapshots. The shared MPSGraph helper below accepts effective AMD PCI IDs
`73bf`, `73af` and `73a5`; the OpenCL files have no runtime PCI guard. Neither
stage has **a physical result** on the RX 6800 or RX 6950 XT. The shared
MPSGraph variant has contributor-reported results on one RX 6800 XT and one
RX 6900 XT, both reporting `1002:73bf`. Original and effective IDs have not
yet been separately confirmed for the RX 6900 XT. The RX 6900 XT also has a
separate [physical OpenCL snapshot report](../evidence/navi21-rx6900xt-opencl-physical-20261223.json).
These compute results do not provide kernel binding, an EFI, a bootable image
or RenderBox.

The OpenCL part uses the 24-file `3425AMD` compiler and runtime set in the
PR. The [stager](../tools/stage_shared_navi21_compute.py) requires all 24
generated SHA-256 values to match dogansan's reference manifest exactly.
The MPSGraph part extracts the checked unsigned `25G342` X6000 MTL driver
from the pinned cache, verifies its SHA-256 and Mach-O UUID, adds the helper
dependency, and builds a new
helper from dogansan's source plus the repository's [shared Navi 21 PCI
guard](../tools/navi21_shared/Navi21DeviceGuard.m). It retains the exact
`26B131` MPSGraph image UUID and caller-offset checks from his source. The
three effective PCI IDs are a limited identity allowlist, not evidence that
all three cards pass Geekbench or render correctly.

A short Metal shader, compute or MPSGraph readback can pass while Geekbench 7
Metal still aborts on its first Background Blur workload. On the physical
Radeon VII, MPSGraph requested an incompatible Shared Placement Heap during
that workload; the [X299 MPSGraph correction](https://github.com/kgp-macPro/HAO-X299/blob/main/tools/mpsgraph-heap/README.md)
addressed that measured case. A matching Navi 21 crash stack is a reason to
test this separate MPSGraph candidate, not proof it will pass on another card.
The OpenCL compiler overlay addresses a different API and has its own build,
snapshot and benchmark result.

## RX 6800 XT physical trial

Dogansan built the shared source package, reviewed the live dry run, and
booted its overlay on Golden Gate `26B131` as snapshot XID `31866`, keeping
XID `20575` as fallback. His generated 11-file manifest matches all 11
hashes of our independently built offline output. The complete reported
[physical result and hashes](../evidence/navi21-shared-mpsgraph-physical-20261220.json)
are preserved here. The driver SHA-256 is
`9f791003efaeacac97f621f43d151f062f25493f659e225ac7f930d34695a64b`;
the helper is `3f9aaa7f7d23b7b5dd4b3805872a3db0bd2c5bdd0538a85864ab54e4aa187d5c`.
He reported Metal render and compute readback passing and Geekbench 7 Metal
`139,081` with all 11 workloads complete. Runtime logs showed the MPSGraph
Shared-to-Private heap conversion in Background Blur, Face Tracking and
Super Resolution. This qualifies the exact output on his RX 6800 XT; it
does not qualify the other Navi 21 IDs or long-uptime stability.

He also reported blinking on Control Center hover, moving black Dock patches,
Terminal tab-bar flicker, and reduced Finder context-menu vibrancy. The
post-install overlay changed only the X6000 MTL bundle, leaving RenderBox
and WindowServer in place. The physical result establishes the compute
path; it does not resolve those rendering artifacts.

**Physical source provenance:** an offline byte-for-byte replay of
dogansan's RX 6800 XT MPSGraph builder using our checked `25G342` X6000
bundle matched 10 of his 11 published bundle hashes, including his helper;
the signed driver differed. Our local input signature differed from his.
Dogansan identified the exact physical pre-patch input:
SHA-256 `912234c98c4414295ae029deb4ae0c45cbe4bca9b999ae50dff9a6da2c80b633`,
UUID `63247B66-C557-489F-E270-693E77CBFB56`. Our two replay inputs had
different bytes, so their output hashes do not contradict his patch record.
His installed driver is `3345adf37b0321b22c1a1d32d9e6a8ab602eca0239eb263cf6d5a5fb0b227e6e`
with UUID `028D05D7-FE5D-5A60-B8B1-D1F5BBEB197B`. The weak load command
was inserted without first stripping the existing ad-hoc signature; the
helper, driver and bundle were then signed on `26B131`. This input, exact
patch/sign sequence, installed hashes, and physical result are sufficient
to accept his source contribution. Users need no copy of that saved backup.
The shared helper is deliberately a different binary because its GPU guard
is different. Its builder writes a new local manifest and does not present
its hashes as dogansan's physically tested ones. The shared OpenCL builder,
by contrast, refuses to output a candidate unless all 24 reference hashes
match.

Two earlier direct replays narrowed the driver gap. The checked locally
signed input driver `4259a1fe…` produced driver `5a7f7af6…` (UUID
`88CEBA79-06CD-565E-A6D7-D3FF4002B1E5`). Replacing that input with the
re-extracted, unsigned `25G342` driver `e0d83761…` produced
`29863686…` (UUID `EDC4ACE8-153F-5610-9481-84F206FA69E9`). Both
replays matched the other 10 published files; neither matched dogansan's
physical driver `3345adf3…`. The original builder derives its new UUID
from all input bytes, including the existing signature. These direct
replays explain why a byte-for-byte comparison across different signed
inputs is not a useful portability gate.

The separate shared builder uses the verified unsigned cache extraction as
its driver input. In an offline A/B check, two differently signed input
bundles (`4259a1fe…` and `6f67cdbc…`) produced the same 11 output hashes.
This solves input-signature portability for the shared source candidate. The
result is a complete, signed 11-file MPSGraph bundle with its own matching
manifest, independent of dogansan's backup. The RX 6800 XT result qualifies
his hardware and exact output; the later RX 6900 XT report separately tests
that output on another physical card and board.

## RX 6900 XT physical MPSGraph snapshot trial

Galisrule reports running the same 11-file output on a Z370/i9-9900K with an
RX 6900 XT (`1002:73bf`) under `26B131`. The generated `source-record.json`
reported an exact match to the RX 6800 XT XID `31866` output; the live dry run
listed three writes and eight files already current. HAO patch
`hao-20261223-153630` booted as XID `201357`, with previous bootable XID
`124043` retained. Strict bundle signature verification and the installed
11/11 hash check passed. Metal shader compilation, pipeline creation and
1,024-word readback passed, as did MPS and MPSGraph 64×64 matrix
multiplication. Geekbench 7.1.0 Metal completed with score `138,665`, after
previously aborting in Background Blur. The UI flicker was about the same;
the reported shorter login black screen was not timed. See the
[contributor report and limits](../evidence/navi21-rx6900xt-mpsgraph-physical-20261223.json).

This is a **post-install MPSGraph compute result** on an already booting
Z370 system. The separate OpenCL trial is recorded below. Ring-sync, fresh
image/EFI, RenderBox behavior and long-uptime stability are not established
by the MPSGraph result.

## RX 6900 XT physical OpenCL snapshot trial

On the same Z370/RX 6900 XT installation, galisrule separately built the
OpenCL overlay from his verified `25G342` tree and cache. The builder
reported `24/24` reference hashes. HAO's dry run showed the exact 24
manifest paths: 23 new files and one OpenGL `CVMServer` replacement, with
no Metal-driver, RenderBox, kernel or EFI path. Patch `hao-20261223-163212`
booted as XID `203970`; the prior Metal snapshot XID `201357` was retained.
The installed OpenCL files matched 24/24, and the Metal bundle still passed
strict signature verification and its 11/11 installed hash check. OpenCL
1.2 compiled a source kernel and passed a 1,024-word readback. Geekbench
7.1.0 OpenCL completed all 11 workloads at score `121,447`, compared with
an earlier all-invalid score of zero. See the [reported evidence and
limits](../evidence/navi21-rx6900xt-opencl-physical-20261223.json).

The tester subsequently reported a Geekbench 7.1.0 Metal rerun on this
**combined** XID `203970`: all 11 workloads completed at score `136,904`,
versus `138,665` on the earlier MPSGraph-only snapshot. This verifies
completion after OpenCL, not a performance trend. Flicker was reported about
the same across compute snapshots without a controlled same-trigger comparison;
ring-sync was not applied **in this compute snapshot**. Galisrule later
[booted a separate exact-input ring-sync snapshot](../evidence/navi21-rx6900xt-ringsync-physical-26b131.json)
without a reported flicker improvement. The PDF also records that OpenCore DeviceProperties
had no GPU or audio-function ID override, while other spoof routes were not
checked. The OpenCL result is a post-install compute test, not a fresh Z370
image or scoped RenderBox test.

## Recreate the pinned donor tree and cache from a local installer

If the `25G342` OS cache was cleaned up, regenerate it and a **complete**
Tahoe donor tree from your own checked `InstallAssistant-25G342.pkg`. This
direct HAO unpack route uses the pinned Patcher source
`b3367205d7244fb4289a186cb487fea3f3a40235`; it does **not** use
`pipeline/make-on-mac`, a hardware-profile `release.json` or an image assembly.
The OpenCL builder needs on-disk files under both `OpenCL.framework` and
`OpenGL.framework`, plus two LaunchAgents, so a minimal Intel donor role is
not a sufficient `--donor-root`. HAO's full
[installer unpacker](https://github.com/lythka/hao-patcher/blob/b3367205d7244fb4289a186cb487fea3f3a40235/pipeline/unpack/README.md)
supplies those files under `tree/` and retains the rebuilt x86_64 OS cryptex
under `out/`. Use a new output directory with enough free space for the
unpacker's dry-run plan. These steps do not change the live Golden Gate System:

```sh
hao="$HOME/hao-patcher"                        # pinned HAO Patcher checkout
pkg="$HOME/Downloads/InstallAssistant-25G342.pkg" # change to your real path
unpack="$HOME/tahoe-25G342-compute-unpack-1"    # new, empty output directory
(
  set -e
  cd "$hao"
  test "$(git rev-parse HEAD)" = b3367205d7244fb4289a186cb487fea3f3a40235
  git diff --exit-code -- pipeline/unpack
  printf '%s  %s\n' 3d9551b7a18c1fa2f86e7002a132ec3db34d7915fa842cb1e890480b51be4ef3 "$pkg" | shasum -a 256 -c -
  python3.14 -I pipeline/unpack/unpack-installer --dry-run "$pkg" "$unpack"
  python3.14 -I pipeline/unpack/unpack-installer "$pkg" "$unpack"
)
```

The unpacker verifies the package contents against Apple's manifests and
leaves the full System payload under `"$unpack/tree"`. Keep its default
x86_64 cryptex reconstruction enabled. Copy the cache family from the
verified, read-only cryptex mount into a separate local folder:

```sh
cache="$unpack/os-cache"
cryptex_mount="$unpack/cryptex-mount"
(
  set -e
  mkdir -p "$cache" "$cryptex_mount"
  hdiutil attach -readonly -nobrowse -noverify -owners on \
    -mountpoint "$cryptex_mount" -imagekey diskimage-class=CRawDiskImage \
    "$unpack/out/cryptex-system-x86_64.img"
  trap 'hdiutil detach "$cryptex_mount" >/dev/null' EXIT
  cp "$cryptex_mount/System/Library/dyld/dyld_shared_cache_x86_64h"* "$cache/"
  cp "$cryptex_mount/System/Library/CoreServices/SystemVersion.plist" "$cache/"
)
(
  set -e
  printf '%s  %s\n' 70f759a58b6ada3ebeef6ab40c22a50100a534d01b67439f4feca18fd1098e8b "$cache/dyld_shared_cache_x86_64h" | shasum -a 256 -c -
  test "$(plutil -extract ProductBuildVersion raw -o - "$cache/SystemVersion.plist")" = 25G342
  test -f "$unpack/tree/System/Library/Frameworks/OpenGL.framework/Versions/A/Libraries/3425AMD/CVMCompiler"
  test -f "$unpack/tree/System/Library/Frameworks/OpenCL.framework/Versions/A/Libraries/AMDil.dylib"
  test -f "$unpack/tree/System/Library/LaunchAgents/com.apple.cvmsCompAgent3425AMD_x86_64.plist"
  test -f "$unpack/tree/System/Library/LaunchAgents/com.apple.cvmsCompAgent3425AMD_x86_64_1.plist"
  printf 'PASS: pinned cache and complete OpenCL donor inputs\n'
)
```

Use `donor="$unpack/tree"` and `cache="$unpack/os-cache"` in the OpenCL
commands below. MPSGraph needs the same cache and the separately checked,
signed X6000 input bundle already installed on the test system. Both
candidate builders still enforce their own pinned input and output checks.

## Build from your own matching Apple inputs

Run the commands on a development or test installation. The chosen output
directories must not exist. Inputs are obtained from your own Tahoe `25G342`
installer and `26B131` HAO workflow, with the public
[HAO Patcher](https://github.com/lythka/hao-patcher) source for the pinned
cache extractor; no Apple binaries are distributed here.
Check your card's original and effective PCI IDs, including any OpenCore
spoof. Complete the [GPU driver and BootKC route](AMD-KERNEL-PCI-BINDING.md)
and reach a visible, accelerated Golden Gate desktop before an optional
post-boot OpenCL or MPSGraph trial.

```sh
gfx="$HOME/HAO-Graphics-Stacks"      # your checkout
hao="$HOME/hao-patcher"               # pinned HAO Patcher checkout
donor="${donor:-$HOME/tahoe-25G342-root}"  # use unpack/tree if set above
cache="${cache:-$HOME/tahoe-25G342-cache}" # use unpack/os-cache if set above
py=/usr/local/lib/hao/python/bin/python3.12
opencl="$HOME/navi21-shared-opencl-1" # new directory

python3 -I -B "$gfx/tools/stage_shared_navi21_compute.py" \
  --component opencl --output "$opencl" \
  --donor-root "$donor" --cache "$cache" \
  --extractor "$hao/tools/cache-dylib/cache_dylib.py" --python "$py"
cat "$opencl/source-record.json"
cat "$opencl/overlay/manifest.json"
```

The OpenCL stage fails if its files differ from the 24 reference hashes.
For MPSGraph, use either the signed bundle from your checked `25G342`
five-bundle userspace candidate or the already MPSGraph-patched, signed
bundle on the booted `26B131` installation. The builder accepts exactly
those two file layouts and checks the unchanged resources. It then
re-extracts the main driver from the pinned `25G342` cache. The extracted
driver must have SHA-256 `e0d83761…` and UUID `63247B66-…`; the signature
on the input bundle does not determine the shared candidate's bytes. The
builder copies file bytes without inheriting the live bundle's
`UF_RESTRICTED` directory flags, which otherwise cause `EPERM` on `26B131`.

```sh
bundle=/System/Library/Extensions/AMDRadeonX6000MTLDriver.bundle # on the booted 26B131 test installation
clang="$(xcrun --find clang)"
sdk="$(xcrun --show-sdk-path)"
mps="$HOME/navi21-shared-mpsgraph-1" # new directory

python3 -I -B "$gfx/tools/stage_shared_navi21_compute.py" \
  --component mpsgraph --output "$mps" \
  --bundle "$bundle" --cache "$cache" \
  --extractor "$hao/tools/cache-dylib/cache_dylib.py" --python "$py" \
  --clang "$clang" --sdk "$sdk"
cat "$mps/source-record.json"
cat "$mps/overlay/manifest.json"
```

Both outputs contain Apple-derived files and must remain local. The build
script creates neither a snapshot nor an installed patch. On a booted
`26B131` test installation with a known bootable fallback, inspect the
11-file manifest and bind a new [native snapshot state](SNAPSHOT-ROLLBACK.md).
Replace the fallback placeholders with the actual Snapshot UUID/XID of your
verified bootable baseline:

```sh
snapshot="$gfx/tools/snapshots/snapshot.py"
mps_state="${mps}-snapshot"
fallback_uuid="REPLACE_WITH_YOUR_STABLE_SNAPSHOT_UUID"
fallback_xid=REPLACE_WITH_YOUR_STABLE_XID
sudo "$py" -I -B "$snapshot" --check --hao "$hao" \
  --overlay "$mps/overlay" --state "$mps_state" \
  --fallback-uuid "$fallback_uuid" --fallback-xid "$fallback_xid"
```

The native helper uses HAO's filesystem journal on an explicitly mounted
System volume and native UUID selection; it does not use HAO's live snapshot
backend or link a BootKC. It refuses kernel/EFI writes and verifies strict
signatures. If your baseline came from a previous native deployment, add
its `--inherit-state /path/to/previous-state` to the first check.
A [ring-sync trial](AMD-RINGSYNC-TRIAL.md) remains a separate stage on top
of the exact MPSGraph bundle. Only after the target Mac's plan lists the intended MTL
bundle files (the main driver, `libHAOMPSGraphHeap.dylib` and
`_CodeSignature/CodeResources` are the expected changes on an otherwise
matching ten-file base), apply the overlay
as a new, recoverable System snapshot and reboot into it. This is a
post-install test; it does not rebuild or write the installation image:

```sh
sudo "$py" -I -B "$snapshot" --deploy --state "$mps_state"
```

Record `deployed.json` and the new snapshot, then reboot. Verify the installed
bundle's strict signature and all eleven manifest hashes before running Metal
readback and Geekbench 7 Metal:

```sh
/usr/bin/codesign --verify --deep --strict --verbose=2 "$bundle"
"$py" -I -B "$snapshot" --verify --state "$mps_state"
python3 - "$mps/overlay/manifest.json" <<'PY'
import hashlib, json, pathlib, sys
files = json.load(open(sys.argv[1]))["files"]
wrong = []
for relative, metadata in sorted(files.items()):
    actual = hashlib.sha256((pathlib.Path("/") / relative).read_bytes()).hexdigest()
    if actual != metadata["sha256"]:
        wrong.append(relative)
        print("DIFF", relative, actual, metadata["sha256"])
if wrong or len(files) != 11:
    raise SystemExit("STOP: installed MPSGraph output does not match 11/11")
print("PASS: installed MPSGraph output 11/11")
PY
```

Keep OpenCL and MPSGraph in separate snapshots so their results remain
distinguishable. Confirm the Metal device name, OpenCL compile/readback,
Metal/MPSGraph workloads and UI behavior on each physical card; report
original/effective PCI ID, hashes and failures. The RX 6800 XT result applies
only when the generated output matches the physical reference hashes recorded
in `source-record.json`; other cards require their own physical tests.

## Separate OpenCL snapshot after the 24/24 source build

The OpenCL output above contains exactly 24 paths in the OpenCL/OpenGL
frameworks and two compiler LaunchAgents. It contains no X6000 Metal driver,
RenderBox, kernel extension or EFI file. On an already booted `26B131` test
installation, preserve the current working snapshot and backup, then inspect
the plan **after booting and testing the preceding Metal snapshot**. Set
the fallback to that verified snapshot's actual UUID/XID, not the earlier
pre-MPSGraph baseline. If it was deployed using the native command above,
retain its state with `--inherit-state "$mps_state"`:

```sh
diskutil apfs listSnapshots /
opencl_state="${opencl}-snapshot"
fallback_uuid="REPLACE_WITH_YOUR_VERIFIED_METAL_SNAPSHOT_UUID"
fallback_xid=REPLACE_WITH_YOUR_VERIFIED_METAL_XID
sudo "$py" -I -B "$snapshot" --check --hao "$hao" \
  --overlay "$opencl/overlay" --state "$opencl_state" \
  --fallback-uuid "$fallback_uuid" --fallback-xid "$fallback_xid" \
  --inherit-state "$mps_state"
```

The new overlay must account for all 24 OpenCL manifest paths as writes or
already current, with none deferred. The retained MPSGraph paths must match
the fallback and appear as already current there. They are carried into the
new candidate, not replaced with the old ten-file driver. If Metal was
installed with the historical HAO-live procedure rather than the native
helper, omit `--inherit-state` and keep that historical journal; the check
still refuses unrelated backing-volume differences.
Only after reviewing a matching plan and a recoverable fallback, apply the
OpenCL overlay as its **own** System snapshot:

```sh
sudo "$py" -I -B "$snapshot" --deploy --state "$opencl_state"
```

Record the native receipt and new snapshot, then reboot. Verify the 24 installed
files against the locally built manifest:

```sh
"$py" -I -B "$snapshot" --verify --state "$opencl_state"
python3 - "$opencl/overlay/manifest.json" <<'PY'
import hashlib, json, pathlib, sys
files = json.load(open(sys.argv[1]))["files"]
wrong = []
for relative, metadata in sorted(files.items()):
    actual = hashlib.sha256((pathlib.Path("/") / relative).read_bytes()).hexdigest()
    if actual != metadata["sha256"]:
        wrong.append(relative)
        print("DIFF", relative, actual, metadata["sha256"])
if wrong or len(files) != 24:
    raise SystemExit("STOP: installed OpenCL output does not match 24/24")
print("PASS: installed OpenCL output 24/24")
PY
```

Then test OpenCL compilation and readback and run Geekbench 7 **OpenCL** on
the target card. Report all workloads, failures, the active snapshot and
the previous snapshot separately from the Metal result. If the system still
boots but regresses, use `sudo "$py" -I -B "$snapshot" --rollback --state "$opencl_state"`
to select the recorded Metal fallback UUID. For the MPSGraph stage use
`--state "$mps_state"` instead. Keep both states and follow the
[native rollback guide](SNAPSHOT-ROLLBACK.md), including the compatible
maintenance/recovery route if the candidate cannot boot.

Radeon VII is a separate X5000/GFX9 implementation with its own
[MPSGraph source and physical result](https://github.com/kgp-macPro/HAO-X299/blob/main/tools/mpsgraph-heap/README.md).
