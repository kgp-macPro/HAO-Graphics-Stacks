# GPU candidate parity and installation boundaries on `26B131`

**December 29 Ryzen milestone:** [artefvck reports this project's first
successful Ryzen desktop boots, using Navi 23 and Picasso](DECEMBER-29-RYZEN-NAVI23-PICASSO-USER-REPORT.md).
The Zen+-related workaround is unreviewed and post-installation remains OPEN.
This user report does not qualify the generic Navi 23 Full-Sync output or
add a maintained Picasso package. All reference hashes below are unchanged.

**December 28 RDNA4 addition:** the separate [common Navi 44/Navi 48 source
candidate](RDNA4-FAMILY-BUILD.md) includes the kernel, Data Metal bundle,
corrected Scoped RenderBox and native Full-Sync for `7550`, `7551`, `7590`
(C8 excluded). It passes exact-member native linking and offline full-stack
checks. All physical GPU results remain open. The historical 10-family and
13-output counts below remain dated checkpoints and do not include RDNA4.

| Additional family | Core / native link | Scoped RenderBox / Full-Sync | Qualification |
|---|---|---|---|
| RDNA4 Navi 44/Navi 48 | Shared kext and Data Metal bundle, both firmware sets; exact RDNA4/Lilu UUIDs linked | System first-install 4 / update 3; Data Full-Sync update 3; complete payload 98 entries / 13 Mach-O / 3 strict bundles | Offline verified; board/collection handoff and every hardware test OPEN |

**Navi 23 follow-up user report:** [bliss95 reports a flicker-free RX 6600 XT
desktop on ASUS B360 / i5-8400 / `26B131`](DECEMBER-27-NAVI23-B360-USER-REPORT.md),
with Scoped RenderBox and his local synchronization/MPSGraph layout,
transparent Liquid Glass and stable sleep/wake. Eleven Metal and seven
RenderBox hashes plus activation/dependencies were supplied; the compiler
and eight common stock hashes match. This contributor report does not
identify the installation as the exact generic Full-Sync reference.
The historical offline hashes/counts below are unchanged.

**December 27 Iris Xe addition:** the separate [Tiger Lake 9a49 candidate](IRIS-XE-9A49-BUILD.md)
now has kernel, GPU/Data, scoped RenderBox and final Full-Sync outputs, with
independent builds and an exact-UUID offline link. Hardware remains untested.
It is additional to the historical 10-family ring-only and 13-output full-sync
checkpoints below; their counts and reference hashes are retained.

| Separate experimental port | GPU / kernel role | Scoped RenderBox / Full-Sync | Qualification |
| --- | --- | --- | --- |
| Iris Xe physical/effective 8086:9a49 | 3 TGL kexts, EFI WEX, 81 Data files; exact-UUID offline link | Scoped 4; final first-install 5 / update 4 | Offline verified; Surface final image/EFI binding and all physical tests open |


**December 25 HDR follow-up:** on the physical X299/Radeon VII, the owner now reports **artifact-free HDR/SDR switching with original RadeonBoost enabled**. Disabling only `LGUltraWide.kext` in the EFI restores the monitor's 384-byte HDR-capable EDID, replacing the old 256-byte no-HDR override. System XID **972053**, scoped RenderBox and full-sync remain unchanged; no new System snapshot was created. [Evidence, build and existing-EFI instructions](RADEON-VII-HDR.md). This is specific to the tested LG 34WK95U-W (macOS display name: LG HDR 5K); dogansan's RX 6800 XT HDR artifacts remain open and galisrule's RX 6900 XT HDR remains untested.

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

The [current SDR/HDR report](DECEMBER-24-RX6800XT-SDR.md) identifies
dogansan's exact MPSGraph branch through all 12 supplied installed hashes
and the matching manifest; native/signature and activation output are supplied. It does not qualify the generic shared
Navi 21 carrier or another card/ID.

The older ring-sync column below records the December 23 checkpoint; use the current 13-target table for the December 24 full-sync outputs and hashes.

**RX 6900 XT / Z370 full-sync result:** [galisrule reports flicker-free SDR](RX6900XT-FULL-SYNC-RESULT.md), Golden Gate `26B131`, XID **280278**, with **Reduce Transparency and Increase Contrast both off**. Geekbench 7.1.0 **Metal 138,539** and **OpenCL 119,209** each completed **11/11 valid workloads**; Metal render/compute, private-heap, MPSGraph and OpenCL readbacks passed. The tester reports **12/12 Metal files**, strict signatures and native/fallback verification, with the **24/24 OpenCL set and existing scoped RenderBox retained**. **HDR is untested; reported desktop sluggishness and startup display delay remain open.** The supplied manifest/helper hashes match our reference; the complete new installed Metal hash list and original benchmark files have not been supplied.

This matrix is the publication gate for the **built HAO GPU candidates**, not
a claim that one Metal patch works on every GPU. All builds described here
run on the Intel X299 and keep Apple binaries in local build storage. The
reproducible common baseline is a pinned GPU payload, an HAO `extensions`
role and a separately built scoped RenderBox overlay. Metal ring-sync is a
later, driver-specific experiment and has a different result on each card.

## Built candidates

| Target and effective PCI scope | GPU package and offline role | Scoped RenderBox | Metal ring-sync | Physical depth |
| --- | --- | --- | --- | --- |
| Ivy Bridge HD 4000 | [family guide](intel/IVY-BRIDGE.md), [role](OFFLINE-EXTENSIONS-ROLES.md) | independently rebuilt | RenderBox carrier built twice; 5-file first / 4-file update | separate upstream HD 4000 report; this package unbooted |
| Haswell HD 4200/4400/4600/5000, Iris 5100/Pro 5200 | [family guide](intel/HASWELL.md), [role](OFFLINE-EXTENSIONS-ROLES.md) | independently rebuilt | RenderBox carrier built twice; 5 / 4 files | this package unbooted |
| Broadwell HD 5300/5500/5600/6000, Iris 6100/Pro 6200 | [family guide](intel/BROADWELL.md), [role](OFFLINE-EXTENSIONS-ROLES.md) | independently rebuilt | RenderBox carrier built twice; 5 / 4 files | separate HD 5500 software boot; this package unbooted |
| Skylake HD 515/520/530, Iris 540/550/Pro 580 | [family guide](intel/SKYLAKE.md), [role](OFFLINE-EXTENSIONS-ROLES.md) | independently rebuilt | RenderBox carrier built twice; 5 / 4 files | this package unbooted |
| Kaby/Coffee/Comet HD 615/620/630, Iris Plus 640/645/650/655, UHD 617/620/630 | [family guide](intel/KABY-COFFEE-COMET.md), [role](OFFLINE-EXTENSIONS-ROLES.md) | independently rebuilt | RenderBox carrier built twice; 5 / 4 files | separate HD 630 desktop report; this package unbooted |
| Ice Lake Iris Plus G4/G7, `8086:8a5a/8a5c/8a51/8a52/8a53` | [family guide](intel/ICE-LAKE.md), [role](OFFLINE-EXTENSIONS-ROLES.md) | independently rebuilt | RenderBox carrier built twice; 5 / 4 files | this package unbooted |
| Polaris RX 560/570/580, `1002:67df/67ef/67ff/67e3` | [five-bundle role guide](AMD-LEGACY-HAO-ROLE.md) | guarded source built twice | RenderBox carrier built twice; 5 / 4 files | unbooted |
| Vega 10 RX Vega 56/64, `1002:687f` | [five-bundle role guide](AMD-LEGACY-HAO-ROLE.md) | source and guard staged | Metal-bundle carrier built twice; 3 files | unbooted |
| Shared Navi 21 RX 6800/6800 XT/6900 XT/6950 XT, `1002:73bf/73af/73a5` | [role](OFFLINE-EXTENSIONS-ROLES.md), [PCI audit](AMD-KERNEL-PCI-BINDING.md) | source and guard staged | ten-file shared carrier built twice; separate [RX 6900 XT 11-file-input carrier](../evidence/navi21-rx6900xt-ringsync-offline-26b131.json) built twice with 12/12 signature checks | RX 6800 XT and [RX 6900 XT](../evidence/navi21-rx6900xt-ringsync-physical-26b131.json) have separate exact-input ring-sync boot reports; RX 6900 XT passed compute tests but reported no flicker improvement; generic carrier unbooted |
| Navi 10 RX 5700/5700 XT, `1002:731f` | [complete role/build](NAVI10-731F-BUILD.md) | corrected scoped profile, PCI guard and four-file overlay built twice | final GFX10 Full-Sync and final role built twice; 3-file Metal overlay | **All hardware tests OPEN**; no native collection-link or board boot result claimed |
| Navi 23 RX 6600/6600 XT, `1002:73ff` | [role](OFFLINE-EXTENSIONS-ROLES.md) | source and guard staged; activation user-reported | Metal-bundle carrier built twice; 3 files | [bliss95's B360/i5-8400/RX 6600 XT flicker-free local synchronization/MPSGraph report](DECEMBER-27-NAVI23-B360-USER-REPORT.md), `26B131`; 11 Metal / 7 RenderBox hashes and activation supplied; local variant, not an identical generic carrier/source |

**Earlier ring-only checkpoint:** the following paragraph retains the
December 23 results; use the full-sync status above for December 24.

The three **physical branches** remain distinct: the X299 Radeon VII
`1002:66af` [ring-sync snapshot](AMD-RINGSYNC-TRIAL.md#radeon-vii-physical-result-december-23)
shows a strong but incomplete flicker improvement; dogansan's Z790 RX 6800 XT
`1002:73bf` has the [exact 11-file MPSGraph result](NAVI21-COMPUTE-TRIAL.md)
and now a [contributor-reported ring-sync boot](../evidence/navi21-z790-ringsync-physical-26b131.json)
with HDR active, Geekbench 7 Metal `132,877` and flicker still present. The
flicker change relative to his previous snapshot and installed 12/12 hashes
remain unreported. Galisrule's separate Z370 RX 6900 XT `1002:73bf`
[ring-sync snapshot](../evidence/navi21-rx6900xt-ringsync-physical-26b131.json)
booted with 12/12 installed files and passing Metal/OpenCL compute; he
reports no visual improvement and possible slight worsening. None of these
results qualifies the generic shared Navi 21 carrier or another card. The
X299's stable scoped RenderBox files are unchanged by ring-sync.

The family map in [`intel_gpu_families.json`](../tools/intel_gpu_families.json)
excludes HD 510, HD 610, UHD 610 and Ice Lake G1/GT1. UHD 770 4680/a780 use the separate [GG2 source route](XE-LP-FAMILY-BUILD.md).
Core Ultra exact 8086:7d67 now has a separate [WTLIntelGfx/XeGfx source candidate](CORE-ULTRA-200S-7D67-BUILD.md)
with Scoped RenderBox and Full-Sync. All physical tests remain OPEN; the Core
Ultra candidate retains its 26B131 activation binding. The separate
[RX 5700/5700 XT `1002:731f` candidate](NAVI10-731F-BUILD.md) now has two
matching offline role/Scoped RenderBox/Full-Sync builds. Its board-specific
kernel-collection/EFI integration and all physical tests remain open.

## Reproducible fresh image route

1. Select the exact PCI ID and family guide above. Record board, CPU,
   connector, existing Tahoe donor and the matching `26B131` target. Use the
   family's pinned inputs; do not substitute another card's binary or EFI.
2. Rebuild the GPU package in two independent local output directories and
   compare its manifest, full file inventory, modes and symlinks. For Intel,
   use [the six-family controller](INTEL-FAMILY-BUILD.md) and its
   [hash locks](../tools/intel_build_reference.json). For Navi 21/23, use the
   [eight-role procedure](OFFLINE-EXTENSIONS-ROLES.md) and [role evidence](../evidence/offline-extensions-roles-26b131.json).
   For Polaris/Vega 10, use the [five-bundle role procedure](AMD-LEGACY-HAO-ROLE.md)
   and its per-family evidence. A hash difference needs a file-level
   explanation before use.
3. Build the family's *separate* [scoped RenderBox overlay](SCOPED-RENDERBOX-TRIAL.md).
   Preserve the native `26B131` shader resource and its 109 functions where
   the guide specifies the three-file update. The first-install route uses
   the complete four-file overlay.
4. In a board-specific HAO checkout, select the GPU role in the image
   recipe. Re-check effective PCI bindings **after** the KDK merge. Keep
   signature, integrity and startup settings under review; a role hash is
   not a linked BootKC. Build the BootKC, inspect its actual GPU members and
   dependencies, then assemble the image and verify the board EFI and ESP.
   The [Intel boot readiness record](INTEL-BOOT-READINESS.md) documents the
   present security and hardware gates. No generic EFI is published here.
5. Boot a recoverable test installation and check display output, GPU attach,
   Metal render and compute readback, Finder/Dock, widgets, dynamic icons,
   first-login clock, iWork, iCloud Settings and restarts. Record the active
   snapshot, exact installed hashes, logs and long-uptime behavior. Only then
   promote that exact card/build to a physical result.

## Existing-system snapshot route

An existing desktop first needs a **known-good accelerated GPU installation**
and exact file-level comparison with the candidate's expected base. Build and
verify a local overlay, perform HAO's read-only dry run, keep a bootable
snapshot, apply only to a test installation, reboot and verify the active
snapshot and installed files. The [scoped RenderBox guide](SCOPED-RENDERBOX-TRIAL.md)
documents its first-install and three-file update variants. The
[ring-sync guides](RINGSYNC-FAMILY-BUILD.md)
document the separately built family variants and the two physical branches.
They do not authorize copying a three-file MTL overlay to another driver or
to a kernel `.kext`. A stock Intel or AMD GPU role cannot generally be installed
as a live userspace snapshot: its kernel members require the board's HAO
image/BootKC path and hardware verification.

## What the family ring-sync build establishes

The [family build guide](RINGSYNC-FAMILY-BUILD.md) and [hash-only evidence](../evidence/family-ringsync-offline-26b131.json)
record **10/10 independent, matching local builds** and strict signatures.
The [local HAO dry runs](../evidence/family-ringsync-hao-root-dryrun-26b131.json)
show exactly three Metal-bundle writes or four RenderBox update writes per
family. This is a significant **offline integration breakthrough**: the
Intel and Polaris header-space limit is resolved by a checked dependency in
their already staged scoped RenderBox helper. Their Metal drivers stay
unchanged. Vega 10 and the two shared Navi roles carry the helper directly
in the Metal bundle. All license-encumbered source and Apple binaries remain
in local build storage.

No member of this ten-family group has yet booted **this exact ring-sync
output**. The upstream embedded Metal shader was not validated on these
cards. Even a matching class name and strict signature cannot prove safe
CoreDisplay copying or sustained GPU stability. A known-good accelerated
desktop, exact base-hash match and card-specific physical A/B test are still
required before installing or calling a family variant successful.
