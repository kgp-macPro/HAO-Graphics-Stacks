# Golden Gate 26B131 graphics: fresh build or existing installation

**RDNA4 owners:** use the separate [common Navi 44/Navi 48 build guide](RDNA4-FAMILY-BUILD.md).
It builds an independent RDNA4 kernel/Metal implementation with Scoped
RenderBox and Full-Sync. It is not an Apple X6000 extensions-role swap and
cannot be deployed as a System-only snapshot update. Data/EFI restoration
is separate; physical Golden Gate tests remain open.

**Navi 23 user report:** [bliss95 reports an accelerated ASUS B360 /
i5-8400 / RX 6600 XT desktop on `26B131`](DECEMBER-27-NAVI23-B360-USER-REPORT.md)
built with the GitHub tools, with scoped RenderBox and synchronization/
MPSGraph activation. Exact installed-reference correspondence remains open.
This B360 report does not change the installation sequence. In a separate
December 29 milestone, [artefvck reports this project's first successful
Ryzen desktop boots with Navi 23 and Picasso](DECEMBER-29-RYZEN-NAVI23-PICASSO-USER-REPORT.md)
after an unreviewed Zen+ workaround; its post-installation remains open.

**Tiger Lake Iris Xe 8086:9a49:** use the [dedicated complete build/assembly/trial guide](IRIS-XE-9A49-BUILD.md).
The candidate includes the kernel port, 81-file Xe userspace, scoped RenderBox
and Full-Sync. It is offline built/linked; the Surface's actual image/EFI
binding and hardware result remain open. Do not select Kaby/Ice or the older
ring-only family builder for this port.

**Additional Tiger Lake and UHD 770:** physical/effective `8086:9a40`,
`9a59`, `4680` and `a780` use the separate [GG2 source/build guide](XE-LP-FAMILY-BUILD.md).
It includes exact GPU roles, scoped RenderBox and final Full-Sync. All four
are offline built twice and exact-UUID linked; physical hardware tests remain
open. Kernel extensions and Data GPUBundles use the offline assembly route;
only the later RenderBox overlay uses native System `--deploy`/`--rollback`.


**Intel build recovery:** [explicit Xcode/SDK selection, stock staging-mode
checks and Kaby GPU/scoped RenderBox comparison/resume](INTEL-BUILD-REPRODUCIBILITY.md)
are now available without changing the existing reference hashes or deploying
anything. The 18-path signing-reservation variant, including scoped RenderBox,
was reproduced and recovered locally; Mike's Tahoe `25G5511c` completion
report now confirms all four stages and the final unchanged reference hashes.
The [public ZBook guide](ZBOOK-UHD630-BUILD.md) uses the reviewed original
X299 assembly, the completed UHD 630 role and unchanged working ZBook EFI.
The new image, collection/EFI binding and hardware checks remain pending.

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

Start here when deciding whether to build a new HAO image or add a later
graphics trial to an already booted one. This page connects the complete
[X299/Radeon VII build](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/BUILD.md),
the [Z790/RX 6800 XT build](../ports/z790-navi21/BUILD.md), the
[six Intel family builds](INTEL-FAMILY-BUILD.md), the
[AMD and Intel role procedure](OFFLINE-EXTENSIONS-ROLES.md), and the
[ring-sync builders](RINGSYNC-FAMILY-BUILD.md). The published source and
hash locks make offline candidates reproducible; an unknown board's EFI,
final BootKC and physical GPU behavior require separate target work.

## First physical setup boot

Before the first physical setup boot, inspect the OpenCore EFI that will
actually boot the target. Under Apple NVRAM GUID
`7C436110-AB2A-4BBB-A880-FE41995C9F82`, `prev-lang:kbd` must be absent
from `NVRAM/Add` and present once in `NVRAM/Delete`; validate the edited
config with the matching `ocvalidate`. For the first Setup Assistant attempt,
disconnect or firmware-disable additional Windows and Linux drives and any
additional drives or external media with FAT16, FAT32 or exFAT **data** volumes
where possible. Keep the Golden Gate target and its FAT EFI partition
connected. Reconnect other drives after setup. These are first-setup controls
from the [X299 first-boot record](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/FIRST-BOOT.md)
and [Z790 physical trial](../ports/z790-navi21/firstboot/PHYSICAL-BOOT-REPORT.md);
they do not by themselves establish that a GPU brings a display online.

## First identify the installed or intended base

Record `sw_vers -buildVersion`, the physical GPU and effective PCI ID (after
any OpenCore mapping), CPU/board, display connector, active System snapshot,
working fallback, and the complete installed Metal-bundle or RenderBox hashes.
Names such as “RX 6900 XT” and “UHD 630” do not determine the driver bytes.
The [family status matrix](STACK-PARITY-26B131.md) gives the supported IDs,
excluded models, and current physical-test depth. Keep private EFI identity
data out of reports.

| Target | Current starting point | First required result | Next optional userspace trial |
| --- | --- | --- | --- |
| X299 Radeon VII | [X299 image recipe](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/BUILD.md) and its later physical snapshots | Exact signed X5000 MPSGraph base and corrected scoped RenderBox | [Radeon VII ring-sync](AMD-RINGSYNC-TRIAL.md); physical improvement reported, full flicker correction not claimed |
| dogansan Z790 RX 6800 XT `73bf` | [Z790 image and EFI](../ports/z790-navi21/BUILD.md), then its reported post-boot chain | Exact physically tested **11-file** shared MPSGraph bundle and scoped `rx6800xt` RenderBox | [RX 6800 XT exact-input ring-sync](AMD-RINGSYNC-TRIAL.md) boot reported; HDR active and Geekbench 7 Metal `132,877`, flicker still present; visual improvement and 12/12 installed hashes not yet reported |
| galisrule RX 6900 XT `73bf` | Already booted Z370 installation with the pinned ten-file X6000 input; [11-file MPSGraph snapshot](../evidence/navi21-rx6900xt-mpsgraph-physical-20261223.json), [24-file OpenCL snapshot](../evidence/navi21-rx6900xt-opencl-physical-20261223.json) and [exact-input ring-sync snapshot](../evidence/navi21-rx6900xt-ringsync-physical-26b131.json) physically reported | Metal and MPSGraph readback passed; Geekbench 7.1.0 Metal `138,665` on Metal-only XID `201357`, `136,904` on combined XID `203970` and `135,923` on ring-sync XID `208362`. OpenCL readback passed; Geekbench OpenCL `121,447` before and `120,762` after ring-sync. These are post-install results, not a fresh image/EFI qualification. | The earlier ring-only snapshot did not improve flicker. The later [full-sync snapshot](RX6900XT-FULL-SYNC-RESULT.md), XID 280278, is SDR flicker-free with Metal 138,539 / OpenCL 119,209 (11/11 each), retained scoped RenderBox and preserved compute fixes. HDR untested; reported sluggishness open. Use the exact `rx6900xt-mpsgraph` branch; do not substitute the generic ten-file carrier. |
| litemint09 HD 630 / HD 5500 | [Kaby](intel/KABY-COFFEE-COMET.md) / [Broadwell](intel/BROADWELL.md) | Target-specific GPU role, linked BootKC, EFI, accelerated desktop and scoped RenderBox | Four-file [family RenderBox ring-sync update](RINGSYNC-FAMILY-BUILD.md) only after exact input/signature checks; the reported HD 5500 generic software boot does not meet this gate |
| mnfesq UHD 630 | [ZBook continuation and public helpers](ZBOOK-UHD630-BUILD.md), using the completed Kaby/Coffee/Comet role, reviewed original X299 assembly and unchanged working ZBook EFI | Tahoe-host offline completion confirmed; new image, actual collection/EFI binding, accelerated Intel desktop and readbacks pending | Combined final five-file scoped RenderBox/Full-Sync first install after the base boot; native fixed-fallback deployment/rollback. Actual target test remains pending. |
| Other built AMD/Intel families | [Family matrix](STACK-PARITY-26B131.md) | Matching source build, HAO role, target EFI/BootKC and physical acceleration | Card-specific scoped RenderBox and optional ring-sync only after the base works |

Galisrule now reports an installed corrected **`shared-navi21 / status`**
RenderBox profile and supplies its file hashes. It was retained for his
[RX 6900 XT full-sync test](RX6900XT-FULL-SYNC-RESULT.md). A newly staged
four-file overlay passed its own checks but differed in three generated files
and was **not applied**. This qualifies the retained source profile at the
reported test depth, not the current four-file rebuild or generic GPU role.

## A fresh HAO image

1. Select the **board** build, Golden Gate `26B131`, Tahoe `25G342`
   donor and matching KDK. X299 and Z790 are two separate physical recipes.
   For another board, collect its EFI/ACPI, memory/connector layout, USB map,
   GPU PCI path and private identity before attempting image assembly. The
   X299 EFI, Z790 EFI and their measured BootKC offsets are not portable.
2. Select the **GPU** source guide. The [Intel controller](INTEL-FAMILY-BUILD.md)
   produces six separate payloads and scoped RenderBox overlays. The
   [role procedure](OFFLINE-EXTENSIONS-ROLES.md) produces Intel, shared
   Navi 21 and Navi 23 HAO `extensions` roles. The separate
   [Navi 10 RX 5700/5700 XT guide](NAVI10-731F-BUILD.md) builds the `731f`
   role, scoped RenderBox and final Full-Sync candidate; its board/physical
   qualification remains open. The [Polaris/Vega procedure](AMD-LEGACY-HAO-ROLE.md) handles those older AMD
   branches. Verify the payload manifest, file hashes, modes, symlinks,
   Bundle IDs, dependencies and role's HAO hash before registration.
3. Register the selected GPU role in the **target-specific HAO image
   assembly** before its final KDK merge and `kmutil` collection link.
   Inspect the **final** installed kexts and PCI personalities after that
   merge; an earlier offline role does not prove that `73af`/`73a5` edits
   survived. Link and inspect the target BootKC/SystemKC, bind the OpenCore
   repairs to that image's BootKC, validate its personalized EFI, and boot
   the dedicated test installation. A static role check, a linked BootKC
   and a physical boot are different results. The
   [Intel boot-readiness record](INTEL-BOOT-READINESS.md) explains the
   remaining platform-signing/integrity dependency. No family guide here
   supplies an unreviewed generic EFI or a verified boot on a new board.
4. On the first accelerated desktop, verify native display and connector,
   loaded accelerator/framebuffer, Metal render **and** compute readback,
   OpenCL where applicable, apps, sleep/wake and restarts. Then build the
   GPU-guarded [scoped RenderBox candidate](SCOPED-RENDERBOX-TRIAL.md)
   or the family's [Intel/Polaris RenderBox overlay](RINGSYNC-FAMILY-BUILD.md),
   inspect its full file plan and boot it in a separate snapshot. Test
   Finder, Dock, widgets, dynamic icons, first-login UI and stability.
5. Add the **current final Full-Sync output** through the
   [family/physical-branch procedure](CHRISTMAS-METAL-SYNC.md).
   For a fresh Intel base, the final five-file overlay installs scoped
   RenderBox and Full-Sync together after GPU/KC/acceleration checks; use
   the [ZBook sequence](ZBOOK-UHD630-BUILD.md) for that target. The legacy
   ring-only intermediate is built offline when required and is never a
   separate boot step in this route. Upstream licensed source and Apple
   binaries stay local. An exact build is not a physical flicker result.

The published X299 and Z790 build guides describe their **initial** images
and later snapshot stages in sequence. Neither initial image embeds the
latest ring-sync trial. A clean rebuild of an entire current multi-snapshot
system has not been independently replayed as one new image.

## An already installed Golden Gate system

Use the supplied [native snapshot procedure](SNAPSHOT-ROLLBACK.md):
`--check` binds a new state to your verified stable UUID/XID;
`--deploy` creates and verifies a separate candidate;
`--rollback` selects that same stable UUID without creating a replacement.
Record the state and fallback identity. A subsequent stage based on a
verified native candidate uses `--inherit-state` to retain its earlier fixes.

1. Keep a working boot snapshot and a real backup. Confirm build `26B131`
   and identify the installed GPU driver by **all file hashes**, not its
   marketing name. Use the family's source guide to build the local trial.
2. Run the exact `--which input` checker and strict signature check from
   [AMD ring-sync](AMD-RINGSYNC-TRIAL.md#snapshot-trial-on-a-dedicated-test-installation)
   or [family ring-sync](RINGSYNC-FAMILY-BUILD.md#add-ring-sync-to-an-existing-accelerated-installation).
   A mismatch means **stop**; it is not permission to force a different
   GPU's overlay. If the Intel GPU role/BootKC or accelerated desktop is
   missing, a four-file userspace overlay cannot supply them. Work on
   the target-specific boot integration first; a full OS reinstall is not
   implied, but this repository has no universal live BootKC replacement.
3. Run the native helper's `--check` against the **same output**. AMD direct
   Metal carriers use an installer-phase **three-file** overlay under the
   X5000/X6000 userspace MTL bundle. Intel and Polaris post-install
   candidates use **four RenderBox paths** and preserve
   `Resources/default.metallib`; a first scoped RenderBox installation has
   its own five-file route. No ring-sync snapshot may unexpectedly contain
   kernel, EFI or shader-resource paths. The helper refuses `.kext` writes;
   its userspace procedure cannot replace board-specific BootKC integration.
4. Only with matching input, correct plan and a recoverable fallback, apply
   that inspected state using `--deploy` as a **new** System snapshot. Reboot before
   evaluating it. Check the active snapshot, `--which output` file hashes,
   the native `--verify`, strict signature, Metal readback, RenderBox/UI functions and the same
   flicker trigger with transparency on. Repeat after further restarts and
   across the prior failure interval. Record a visual or functional
   regression separately from a successful file installation.

For dogansan's exact RX 6800 XT branch the builder requires **11/11 input
files** and produces a **12-file** signed bundle plus a three-file overlay.
It retains his MPSGraph helper. Reapplying the older MPSGraph overlay after
ring-sync would overwrite the new driver. The shared Navi 21 ten-file
branch is a different base, even at effective `1002:73bf`.

## What remains unqualified

At the earlier ring-only checkpoint, only the Radeon VII snapshot had a
physical **improvement** report.
The RX 6800 XT exact-input candidate has a separate [contributor-reported
physical boot](../evidence/navi21-z790-ringsync-physical-26b131.json), but no
reported flicker improvement. The RX 6900 XT exact-input candidate also
[booted](../evidence/navi21-rx6900xt-ringsync-physical-26b131.json), but its
tester reports no flicker improvement and possible slight worsening. All ten generic AMD/Intel family ring-sync
outputs remain unbooted on their target GPUs. The family build
records demonstrate offline repeatability and expected HAO file scope,
not a completed target BootKC, board EFI, acceleration or flicker fix.

For the later **December 24 full-sync** implementation, use the
[current target table](CHRISTMAS-METAL-SYNC.md#targets-and-carriers).
Dogansan now [reports flicker-free SDR on RX 6800 XT/Z790](DECEMBER-24-RX6800XT-SDR.md)
with Reduce Transparency off, XID `62987` and Metal `133,000`. HDR cursor
artifacts remain open. His supplied 12/12 installed hashes and manifest now
match the published output, with native/fallback, strict-signature and active
WindowServer synchronization output supplied. Fresh OpenCL/RenderBox lists,
benchmark files and sustained stability remain separate evidence.

**RX 6900 XT / Z370 full-sync result:** [galisrule reports flicker-free SDR](RX6900XT-FULL-SYNC-RESULT.md), Golden Gate `26B131`, XID **280278**, with **Reduce Transparency and Increase Contrast both off**. Geekbench 7.1.0 **Metal 138,539** and **OpenCL 119,209** each completed **11/11 valid workloads**; Metal render/compute, private-heap, MPSGraph and OpenCL readbacks passed. The tester reports **12/12 Metal files**, strict signatures and native/fallback verification, with the **24/24 OpenCL set and existing scoped RenderBox retained**. **HDR is untested; reported desktop sluggishness and startup display delay remain open.** The supplied manifest/helper hashes match our reference; the complete new installed Metal hash list and original benchmark files have not been supplied.
