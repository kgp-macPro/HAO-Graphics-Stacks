# Family ring-sync source builds and snapshot trials on `26B131`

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
The older ring-only builds below are retained as offline input/history; do not install an intermediate when following the current full-sync route.

**Significant offline integration result:** six Intel HD/UHD/Iris families,
Polaris, Vega 10, shared Navi 21 and Navi 23 now have separately staged
ring-sync source candidates. All **10/10** outputs were rebuilt twice on the
Intel X299, matched file for file, passed strict code-signature verification
and gave the expected HAO local dry-run scope. [Full hashes](../evidence/family-ringsync-offline-26b131.json)
and [HAO dry-run results](../evidence/family-ringsync-hao-root-dryrun-26b131.json)
are published without Apple or license-encumbered binaries. **None of these
ten outputs has a hardware ring-sync result.** The separately built
[Radeon VII physical snapshot](AMD-RINGSYNC-TRIAL.md#radeon-vii-physical-result-december-23)
shows a strong but incomplete improvement. Dogansan's exact RX 6800 XT
MPSGraph variant is different from the shared family candidate; he now
[reports booting it](../evidence/navi21-z790-ringsync-physical-26b131.json)
with HDR active, Geekbench 7 Metal `132,877` and flicker still present.
The RX 6900 XT exact-input variant has a separate [offline 12/12 build](../evidence/navi21-rx6900xt-ringsync-offline-26b131.json)
on its already tested 11-file MPSGraph base. Galisrule subsequently
[reported a physical boot and passing compute tests](../evidence/navi21-rx6900xt-ringsync-physical-26b131.json),
but no flicker improvement; this does not qualify the generic ten-file carrier.

The upstream dual-surface tracking was published by
[proshkin2019 in the Liberator Community Kit](https://github.com/nullmoth/liberator/issues/88#issuecomment-7957288840).
The Kit is PolyForm Noncommercial 1.0.0. Its source, embedded Metal shader,
derived source/helper and Apple binaries stay in **local build storage**.
Read the Kit license and notices before use. The pinned ZIP and source file
hashes are in the [two physical-branch build guide](AMD-RINGSYNC-TRIAL.md).

## The two carriers

| Target | Hook class | Carrier and output | Expected overlay manifest SHA-256 |
| --- | --- | --- | --- |
| Ivy Bridge | `MTLIGAccelCommandBuffer` | RenderBox; first 5 / update 4 files | update `218ad00ba5ebb422df476e63b9d7ab5db80a33a41d8a527e3c8907b8a6f1463b` |
| Haswell | `MTLIGAccelCommandBuffer` | RenderBox; 5 / 4 | update `29863cbc94815e8b665f3feea825b5e1564b6e662148b1868c35a2d0fa98aba8` |
| Broadwell | `MTLIGAccelCommandBuffer` | RenderBox; 5 / 4 | update `47cdce0c47e6afcf43c2f0ba1cd2bad48bf37d4eb976956005cc138b5f8a256a` |
| Skylake | `MTLIGAccelCommandBuffer` | RenderBox; 5 / 4 | update `81521b50de6dcc6a4cd8504749ccb5b113d42e381e3cd4af61dcf2d85897394b` |
| Kaby/Coffee/Comet | `MTLIGAccelCommandBuffer` | RenderBox; 5 / 4 | update `291b4a273a9efb152376911b022055685f91b981d4f30689829450828382ac0f` |
| Ice Lake | `MTLIGAccelCommandBuffer` | RenderBox; 5 / 4 | update `cc62f52fe7ab5279e199d6ace6aeb5a0faff19d044631b85925082825e2158ab` |
| Polaris | `BronzeMtlCmdBuffer` | RenderBox; 5 / 4 | update `1a82b703af21d678de2c1d67ff5b5ed8bf5549d704ca19785ea4cf64e53c972f` |
| Vega 10 | `GFX9_MtlCmdBuffer` | X5000 Metal bundle; 3 files | `9078b315a7e478e9054fb557a0acb06abc989aa7d4c2d23716eb77f36d659aa5` |
| Shared Navi 21 | `GFX10_MtlCmdBuffer` | X6000 Metal bundle; 3 files | `9ed15bdd195dc1e31ef4684cde0cbf9e412c604374238c71374ce49eb576c62f` |
| Navi 23 `73ff` | `GFX10_MtlCmdBuffer` | X6000 Metal bundle; 3 files | `a11ab9acbc9f3fdc60b7d3e8603f272e83b2e2d31c073403209880781412c20f` |

The direct Metal route fits Vega 10 and the two Navi bundles. The Bronze
driver and the latest Kaby/Ice Metal programs have only 8 or 16 bytes of
header space, while a new long weak-dependency command requires 72. The
scoped RenderBox `rbfix.dylib` has exactly 64 bytes available for the short
`@loader_path/libHAORingSync.dylib` dependency. The RenderBox carrier signs
the helper, `rbfix.dylib` and complete framework; the GPU Metal driver stays
byte-identical. We use that carrier consistently across all six Intel
families and Polaris. It preserves the family's RenderBox GPU guard and
the 109-function `26B131` shader resource. The first-install overlay has
five files; the update omits `default.metallib` and has four. Code-signing
the full framework also changes its main `RenderBox` executable, so the
update correctly includes that file.

## Build from pinned local inputs

First build the family's exact GPU role and scoped RenderBox input using
[the Intel guide](INTEL-FAMILY-BUILD.md), [eight-role guide](OFFLINE-EXTENSIONS-ROLES.md),
or [Polaris/Vega guide](AMD-LEGACY-HAO-ROLE.md). Intel uses the six
`renderbox-overlay` outputs and their published manifest hashes. Polaris
must build its guarded `status` [RenderBox source](../stacks/POLARIS.md#separate-renderbox-source-candidate)
with `stage_amd_family_renderbox.py --build` before adding the carrier.
Check effective PCI IDs against the [parity matrix](STACK-PARITY-26B131.md);
unsupported Intel GT1/G1 models and research-only Xe cards are excluded.

Use the Golden Gate `26B131` System root for the **native** RenderBox
framework and Xcode 26.5 clang/SDK. The following variables name local
inputs; the output path must not exist. The checked HAO load-command editor,
Kit and role manifest are verified by the stagers. Run twice with independent
GPU roles and new output directories.

```sh
gfx=/path/to/HAO-Graphics-Stacks
hao=/path/to/pinned-HAO-source
kit=/path/to/Golden-Gate-27.3-Community-Kit-26C62
clang=/path/to/Xcode26.5/Toolchains/XcodeDefault.xctoolchain/usr/bin/clang
sdk=/path/to/Xcode26.5/Platforms/MacOSX.platform/Developer/SDKs/MacOSX26.5.sdk
py=/path/to/python3.12
family=kaby                     # choose exactly one family from the table
role=/path/to/that-family/HAO-extensions-role
rb=/path/to/that-family/renderbox-overlay
out=/path/to/new/local/ringsync-family-a

"$py" -B "$gfx/tools/stage_renderbox_ringsync_trial.py" \
  --family "$family" --role "$role" --renderbox-overlay "$rb" \
  --system-root / --kit "$kit" --hao "$hao" \
  --clang "$clang" --sdk "$sdk" --out "$out"
"$py" -B "$gfx/tools/check_renderbox_ringsync.py" \
  --record "$out/source-record.json" \
  --framework "$out/complete-framework/System/Library/PrivateFrameworks/RenderBox.framework" \
  --which output
```

Use that carrier command for **all six Intel families and Polaris**. For
the direct Metal carrier, the accepted `--family` values are
`vega10-687f`, `navi21-shared` and `navi23-73ff`. Choose the matching
offline role; the following example is for **shared Navi 21**:

```sh
family=navi21-shared
role=/path/to/that-family/HAO-extensions-role
out=/path/to/new/local/ringsync-family-a
"$py" -B "$gfx/tools/stage_family_ringsync_trial.py" \
  --family "$family" --role "$role" --kit "$kit" --hao "$hao" \
  --clang "$clang" --sdk "$sdk" --out "$out"
"$py" -B "$gfx/tools/check_ringsync_bundle.py" \
  --record "$out/source-record.json" \
  --bundle "$out/complete-bundle/System/Library/Extensions/AMDRadeonX6000MTLDriver.bundle" \
  --which output
```

Use `AMDRadeonX5000MTLDriver.bundle` for Vega 10. The shared Navi 21
build starts from the **ten-file offline GPU role**, not the physically
tested eleven-file MPSGraph installation. The RX 6800 XT and RX 6900 XT use
the separate [exact-input stager](AMD-RINGSYNC-TRIAL.md#build-on-an-intel-mac),
with `--model rx6900xt` for the latter. Do not replace their MPSGraph driver
with the shared-role output. The shared role's
input `AMDRadeonX6000MTLDriver` SHA-256 is
`4259a1fe7a9b6095319ac807932c057e0a1e70d40279a8b6591c7aff5307a850`.
The role uses pinned Tahoe `25G342` donor inputs as described in
[NAVI21.md](../stacks/NAVI21.md#shared-navi-21-offline-hao-extensions-role).
A different Tahoe installation may be used as the **build host**, but its
different-version files are not replacements for those donor inputs.

If the current card passes a small Metal compute readback but fails a full
Geekbench Metal run, investigate that failure before a ring-sync trial. The
[separate shared Navi 21 MPSGraph builder](NAVI21-COMPUTE-TRIAL.md)
accepts a verified ten-file `25G342` X6000 Metal bundle as input, extracts
its own checked driver from the pinned `25G342` cache and produces an
**eleven-file** candidate. That exact output has contributor-reported
physical Metal results on one RX 6800 XT and one RX 6900 XT; only the
RX 6800 XT ring-sync variant has a reported hardware boot so far. A
successful small readback or matching GPUCompiler hash
does not establish that the eleven Geekbench workloads will pass on another
card. If the MPSGraph trial is installed, do not apply this ten-file family
ring-sync output on top of it; the branches have different inputs.

After the second run, use
[`verify_family_ringsync_trials.py`](../tools/verify_family_ringsync_trials.py)
to compare all ten family pairs and re-check strict signatures. The
published evidence contains each output-file hash and first/update
manifest, not just the short table above. A different SDK or signature may
change bytes; investigate any file-level difference before a hardware test.

## Build a new system, then stage the GPU trial

Assemble a **board-specific** HAO image with the family's GPU role,
RenderBox source overlay, matching KDK, verified BootKC and EFI according
to that family's guide. Do not copy the X299 or Z790 EFI to another board.
The family ring-sync overlay is a separate userspace snapshot step after
the base system reaches a visible accelerated desktop. This avoids claiming
a successful BootKC from an offline userspace build. Keep the newly built
role's hash, the final BootKC member list and the initial boot result
separate from the ring-sync trial.

## Add ring-sync to an existing accelerated installation

**Before any apply**, check Golden Gate build `26B131`, effective GPU PCI ID,
the active snapshot and a known-good fallback. The installed base must
exactly match this family's source record and pass strict signature checks.
For a RenderBox carrier, run:

```sh
framework=/System/Library/PrivateFrameworks/RenderBox.framework
"$py" -B "$gfx/tools/check_renderbox_ringsync.py" \
  --record "$out/source-record.json" --framework "$framework" --which input
diskutil apfs listSnapshots /
snapshot="$gfx/tools/snapshots/snapshot.py"
state="${out}-snapshot"
fallback_uuid="REPLACE_WITH_YOUR_STABLE_SNAPSHOT_UUID"
fallback_xid=REPLACE_WITH_YOUR_STABLE_XID
sudo "$py" -I -B "$snapshot" --check --hao "$hao" \
  --overlay "$out/post-install-overlay" --state "$state" \
  --fallback-uuid "$fallback_uuid" --fallback-xid "$fallback_xid"
```

The dry run must show **four RenderBox paths**: `RenderBox`, `rbfix.dylib`,
`libHAORingSync.dylib` and `CodeResources`, with no GPU driver, shader
resource or kernel path. For a first scoped RenderBox install, use the
five-file `first-install-overlay` only after the base GPU and its RenderBox
guard are qualified on the card.

Use the [native snapshot guide](SNAPSHOT-ROLLBACK.md) to identify the actual
Snapshot UUID/XID. If the fallback is a previous native deployment, add its
`--inherit-state /path/to/previous-state` at the first check. For a first
RenderBox install, substitute `"$out/first-install-overlay"` in that command;
its new file scope is five paths, not four.

For a direct Metal carrier, run the exact input check and native check instead:

```sh
bundle=/System/Library/Extensions/AMDRadeonX6000MTLDriver.bundle
"$py" -B "$gfx/tools/check_ringsync_bundle.py" \
  --record "$out/source-record.json" --bundle "$bundle" --which input
diskutil apfs listSnapshots /
snapshot="$gfx/tools/snapshots/snapshot.py"
state="${out}-snapshot"
fallback_uuid="REPLACE_WITH_YOUR_STABLE_SNAPSHOT_UUID"
fallback_xid=REPLACE_WITH_YOUR_STABLE_XID
sudo "$py" -I -B "$snapshot" --check --hao "$hao" \
  --overlay "$out/overlay" --state "$state" \
  --fallback-uuid "$fallback_uuid" --fallback-xid "$fallback_xid"
```

Use the X5000 bundle for Vega 10. For shared Navi 21 or Navi 23, the dry run
must show **exactly these three X6000 paths** and no others:

```text
System/Library/Extensions/AMDRadeonX6000MTLDriver.bundle/Contents/MacOS/AMDRadeonX6000MTLDriver
System/Library/Extensions/AMDRadeonX6000MTLDriver.bundle/Contents/Frameworks/libHAORingSync.dylib
System/Library/Extensions/AMDRadeonX6000MTLDriver.bundle/Contents/_CodeSignature/CodeResources
```

The helper stages userspace files using HAO's filesystem journal on a mounted
System volume and selects native snapshot UUIDs. It does **not** use HAO's
live snapshot backend or link a BootKC. Kernel `.kext` paths are refused.

If the exact input check or dry-run scope fails, stop; do not force this
overlay. For a direct Metal carrier, first establish the published pinned
GPU role on a separate test installation, or develop and validate a distinct
exact-input branch from the installed base. The current family stager accepts
only the published role and cannot silently adapt its output to a different
installed driver. Once the tester
has a recoverable installation and the correct four- or three-file plan,
deploy the checked state:

```sh
sudo "$py" -I -B "$snapshot" --deploy --state "$state"
diskutil apfs listSnapshots /
```

**Reboot before judging the effect.** Then run
`"$py" -I -B "$snapshot" --verify --state "$state"`. Check the active snapshot,
the complete output with `--which output`, strict signature, WindowServer
hook log, DisplayPort/HDMI, Metal render/compute readback, Finder/Dock,
widgets, dynamic icons, Spotlight, AppleMonitorCenter and stability over
several restarts and the previous failure interval. Preserve the earlier
snapshot for recovery. A newly signed helper or `hao patch` success is not
a hardware acceleration or flicker result.

The ring-sync builder and patch procedure do not change SIP, authenticated
root, AMFI or OpenCore security settings. This native snapshot operation
requires SIP to allow unrestricted filesystem access (`0x2`) and
unauthenticated root (`0x800`), and the System volume must be writable and
unsealed. These are the existing HAO filesystem prerequisites, not extra
ring-sync settings. The helper checks them; do not change security settings
to force a failed input check or deployment. To undo the trial, use:

```sh
sudo "$py" -I -B "$snapshot" --rollback --state "$state"
```

It selects the fixed stable UUID without creating a replacement snapshot.
Follow the [native rollback guide](SNAPSHOT-ROLLBACK.md), including the
compatible maintenance path if the candidate cannot boot. Preserve the state
and stable snapshot throughout the test.

The X299's exact Radeon VII and dogansan's exact RX 6800 XT routes remain in
the [physical-branch guide](AMD-RINGSYNC-TRIAL.md). Neither branch should
receive a generic family overlay after its MPSGraph helper has been installed.
