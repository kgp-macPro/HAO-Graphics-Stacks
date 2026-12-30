# Christmas breakthrough: transparent Glass on Radeon VII and full-sync family candidates

**Existing Intel installations:** HD 630 and HD 5500 owners should first use
the [existing-HAO continuation](INTEL-EXISTING-HAO.md). It distinguishes a
missing base GPU/compiler path from this userspace update. Intel Scoped
RenderBox and final Full-Sync are deployed together; “first install” below
refers to the framework, not the OS. No earlier ring-only install is needed.

**Navi 10 RX 5700/5700 XT (`1002:731f`):** the separate [complete candidate guide](NAVI10-731F-BUILD.md)
now builds the matching role, Scoped RenderBox and final GFX10 Full-Sync twice.
Offline checks pass; all hardware tests are open. This additive target does
not change the thirteen original December 24 output references.

**Navi 23 user-report follow-up:** [bliss95 reports a flicker-free B360 /
i5-8400 / RX 6600 XT desktop](DECEMBER-27-NAVI23-B360-USER-REPORT.md) on `26B131`,
with Scoped RenderBox and his external `amd_onequeue` / `73ff`-guarded MPSGraph
variant. He supplied 11 Metal / 7 RenderBox hashes, weak-dependency output and
GFX10 activation (`wait_mode=2`, `wait_us=25000`). The full compiler hash and
eight common stock hashes match. The local layout differs from our generic
reference; the log marker does not establish complete source/behavioral
identity. This remains a contributor hardware report. No change to our
Full-Sync code, reference hashes or historical build counts follows.

**December 27 Iris Xe extension:** the separate [Tiger Lake 8086:9a49 guide](IRIS-XE-9A49-BUILD.md)
now supplies its kernel port, complete Xe stack, scoped RenderBox and final
Full-Sync carrier. This new offline candidate is outside the 13 historical
outputs below and has no physical Xe flicker/Metal result yet.


**December 25 HDR follow-up:** on the physical X299/Radeon VII, the owner now reports **artifact-free HDR/SDR switching with original RadeonBoost enabled**. Disabling only `LGUltraWide.kext` in the EFI restores the monitor's 384-byte HDR-capable EDID, replacing the old 256-byte no-HDR override. System XID **972053**, scoped RenderBox and full-sync remain unchanged; no new System snapshot was created. [Evidence, build and existing-EFI instructions](RADEON-VII-HDR.md). This is specific to the tested LG 34WK95U-W (macOS display name: LG HDR 5K); dogansan's RX 6800 XT HDR artifacts remain open and galisrule's RX 6900 XT HDR remains untested.

**December 24, 2026:** the physical X299/Radeon VII owner reports Spotlight,
Apps, AppleMonitorCenter and Magic EFI Plus flicker-free on Golden Gate
`26B131`, with **Reduce Transparency and Increase Contrast both off**. Those
settings were also read back as off. [Video demonstration](https://youtu.be/85fCpgX5zas).
The earlier scoped RenderBox is unchanged. The new clean snapshot is XID
`972053`; the stable scoped-RenderBox-plus-earlier-ring-sync fallback is
`925717`. The new snapshot has its own uptime record.

The full installed inventory and signatures passed, including **12/12 Metal
bundle files**. Metal render/compute, private-heap, MPSGraph and OpenCL
readback passed. The documented raw shared-heap negative reproducer was
rejected by Metal as expected. Geekbench reruns, longer uptime and repeated
boot are separate checks. The video was inspected through overview samples
and a focused Apps comparison, not an exhaustive 60-fps flicker measurement.
[Physical evidence](../evidence/radeonvii-christmas-metal-sync-physical-26b131.json).

**New independent SDR hardware report — December 24:** [dogansan reports a flicker-free SDR desktop on Z790/Gigabyte RX 6800 XT](DECEMBER-24-RX6800XT-SDR.md), Golden Gate `26B131`, XID **62987**, with **Reduce Transparency off** and Geekbench 7 Metal **133,000**. **HDR remains open:** dynamic black boxes move with the cursor. All **12/12 supplied installed hashes** and the overlay manifest now match our published reference, including the retained MPSGraph helper. Native snapshot/fallback verification, strict-signature output and the active WindowServer synchronization line have been supplied by the tester. The benchmark file, fresh OpenCL/RenderBox hash lists and longer-uptime checks remain separate evidence.

**RX 6900 XT / Z370 full-sync result:** [galisrule reports flicker-free SDR](RX6900XT-FULL-SYNC-RESULT.md), Golden Gate `26B131`, XID **280278**, with **Reduce Transparency and Increase Contrast both off**. Geekbench 7.1.0 **Metal 138,539** and **OpenCL 119,209** each completed **11/11 valid workloads**; Metal render/compute, private-heap, MPSGraph and OpenCL readbacks passed. The tester reports **12/12 Metal files**, strict signatures and native/fallback verification, with the **24/24 OpenCL set and existing scoped RenderBox retained**. **HDR is untested; reported desktop sluggishness and startup display delay remain open.** The supplied manifest/helper hashes match our reference; the complete new installed Metal hash list and original benchmark files have not been supplied.

## What changed and who developed it

The breakthrough came with our HAO adaptation of
**[proshkin2019's v20 Metal/ring-sync package](https://github.com/nullmoth/liberator/issues/88#issuecomment-8030911703)**,
published in the [NullMoth/Liberator](https://github.com/nullmoth/liberator)
discussion. The Metal source in that package is byte-identical to the earlier
Community Kit. The successful HAO change combines its relevant mechanisms;
it is not a claim that v20 introduced a different ring-copy algorithm:

1. One shared Metal command queue per device in WindowServer.
2. Separate SDR `CoreDisplay Scanout` and HDR `CoreDisplay Assembly` rings,
   including the clear/discard tracking from upstream.
3. Managed-buffer notification at command-buffer commit.
4. Bounded completed waiting, capped at **25 ms** per upstream wait policy.

The constructor is restricted to **WindowServer**, with an explicit opt-in
for isolated test programs. GFX10 resource-list and PSO repairs retain their
exact runtime layout guards; GFX10 offsets are not used on GFX9, Bronze or
Intel. Intel class names were checked in all six pinned Metal driver images.
Optional newer queue factories are not required on older Intel/Bronze drivers.

This carries the complete **successful HAO synchronization combination** into
each candidate. It does not import the stock installer's rbdest, VectorKit,
signal-handler or A2X runtime patches. Existing HAO MPSGraph helpers, scoped
RenderBox GPU guards and shader resources remain separate. No boot-policy,
EFI or kernel-collection changes are made by these builders.

The earlier Radeon VII ring-only port improved some surfaces but left
Spotlight/Apps flicker. The new combination passes the owner's visual test;
that does not isolate one internal mechanism as the sole cause.

## Targets and carriers

All **13/13** candidates were built independently twice on the Intel X299,
without an M1. Complete hashes, modes, symlinks, strict signatures and overlay
scope matched. All ten family role-to-final build routes were also exercised
and reproduced those same outputs. [Offline HAO scope checks](../evidence/christmas-metal-sync-offline-scope-26b131.json)
account for every manifest path; they are not active-System or boot results.
**Radeon VII, dogansan's RX 6800 XT/Z790 and galisrule's RX 6900 XT/Z370
have separate full-sync hardware results.** Dogansan's follow-up supplies **12/12 installed hashes
and the overlay manifest matching the published `rx6800xt-mpsgraph` output**.
He also supplied native snapshot/fallback verification, strict-signature
and active WindowServer synchronization output. HDR artifacts remain open;
benchmark files, fresh OpenCL/RenderBox hash lists and sustained stability
are separate evidence, not implied by this hash comparison.
Galisrule's [RX 6900 XT result](RX6900XT-FULL-SYNC-RESULT.md) adds SDR success,
Metal/OpenCL readbacks and completed benchmarks; HDR is untested and reported
sluggishness remains open. His 12/12/native/signature checks are supplied
output; the manifest/helper hashes match, with a complete new installed
Metal hash list pending. The other ten outputs, including `navi21-shared`,
await their own full-sync hardware tests. Older compute/ring-only results
do not qualify those new outputs. [All output locks](../evidence/christmas-metal-sync-offline-26b131.json).

| Target string | GPU family / baseline | Carrier | Update paths | Full-sync hardware result |
| --- | --- | --- | --- | --- |
| `ivybridge` | Ivy Bridge HD 4000 | scoped RenderBox | 4 (first install 5) | Not yet tested |
| `haswell` | Haswell HD/Iris | scoped RenderBox | 4 (first install 5) | Not yet tested |
| `broadwell` | Broadwell HD/Iris | scoped RenderBox | 4 (first install 5) | Not yet tested |
| `skylake` | Skylake HD/Iris | scoped RenderBox | 4 (first install 5) | Not yet tested |
| `kaby` | Kaby/Coffee/Comet HD/UHD/Iris | scoped RenderBox | 4 (first install 5) | Not yet tested |
| `ice` | Ice Lake Iris Plus | scoped RenderBox | 4 (first install 5) | Not yet tested |
| `polaris-67xx` | Polaris selected 67xx | scoped RenderBox | 4 (first install 5) | Not yet tested |
| `vega10-687f` | Vega 10 687f | Metal bundle | 3 | Not yet tested |
| `navi21-shared` | Shared Navi 21 role | Metal bundle | 3 | Not yet tested |
| `navi23-73ff` | Navi 23 73ff | Metal bundle | 3 | Exact generic output not hardware-matched; [bliss95 reports flicker-free B360/RX 6600 XT operation with Scoped RenderBox and a separate synchronization/MPSGraph configuration](DECEMBER-27-NAVI23-B360-USER-REPORT.md) |
| `radeonvii` | Radeon VII (MPSGraph) | Metal bundle | 3 | Radeon VII XID 972053, 12/12; [owner reports artifact-free HDR/SDR switching](RADEON-VII-HDR.md) after separate EFI EDID correction, original RadeonBoost retained |
| `rx6800xt-mpsgraph` | RX 6800 XT (dogansan MPSGraph) | Metal bundle | 3 | [Reported SDR flicker-free](DECEMBER-24-RX6800XT-SDR.md), XID 62987, Metal 133,000; supplied 12/12 hashes and manifest match, native/signature/activation checks supplied; HDR artifacts open |
| `rx6900xt-mpsgraph` | RX 6900 XT (galisrule MPSGraph) | Metal bundle | 3 | [Reported SDR flicker-free](RX6900XT-FULL-SYNC-RESULT.md), XID 280278; Metal 138,539 / OpenCL 119,209, 11/11 each; 12/12/native/signature checks reported, manifest/helper hashes match; HDR untested, sluggishness open |

### Expected final overlay hashes

| Target | Update manifest SHA-256 | First-install manifest SHA-256 |
| --- | --- | --- |
| `ivybridge` | `51f31edefb9d5cb146ffc8f36805e7dde4f6ec7d33bcf338f392220899690d1f` | `e5cf5e936325a357be6b24db7de019a79f223b941f8b3e64ae68df8424a02875` |
| `haswell` | `5600cff69aa4b5fcbd157eb6f6a46a45a9ab70b284ecc4fbe73b97b91cc9f512` | `3766222e5442e3a63dc6fb8138bd2d26e89960883ec34a78e20c4dca77f9e60d` |
| `broadwell` | `be4ea142d4fca3c6bf919eda658444b5d0d6850015228e1cf71f27fc6b351bff` | `a902bbacf924c77908bc92b05ae263cfcefb2bf0052e5f5652beb1a4b9f866f3` |
| `skylake` | `56328f87815a8b07c301d23ff495240f3957abbf23cd39391a0a766179bb6e69` | `e25f92d2a7cd2f397ce636c37624cc075a258aa4fa3078e7d95b0529fe1c4edc` |
| `kaby` | `b8c8e0f44f0f57eae50dab2088c03ee27b851a39ec965e77f8ffe7a2b4245eb6` | `1349957ed1164d747e28392571a87eb0ab419d40b2f9c5217305d201e3aebca9` |
| `ice` | `9a8450537524dbeb0dd1bc4cde245f9a582f1e853c0af10fbca352b23ed0847a` | `b6b139a38d13c33813ecc5042d6adfbd89913f72f9a6d6ef83eb1594c21c774e` |
| `polaris-67xx` | `c4bfe67aa319e41225c817562b5f13f9d19f8b514b90af21c9be99607cce6eee` | `8a40bc90fa9d0a42665adcfc8a1fec33fa67bac7298f25dc6b2b432abacf9c55` |
| `vega10-687f` | `4bdede00d030d692668d9348e83a713959d629fc8368a647cd736aa2eae7a871` | Same three-file overlay |
| `navi21-shared` | `b3a30896ef08fd65709a76a7ac1dab5744bf1714732939d8d7e7b1ee3ab393c2` | Same three-file overlay |
| `navi23-73ff` | `39f161ab962b3fa5f09efe85e26addd845786693d1b97ed6f70ad8ca4f603434` | Same three-file overlay |
| `radeonvii` | `60434dee9f4194d881eba9d7ae5fea4c43747b17b904a100e834cecd18f48517` | Same three-file overlay |
| `rx6800xt-mpsgraph` | `d8e2364bdcc38ee52b67722cf768a5242be6cc1f22d3e547faee6c0ca532f6a5` | Same three-file overlay |
| `rx6900xt-mpsgraph` | `43861becae32836452d813daa733144adba76d06889911f3c809f18063c1b2df` | Same three-file overlay |

For Intel and Polaris the existing scoped RenderBox helper carries the new
library because the Metal driver lacks header padding. Its Metal driver
remains byte-identical. Direct AMD carriers replace the existing helper at
the same dependency path and re-sign the bundle; executable `__text` and
load dependencies are unchanged. The old and new ring engines are not stacked.

The shared Navi 21 and Navi 23 family rows start from their pinned offline
roles. They do not silently add the separate MPSGraph/OpenCL compute overlays.
Use the **rx6800xt-mpsgraph** or **rx6900xt-mpsgraph** branch for those exact
12-file installations. Their existing MPSGraph helper remains byte-identical.
Do not reapply an older eleven-file MPSGraph overlay after this upgrade: that
would replace the driver/signature with the earlier configuration. Verify the
retained MPSGraph helper and separate OpenCL manifest instead.

GPU PCI allowlists and exclusions remain those of the [card index](../README.md#graphics-cards-and-test-status)
and [family matrix](STACK-PARITY-26B131.md). In particular HD 510/610 and other
excluded GT1/G1 models are not added. UHD 770, Core Ultra 200S/200S Plus, and
unsupported AMD research targets do not gain a usable macOS driver from this
userspace update.

## Inputs and tools

Use Intel-capable Xcode **26.5 clang/SDK**, macOS signing tools and Python 3.12
or later. Apple inputs remain the pinned donors in the family guides,
including Tahoe `25G342` where specified. A newer build host is not a
replacement donor. Native RenderBox input must be Golden Gate **26B131**.

Two small upstream source archives are explicit build inputs:

- `basekit`: the [original Community Kit](https://github.com/nullmoth/liberator/issues/88#issuecomment-7957288840),
  checked by the existing ring-input builders. It creates a reproducible
  **offline intermediate**, never an installation step.
- `kit`: the [v20 installer source archive](https://github.com/user-attachments/files/36805730/Golden-Gate-RX6000-Graphics-Installer-v20.zip),
  extracted as data. **Do not run install.sh.** The full-sync builder uses
  only the pinned Metal source, embedded copy-shader header, license and notice.

ZIP packaging may differ; extracted content hashes are authoritative. The
v20 wrapper downloaded for this test had SHA-256
`1da092bbb4c9a949f69effc03ab7f7929ddb432f19c3c43fffb2d8dd20caae3a`.
[`metal_sync_engine.py`](../tools/metal_sync_engine.py) pins all four required
content hashes. Its generated source, embedded shader, derived helper and
Apple binaries stay in **local build storage**, under the upstream PolyForm
Noncommercial terms. This repository publishes transformations, hashes and
instructions; it does not redistribute those payloads.

## Fresh family build: GPU role to final synchronization output

First build the family's GPU role and scoped RenderBox as described in the
[Intel guide](INTEL-FAMILY-BUILD.md), [AMD role guide](AMD-LEGACY-HAO-ROLE.md)
or [offline role guide](OFFLINE-EXTENSIONS-ROLES.md). Record the role and
manifest hashes. Board EFI, BootKC and an accelerated visible desktop are
separate prerequisites; this userspace builder does not create them.

Set the paths to your own local inputs. Output must be a **new directory**:

```sh
gfx=/path/to/HAO-Graphics-Stacks
hao=/path/to/pinned-hao-source
py=/usr/local/lib/hao/python/bin/python3.12
basekit=/path/to/Golden-Gate-27.3-Community-Kit-26C62
kit=/path/to/Golden-Gate-RX6000-Graphics-Installer
clang=/path/to/Xcode26.5/Toolchains/XcodeDefault.xctoolchain/usr/bin/clang
sdk=/path/to/Xcode26.5/Platforms/MacOSX.platform/Developer/SDKs/MacOSX.sdk
family=kaby
role=/path/to/that-family/HAO-extensions-role
rb=/path/to/that-family/renderbox-overlay
out="$HOME/hao-full-sync-kaby-1"

"$py" -I -B "$gfx/tools/build_family_metal_sync.py" \
  --family "$family" --role "$role" --renderbox-overlay "$rb" \
  --system-root / --base-kit "$basekit" --kit "$kit" --hao "$hao" \
  --clang "$clang" --sdk "$sdk" --out "$out"
```

Use this form for all six Intel families and `polaris-67xx`. For
`vega10-687f`, `navi21-shared` or `navi23-73ff`, use the same command **without**
`--renderbox-overlay` and `--system-root`. Select the exact family role.
The wrapper builds and verifies the legacy input locally, replaces its
helper with the full engine, signs the final output and removes the temporary
intermediate. **Only the final output is an installation candidate.**

Rebuild into another new output directory. Compare every `output_hashes` and
`output_inventory` value and the `overlay_manifest_sha256` mapping. Expected
outputs are a complete framework plus **5-file first-install / 4-file update**
overlays for a RenderBox carrier, or a complete Metal bundle plus a **3-file**
overlay for direct AMD carriers. The table and evidence above pin their hashes.

## Upgrade an already built ring-sync candidate

This route also supports the three exact physical-baseline branches. `input`
is the complete earlier container, not its overlay directory. For example,
dogansan's already installed 12-file bundle can be used if every input hash
matches; no private file from another tester is required:

```sh
target=rx6800xt-mpsgraph
input=/System/Library/Extensions/AMDRadeonX6000MTLDriver.bundle
out="$HOME/hao-full-sync-rx6800xt-1"
"$py" -I -B "$gfx/tools/stage_metal_sync_upgrade.py" \
  --target "$target" --input "$input" --kit "$kit" \
  --clang "$clang" --sdk "$sdk" --out "$out"
```

Choose `rx6900xt-mpsgraph` for galisrule's exact 12-file branch or `radeonvii`
with `AMDRadeonX5000MTLDriver.bundle` for the Radeon VII baseline. A generic
family Metal bundle must not overwrite those MPSGraph installations.

If the installation currently has only the **11-file MPSGraph** output,
create the ring-input bundle **offline** first, using the existing exact-input
builder. Keep the two outputs separate; do not install the intermediate:

```sh
model=rx6900xt                 # rx6800xt for dogansan
mps_bundle=/path/to/exact-11-file/AMDRadeonX6000MTLDriver.bundle
base="$HOME/hao-ring-input-${model}-1"
"$py" -I -B "$gfx/tools/stage_rx6800xt_ringsync_trial.py" \
  --model "$model" --bundle "$mps_bundle" --kit "$basekit" \
  --hao "$hao" --clang "$clang" --sdk "$sdk" --out "$base"
input="$base/complete-bundle/System/Library/Extensions/AMDRadeonX6000MTLDriver.bundle"
target="${model}-mpsgraph"
out="$HOME/hao-full-sync-${model}-1"
"$py" -I -B "$gfx/tools/stage_metal_sync_upgrade.py" \
  --target "$target" --input "$input" --kit "$kit" \
  --clang "$clang" --sdk "$sdk" --out "$out"
```

For Radeon VII, first use the [X299 MPSGraph build](https://github.com/kgp-macPro/HAO-X299/blob/main/tools/mpsgraph-heap/README.md),
then stage the offline input and final output:

```sh
x299=/path/to/HAO-X299
mps_bundle=/path/to/exact-11-file/AMDRadeonX5000MTLDriver.bundle
base="$HOME/hao-ring-input-radeonvii-1"
"$py" -I -B "$gfx/tools/stage_radeonvii_ringsync_trial.py" \
  --bundle "$mps_bundle" --kit "$basekit" --hao "$hao" --x299 "$x299" \
  --clang "$clang" --sdk "$sdk" --out "$base"
input="$base/complete-bundle/System/Library/Extensions/AMDRadeonX5000MTLDriver.bundle"
out="$HOME/hao-full-sync-radeonvii-1"
"$py" -I -B "$gfx/tools/stage_metal_sync_upgrade.py" \
  --target radeonvii --input "$input" --kit "$kit" \
  --clang "$clang" --sdk "$sdk" --out "$out"
```

The generic families can likewise pass their earlier complete ring-sync
container to the upgrade builder. The builder checks exact input hashes and
strict signatures before creating the output. A mismatch is not bypassed.

## Verify the final container and existing installation

For a direct AMD carrier:

```sh
container="$out/complete-bundle/System/Library/Extensions/AMDRadeonX6000MTLDriver.bundle"
installed=/System/Library/Extensions/AMDRadeonX6000MTLDriver.bundle
"$py" -I -B "$gfx/tools/check_metal_sync_upgrade.py" \
  --record "$out/source-record.json" --container "$container" --which output
"$py" -I -B "$gfx/tools/check_metal_sync_upgrade.py" \
  --record "$out/source-record.json" --container "$installed" --which input
overlay="$out/overlay"
```

Use X5000 for Vega 10/Radeon VII. The final `--which input` command above is
for an **already installed ring-sync input**, which is what the upgrade
record describes. For a fresh role or eleven-file MPSGraph installation,
use the following input gate instead; the offline intermediate is not installed:

- A direct family output created by `build_family_metal_sync.py`: check the
  installed raw role bundle with `check_ringsync_bundle.py --record
  "$out/base-build-record.json" --bundle "$installed" --which input`
  (the exact input count is recorded in that base record).
- An eleven-file MPSGraph route created using `base` above: check the
  installed bundle with `check_ringsync_bundle.py --record
  "$base/source-record.json" --bundle "$installed" --which input`; require
  **11/11**. Do not compare it to the final record's twelve-file intermediate
  input. Both main [X299](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/BUILD.md#final-radeon-vii-full-synchronization-fresh-builds-and-existing-systems)
  and [Z790](../ports/z790-navi21/BUILD.md#step-7-full-rx-6800-xt-metal-synchronization)
  guides now contain these routes and all deployment commands directly.

Always check the final complete container with `--which output`, then the
installed output after reboot. For an existing RenderBox ring carrier:

```sh
container="$out/complete-framework/System/Library/PrivateFrameworks/RenderBox.framework"
installed=/System/Library/PrivateFrameworks/RenderBox.framework
"$py" -I -B "$gfx/tools/check_metal_sync_upgrade.py" \
  --record "$out/source-record.json" --container "$container" --which output
"$py" -I -B "$gfx/tools/check_metal_sync_upgrade.py" \
  --record "$out/source-record.json" --container "$installed" --which input
overlay="$out/post-install-overlay"
```

If scoped RenderBox is installed **without** the old ring carrier, verify its
four base files against the wrapper's `base-build-record.json` with
`check_renderbox_ringsync.py --which input`. Then use the final four-file
post-install overlay. If there is no standalone scoped RenderBox installation,
use the final **five-file first-install overlay** after verifying the family's
GPU role, BootKC, accelerated desktop and intended GPU guard. The first-install
overlay includes its matched shader resource; the update preserves that resource.
If the installed container already matches `--which output`, the upgrade is
already present; do not force another apply or substitute unrelated inputs.

## Native snapshot installation and fixed rollback

Read [SNAPSHOT-ROLLBACK](SNAPSHOT-ROLLBACK.md). Keep your own known-working
snapshot and record its **actual Snapshot UUID** and XID. The UUID in the
snapshot's `com.apple.bless.…` name is not that UUID. Do not copy the X299's
UUID/XID to another machine. Existing HAO prerequisites must already be met;
these instructions do not relax security settings.

```sh
diskutil apfs listSnapshots /
snapshot="$gfx/tools/snapshots/snapshot.py"
state="${out}-snapshot"
fallback_uuid=REPLACE_WITH_YOUR_ACTUAL_STABLE_SNAPSHOT_UUID
fallback_xid=REPLACE_WITH_YOUR_STABLE_XID
sudo "$py" -I -B "$snapshot" --check --hao "$hao" \
  --overlay "$overlay" --state "$state" \
  --fallback-uuid "$fallback_uuid" --fallback-xid "$fallback_xid" \
  --preserve-dir System/Library/Frameworks/OpenCL.framework \
  --preserve-dir System/Library/Frameworks/OpenGL.framework \
  --preserve-dir System/Library/LaunchAgents \
  --preserve-dir usr/lib/windowserver_filter.dylib \
  --preserve-dir System/Library/LaunchDaemons/com.apple.WindowServer.plist
```

If this stable fallback is a previous native deployment, add its
`--inherit-state /path/to/previous-state` **at the first check**. Inspect the
complete resulting plan. All manifest paths must be accounted for as writes,
attribute updates or already current. Counts depend on the existing input.
If an older, separately installed queue hook exists in WindowServer, review
its configuration before a trial; do not activate two queue engines. On the
tested X299 the old filter's `HAO_ONEQUEUE_OFF=1` remained unchanged. The new
builder does not edit that launch configuration or carry diagnostic filters.

- Direct carrier: exactly the Metal executable, `libHAORingSync.dylib` and
  bundle `CodeResources` — three paths, with no RenderBox/OpenCL/kernel/EFI path.
- RenderBox update: `RenderBox`, `rbfix.dylib`, `libHAORingSync.dylib` and
  framework `CodeResources` — four paths, with no Metal-driver or shader change.
- RenderBox first install: those four plus `Resources/default.metallib` — five
  paths. GPU kernel members and EFI are outside the overlay.

After input, scope, fallback and signature checks pass:

```sh
sudo "$py" -I -B "$snapshot" --deploy --state "$state"
diskutil apfs listSnapshots /
```

Record the receipt and candidate identity. The helper verifies the candidate,
restores the backing System and selects the new snapshot by native UUID.
**Finish all assistant work before rebooting.** After a normal reboot:

```sh
"$py" -I -B "$snapshot" --verify --state "$state"
"$py" -I -B "$gfx/tools/check_metal_sync_upgrade.py" \
  --record "$out/source-record.json" --container "$installed" --which output
log show --last 20m --style compact \
  --predicate 'process == "WindowServer" AND eventMessage CONTAINS "hao-v20-metal"'
```

Require the matching device class and `queue=1 ring=1 dmfix=1` startup line.
A missing line is an unconfirmed activation, even if the package built.
For an older Intel/Bronze device a missing optional newer queue factory is
allowed; the plain queue and required encoder/command-buffer hooks must exist.

Test DisplayPort/HDMI, Metal rendering and compute readback, MPSGraph/OpenCL
where applicable, and full Geekbench Metal/OpenCL runs separately. With
**System Settings → Accessibility → Display → Reduce Transparency = off** and
**Increase Contrast = off**, repeat Spotlight, Apps, AMC/MEP, Control Center,
Finder/Dock, menu panels and Appearance triggers. Include quiet and moving
mouse periods. Recheck widgets, live icons, iWork/iCloud and long responsiveness.
Record fresh uptime and several reboots; do not inherit an older snapshot's
stability duration. Keep the separate MPSGraph/OpenCL manifests unchanged.

Rollback selects the **same recorded stable snapshot**, without a replacement:

```sh
sudo "$py" -I -B "$snapshot" --rollback --state "$state"
```

Finish assistant work before rebooting back. After boot, verify it with
`--verify --which fallback --state "$state"`. HAO live revert is not used.

## Reproduce the 13-way independent comparison

```sh
"$py" -I -B "$gfx/tools/verify_metal_sync_upgrades.py" \
  --run-a /path/to/run-1 --run-b /path/to/run-2 \
  --physical-a /path/to/physical-run-1 --physical-b /path/to/physical-run-2 \
  --output /path/to/new/hash-evidence.json
```

The first pair contains the ten family outputs; the physical-baseline pair
contains `radeonvii`, `rx6800xt-mpsgraph` and `rx6900xt-mpsgraph`. Compare exact
values, not merely file names or counts. No Apple or derived helper binary
belongs in a Git commit. [Credits and provenance](../CREDITS.md).

The separate [Core Ultra 8086:7d67 source candidate](CORE-ULTRA-200S-7D67-BUILD.md)
now supplies its own kernel/Metal/ANV and gated Scoped RenderBox/Full-Sync route.
It is not enabled by installing this generic userspace-only upgrade. It retains
its exact 26B131 binding and all hardware tests remain OPEN.
