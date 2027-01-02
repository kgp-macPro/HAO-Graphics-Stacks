# HAO Graphics Stacks

[![Technical illustration of three GPU generations feeding a layered graphics stack and Golden Gate display](artwork/graphics-stacks-cover.png)](artwork/graphics-stacks-cover.png)

*Illustrative cover artwork for the graphics library. Card-by-card test status is documented below.*

## About this project

Graphics sources and test results for the [HAO-X299 Golden Gate project](https://github.com/kgp-macPro/HAO-X299)
and other HAO machines.

The library organizes **family-specific GPU roles, scoped RenderBox overlays
and full-sync candidates**, with pinned inputs, build instructions and
post-install update routes. Its purpose is to make the graphics work
reproducible across supported AMD and Intel families and to give testers a
clear record of what has been built, checked offline and physically tested.

This separate repository collects **HAO-specific graphics work** and physical
test results. An upstream driver is not an HAO driver merely because its
source is linked here. The Radeon VII helpers have a physical result on our
X299; Intel results are attributed to their original testers. This repository
does not provide an installable EFI for every listed GPU.

**New Z790 build?** Start with [downloads, prerequisites and AI-assisted
preparation](ports/z790-navi21/START-HERE.md), then the current build sequence.
Another board/GPU needs its own reviewed target and private EFI.

**Choose your installation route:** the [fresh-build and existing-snapshot
guide](docs/FRESH-BUILD-AND-SNAPSHOT-ROUTES.md) starts with the actual GPU
and driver hashes, then points to the exact X299, Z790, Intel or AMD build
and post-install steps. An offline GPU role alone cannot add its kernel
members to an already booted System snapshot.

[Breaking News](#breaking-news) · [Graphics cards and test status](#graphics-cards-and-test-status)
· [Build and snapshot routes](docs/FRESH-BUILD-AND-SNAPSHOT-ROUTES.md)
· [Testing workflow](#the-simple-path-for-a-tester) · [Credits](CREDITS.md)

## Breaking News

### Runtime follow-up · galisrule reports smoother RX 6900 XT desktop

Thank you, **[galisrule](https://www.insanelymac.com/forum/profile/848298-galisrule/)**!
His separate Z370 / Core i9-9900K / RX 6900 XT user report on `26B131`
describes improved dragging and menu responsiveness after an unpatched
Runtime `5a7d3fc` → `d25585f` trial, with the graphics stack retained.
[Reported CPU times, sample counts, build notes and limits](docs/GALISRULE-RUNTIME-PERFORMANCE.md).
The original spindumps were later reported lost; no Full-Sync regression or
Continuity preservation is established by those performance figures. A
[later patched candidate](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/JANUARY-2-GALISRULE-CONTINUITY.md)
now has tester-reported **3/3 wireless AirDrop transfers each way and 4/4 Watch
unlocks**; that is a separate functional result. **The daily X299, its working
AirDrop/Apple Watch fixes and all reference packages remain unchanged.**

### December 29, 2026 · First Ryzen milestone: Navi 23 and Picasso desktop boots

**Our first user-reported successful Ryzen build reaching the desktop!**
Thank you and congratulations, **[artefvck](https://github.com/artefvck)**,
who [reports desktop boots with both Navi 23 and Picasso](https://github.com/kgp-macPro/HAO-X299/issues/2#issuecomment-8199589353)
after a Zen+-related workaround for the AvatarKit/VFX Setup Assistant blocker.
His preceding baseline is **ASRock B450M-HDV R4.0 / Ryzen 5 3400G /
Golden Gate 27.2.1 (`26B131`)**, with **RX 6600 `1002:73ff`** and
**Picasso `1002:15d8`**. The second screenshot displays **Ryzen 5 3400G,
16 GB RAM and Golden Gate 27.2.1**; the final build/driver fingerprint remains pending.

**Contributor report: Zen+ patch unreviewed; graphics/desktop post-installation
OPEN.** The screenshots still show missing/placeholder icons and black widgets.
This milestone is scoped to our project’s recorded results; complete
GPU/Full-Sync qualification remains open. Picasso's separate contributor
path does not create a maintained HAO APU package or extend the Navi 23 guard.
Existing packages and reference hashes remain unchanged.
[Full report, evidence and qualification limits](docs/DECEMBER-29-RYZEN-NAVI23-PICASSO-USER-REPORT.md).

<a href="screenshots/images/december-29-artefvck-ryzen/ryzen-navi23-picasso-desktop.png"><img src="screenshots/images/december-29-artefvck-ryzen/ryzen-navi23-picasso-desktop.png" alt="artefvck's first user-reported Ryzen desktop milestone, with remaining placeholder icons and black widgets" width="760"></a>

<a href="screenshots/images/december-29-artefvck-ryzen/ryzen-3400g-about-this-mac.png"><img src="screenshots/images/december-29-artefvck-ryzen/ryzen-3400g-about-this-mac.png" alt="artefvck's second supplied screenshot showing Ryzen 5 3400G, 16 GB RAM and Golden Gate 27.2.1, with desktop graphics still incomplete" width="760"></a>

*Both original contributor screenshots are unmodified. [SHA-256 checksums](screenshots/images/december-29-artefvck-ryzen/SHA256SUMS).*

**AMD test candidate:** [RX 5700 / RX 5700 XT, Navi 10 `1002:731f`](stacks/NAVI10.md)
now has a [complete reproducible build](docs/NAVI10-731F-BUILD.md) with
Scoped RenderBox and final Full-Sync. Two independent builds and offline
checks pass; **all hardware tests remain OPEN**. Existing package references
are unchanged.

### User workaround · Setup Assistant bypass by pre-created account

**[bliss95](https://www.insanelymac.com/forum/profile/1215226-bliss95/)** reports
reaching login and Welcome after copying a source account record, preparing
its home from the target template and marking setup complete. This is a
**separate user workaround**, not a full user-data migration or a demonstrated
FSKit/TCC/AvatarKit root-cause repair. The original block can overwrite an
existing account record and has no target/collision, backup or rollback guards.

[Reported method, source post and qualification boundaries](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/SETUP-BYPASS-USER-WORKAROUND.md).
**The standard first-boot route and Mike's existing-image repair remain unchanged.**
No account-migration helper or executable installation command is added.
Thank you, bliss95, for sharing the report.

### December 28, 2026 · LuLu 4.6.0: bliss95's Tahoe-migration user report

**Thank you, [bliss95](https://www.insanelymac.com/forum/profile/1215226-bliss95/)!** He reports
**LuLu 4.6.0 working on Golden Gate 27.2.1 / 26B131** after migrating an
installation already approved under **Tahoe 26.x**. His screenshot shows
`com.objective-see.lulu.extension` at `[activated enabled]` and LuLu enabled.

Recorded as **user-reported success after Tahoe migration**, with activation
visible in the supplied image. Independent connection allow/block testing and
repeated-reboot qualification remain open. Credit to
**[Objective-See / LuLu](https://github.com/objective-see/LuLu)**.

[Full report and scope](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/DECEMBER-28-LULU-USER-REPORT.md) · [Application-list entry](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/APP-COMPATIBILITY.md#december-28-community-report-lulu-460-after-tahoe-migration)

<a href="screenshots/images/december-28-bliss95-lulu/lulu-4.6.0-activated-26b131.jpg"><img src="screenshots/images/december-28-bliss95-lulu/lulu-4.6.0-activated-26b131.jpg" alt="bliss95's LuLu 4.6.0 activated and enabled on Golden Gate 27.2.1 build 26B131 after Tahoe migration" width="760"></a>

*Original unmodified contributor screenshot. [SHA-256 checksum](screenshots/images/december-28-bliss95-lulu/SHA256SUMS).*

### December 28: Core Ultra 8086:7d67 offline candidate, bound to 26B131

A separate **WTLIntelGfx/XeGfx-based Core Ultra source candidate** now combines
native kernel components, the namespaced **HAOWTLMetal** carrier and Intel ANV
runtime with **Scoped RenderBox and Full-Sync**. The
[exact source/build and private-link guide](docs/CORE-ULTRA-200S-7D67-BUILD.md),
[component/status table](stacks/CORE-ULTRA-200S.md) and
[offline evidence](evidence/core-ultra-7d67-26b131.json) separate successful
offline checks from **all still-open hardware tests**.

This candidate is intentionally bound to **Golden Gate 27.2.1 / 26B131, native
Darwin 27.2.0** in its kernel and Metal/UI activation code. It does not claim
27.3/27.3.1 compatibility or support for every Core Ultra 200S/200S Plus model.
No physical accelerated desktop, display/modeset, HDR or sleep/wake result is
claimed. Existing GPU packages and reference hashes remain unchanged.
Primary credit to **watchthelight/WTLIntelGfx, FreeBSD/i915, Intel, NullMoth,
Metal2Vulkan, Mesa, Khronos, LLVM, HAO and proshkin2019**; full attribution and
[license boundaries](tools/core_ultra/NOTICE.md) are retained.


### December 28: Common RDNA3 candidate with Scoped RenderBox and Full-Sync

One RX4Darwin-derived **Navi31/32/33 source build** now combines the experimental
RX-7000 native kernel/Metal path with **Scoped RenderBox and Full-Sync** for
Golden Gate **27.2.1 / 26B131**. Nine desktop PCI/revision mappings cover RX 7900
XTX/XT, RX 7800 XT/7700 XT, RX 7600 XT/7650 GRE/7600 and RX 7400/7300.

**Offline checked, all hardware tests OPEN.** The reviewed kernel has an exact
native 26B131/Lilu UUID link; the public source route rebuilds all components
and verifies the 95-entry payload, 13 Mach-O signatures and three strict bundles.
Actual GPU boot proofs must pass before Metal and the UI helpers can activate.
This is an experimental **existing boot-display SDR trial**; accelerated boot,
visible flicker fix, HDR, complete modesetting and sleep/wake are not established.

[Exact source, build and qualification guide](docs/RDNA3-FAMILY-BUILD.md)
· [Model/status table](stacks/RDNA3.md)
· [Offline evidence](evidence/rdna3-family-26b131.json)

Credit to **Sunneva N. Mariu/RX4Darwin, NullMoth, Helemen7/RedNavi,
leolivm/Vermilion, AMD/Linux, Mesa/AddrLib, LLVM, vit9696/Acidanthera,
lythka/HAO and proshkin2019**; KGP/Codex implemented this common HAO integration
and its offline checks. [Retained source notices](tools/rdna3/NOTICE.md).

### December 28: common RDNA4 candidate with Scoped RenderBox and Full-Sync

A complete **Navi 44 / Navi 48 source candidate** is now available for
Golden Gate **27.2.1 / `26B131`**, native Darwin **27.2.0**. One shared build
covers the listed RX 9070 XT / 9070 / 9070 GRE, AI PRO R9700 and RX 9060 XT
models (`1002:7550`, `7551`, `7590`; revision C8 excluded), with corrected
**Scoped RenderBox** and native RDNA4 **Full-Sync**.

The native kernel link contains the exact RDNA4 and Lilu UUIDs. Two complete
UI-component builds on the same core reproduce the identical **98-entry**
combined payload, with **13 Mach-O signatures and three strict bundles**.
CPU device/scope/synchronization checks and both copy-shader translations
pass. **Every Golden Gate hardware test remains OPEN**, including actual
acceleration, visible flicker/SDR/HDR, media, sleep/wake, OpenCL and MPSGraph.
No physical RX 9000 success is claimed.

[Exact source, build and qualification guide](docs/RDNA4-FAMILY-BUILD.md)
· [Model/status table](stacks/RDNA4.md)
· [Offline evidence](evidence/rdna4-family-26b131.json)
· [Source tools and notices](tools/rdna4/README.md).
The guide separates System RenderBox snapshots from Data-volume Metal and
EFI restoration. Existing GPU references and the working Radeon VII remain
unchanged.

Credit to **[Sunneva N. Mariu / RX4Darwin](https://github.com/RX4Darwin/AMDRadeonRDNA4)**
for the upstream driver, **[NullMoth/Liberator](https://github.com/nullmoth/liberator)**
for RenderBox, **[proshkin2019](https://github.com/proshkin2019)** for v20
synchronization, **[lythka/HAO](https://github.com/lythka/hao)** and
**[Acidanthera](https://github.com/acidanthera/Lilu)** for the foundations.
KGP/Codex implemented the HAO adaptation, build integration and offline checks.

### December 28: Mike confirms the UHD 630 offline build on Tahoe

Thank you, [mnfesq (Mike)](https://www.insanelymac.com/forum/profile/270804-mnfesq/):
the **8-byte signing allocation** now succeeds on his Tahoe **`25G5511c`**
host. His completion report records all four offline stages passing, including
the UHD 630 GPU/scoped RenderBox recovery, Extensions role and final Full-Sync;
the three reported final hashes match our **unchanged references**.
[Reviewed completion evidence](evidence/zbook-tahoe-host-completion-20261227.json).

The [updated ZBook guide](docs/ZBOOK-UHD630-BUILD.md) uses the reviewed
**original X299 assembly** with the completed UHD 630 role. It retains the
working ZBook EFI and includes the known first-boot language policy and
additional-drive isolation. **Mike's X299-origin image assembly is now
complete (`rc=0`); keep it, no rebuild required.** Final image/working-EFI
review, physical transfer and ZBook hardware tests remain open. The
[language-reason metadata correction](https://github.com/kgp-macPro/HAO-X299/blob/main/evidence/zbook-x299-assembly-20261228.json)
keeps the existing validator and working EFI unchanged. No physical boot
or new hardware acceleration result is claimed.

### December 27: bliss95 reports an accelerated Navi 23 desktop on B360

**Follow-up: flicker-free with Scoped RenderBox and his synchronization/MPSGraph variant.**
Thank you, **[bliss95](https://www.insanelymac.com/forum/profile/1215226-bliss95/)!**
On **ASUS TUF B360 Pro Gaming / Core i5-8400 / 32 GB DDR4 / RX 6600 XT
(`1002:73ff`, reported revision `0x00c1`)**, Golden Gate **27.2.1 / `26B131`**,
he reports **100% flicker-free transparent Liquid Glass**,
`ReduceTransparency=0` and stable sleep/wake. Scoped RenderBox and his external
`amd_onequeue.dylib` / bundled `73ff`-guarded MPSGraph configuration are active.

His follow-up supplies the **11-file Metal and seven-file RenderBox hash
inventories**, weak-dependency excerpt and GFX10 activation log with
`wait_mode=2`, `wait_us=25000`. The complete compiler hash matches our
`26B131` reference, and eight common Metal stock/resource files match.
This is a **contributor hardware report**, not a maintainer rerun or an
identical generic Full-Sync artifact. Reference packages/hashes and our
Full-Sync code remain unchanged; HDR and extended stability remain open.
The later separate [first Ryzen boot report](docs/DECEMBER-29-RYZEN-NAVI23-PICASSO-USER-REPORT.md) now records
Navi 23 and Picasso desktop boots; its Zen+ patch is unreviewed and
post-installation remains open.
[Configuration, inventories and comparison](docs/DECEMBER-27-NAVI23-B360-USER-REPORT.md)
· [Original report](https://www.insanelymac.com/forum/topic/363448-macos-27-golden-gate-on-intel-x299-with-lythka%E2%80%99s-hao-radeon-vii/page/8/#findComment-2858385)
· [Follow-up](https://www.insanelymac.com/forum/topic/363448-macos-27-golden-gate-on-intel-x299-with-lythka%E2%80%99s-hao-radeon-vii/page/8/#findComment-2858445).

<a href="screenshots/images/december-27-bliss95-navi23/b360-rx6600xt-desktop.jpg"><img src="screenshots/images/december-27-bliss95-navi23/b360-rx6600xt-desktop.jpg" alt="bliss95's user-reported ASUS B360, i5-8400 and RX 6600 XT Golden Gate 26B131 desktop" width="760"></a>

*Original user-provided screenshot; a hardware report, not a maintainer
rerun of the listed tests. [Screenshot checksum](screenshots/images/december-27-bliss95-navi23/SHA256SUMS).*

### December 27: four additional Tiger Lake and UHD 770 offline candidates

Four additional **experimental Xe-LP GG2 targets** have been built twice for
Golden Gate 27.2.1 / 26B131: physical/effective `8086:9a40`, `9a59`,
`4680` and `a780`. The [complete source/build and qualification guide](docs/XE-LP-FAMILY-BUILD.md)
keeps exact per-target GPU personalities, scoped RenderBox and independent
Full-Sync guards. The [offline validation record](evidence/xe-lp-family-26b131.json)
records matching builds, 235 passing CPU checks and the completed independent
source/artifact review. **All four private kernel collection links and exact
three-member Xe UUID checks pass; every physical GPU result remains pending**.
The original 9a49 package and all existing AMD/Intel
references are unchanged. Each target still needs its own board/image
integration, accelerated boot, display and workload tests.


### December 27: experimental Iris Xe 8086:9a49 kernel and graphics port

A separate **Tiger Lake Iris Xe / `8086:9a49`** candidate now combines a
source-level Golden Gate kernel port, three TGL kernel extensions, the
81-file Xe userspace stack, scoped RenderBox and final Full-Sync. Two complete
builds match; CPU/native-input checks and an exact-UUID offline collection
link pass. **No physical accelerated Xe boot or flicker-free Xe result is
claimed.** macOS **27.2.1 / `26B131`** uses native Darwin **27.2.0** here.
The [complete implementation and build/assembly/snapshot guide](docs/IRIS-XE-9A49-BUILD.md)
and [test record](evidence/iris-xe-9a49-26b131.json) cover the inputs, owner-EFI
trial derivative, Data role and fixed native rollback. Existing six-family
Intel and AMD reference hashes are unchanged.


### December 27: public ZBook UHD 630 integration handoff

The [complete ZBook continuation](docs/ZBOOK-UHD630-BUILD.md) and both
[source helpers](tools/zbook/README.md) are now public in both repositories.
It covers the verified GPU-role registration, unchanged-EFI assembly review,
installed GPU checks and the combined five-file scoped RenderBox/Full-Sync
trial with native `--deploy`/`--rollback`. Original reference hashes are
retained. The Tahoe-host build is now confirmed, and configuration review
identifies the original X299 assembly as the working-image baseline. The new
image, collection/EFI compatibility and target hardware test remain pending;
no transferable image or EFI is claimed.

### December 26: Intel signing reproducibility follow-up

The Kaby/UHD 630 report's 18 content differences, including scoped RenderBox,
were reproduced exactly by a host-dependent 18,000-byte signing reservation.
The [fixed signing and guarded recovery route](docs/INTEL-BUILD-REPRODUCIBILITY.md#recover-the-reproduced-signature-reservation-variant)
was verified locally against the **unchanged** published GPU/RenderBox hashes.
**December 27 correction:** the tester selected the exact compiler, SDK and
allocator, but zero still retained the original signature allocation. The
explicit **8-byte CMS estimate** preserves our original references through
GPU recovery, role merge and final Full-Sync. A
[single completion command](docs/INTEL-BUILD-REPRODUCIBILITY.md#finish-the-preserved-kaby-build-in-one-command)
reuses the preserved inputs. **Tahoe-host confirmation has now passed:**
Mike reports all four stages successful on `25G5511c`, with the unchanged
final role and Full-Sync hashes. Physical ZBook testing remains pending.
[Reviewed completion record](evidence/zbook-tahoe-host-completion-20261227.json).

**ZBook continuation audit:** original target labels and historical SMBIOS
differences are recorded without blocking GPU-only preparation. Identical
preparations/registrations are reused, conflicting files are preserved, and
a read-only checker verifies the working EFI. The
[updated continuation](docs/ZBOOK-UHD630-BUILD.md#2-prepare-a-derivative-of-the-original-zbook-assembly)
keeps the existing ZBook EFI and now selects the reviewed original X299
assembly, rather than the unused custom ZBook target's unsupported `provided`
EFI base. Actual new-image/KC compatibility and physical testing remain open.

### December 26: app camera and audio permissions

**December 26 app-permission result:** Logi Tune, OBS and Loopback/ARK now work on the physical X299 after [six scoped TCC grants](docs/APP-DEVICE-PERMISSIONS.md), with AMFI, graphics files and the System snapshot retained. [Source, Intel build/apply/verify/revoke guide](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/DECEMBER-26-DEVICE-PERMISSIONS.md). This does not change any GPU candidate’s hardware-test status.

**December 27 live-call follow-up:** the owner completed a telephone call and
a FaceTime video call with clear video and audio through **Loopback**, with
**no audible audio distortion** on the physical X299 / `26B131`.
[Result alongside the Loopback permission repair](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/DECEMBER-26-DEVICE-PERMISSIONS.md#december-27-follow-up-telephone-and-facetime-calls-with-loopback).

### December 25: native LG HDR restored

**December 25 HDR follow-up:** on the physical X299/Radeon VII, the owner now reports **artifact-free HDR/SDR switching with original RadeonBoost enabled**. Disabling only `LGUltraWide.kext` in the EFI restores the monitor's 384-byte HDR-capable EDID, replacing the old 256-byte no-HDR override. System XID **972053**, scoped RenderBox and full-sync remain unchanged; no new System snapshot was created. [Evidence, build and existing-EFI instructions](docs/RADEON-VII-HDR.md). This is specific to the tested LG 34WK95U-W (macOS display name: LG HDR 5K); dogansan's RX 6800 XT HDR artifacts remain open and galisrule's RX 6900 XT HDR remains untested.

<a href="screenshots/images/december-25-native-hdr/hdr-enabled-lg-5k.png"><img src="screenshots/images/december-25-native-hdr/hdr-enabled-lg-5k.png" alt="Physical X299 Radeon VII with LG 34WK95U-W: LG HDR 5K Displays settings at 60 Hz with High Dynamic Range switched on" width="420"></a>

*Physical X299/Radeon VII: LG 34WK95U-W (LG HDR 5K in macOS), 60 Hz, High Dynamic Range enabled. Original RadeonBoost and the disabled LG override were verified separately; artifact-free HDR/SDR switching is the owner's observed result.*

### December 24 breakthrough: flicker-free transparent Glass on Radeon VII

**A Christmas present from [proshkin2019](https://github.com/proshkin2019) to
all of us:** our HAO adaptation of his
[v20 Metal/ring-sync package](https://github.com/nullmoth/liberator/issues/88#issuecomment-8030911703)
has produced an owner-reported **flicker-free Spotlight, Apps,
AppleMonitorCenter and Magic EFI Plus** result on the physical Radeon VII/X299
under `26B131`, with **Reduce Transparency and Increase Contrast both off**.
The scoped RenderBox and MPSGraph helper remain unchanged; no diagnostic filter
is carried into the successful snapshot. [Watch the demonstration](https://youtu.be/85fCpgX5zas).

The full installed inventory/signatures and **12/12 Metal files** passed.
Metal render/compute, private heap, MPSGraph and OpenCL readback also passed.
The new snapshot has its own uptime; this does not inherit the earlier
48-hour scoped RenderBox result. [Physical evidence](evidence/radeonvii-christmas-metal-sync-physical-26b131.json).

**New independent SDR hardware report — December 24:** [dogansan reports a flicker-free SDR desktop on Z790/Gigabyte RX 6800 XT](docs/DECEMBER-24-RX6800XT-SDR.md), Golden Gate `26B131`, XID **62987**, with **Reduce Transparency off** and Geekbench 7 Metal **133,000**. **HDR remains open:** dynamic black boxes move with the cursor. All **12/12 supplied installed hashes** and the overlay manifest now match our published reference, including the retained MPSGraph helper. Native snapshot/fallback verification, strict-signature output and the active WindowServer synchronization line have been supplied by the tester. The benchmark file, fresh OpenCL/RenderBox hash lists and longer-uptime checks remain separate evidence.

**RX 6900 XT / Z370 full-sync result:** [galisrule reports flicker-free SDR](docs/RX6900XT-FULL-SYNC-RESULT.md), Golden Gate `26B131`, XID **280278**, with **Reduce Transparency and Increase Contrast both off**. Geekbench 7.1.0 **Metal 138,539** and **OpenCL 119,209** each completed **11/11 valid workloads**; Metal render/compute, private-heap, MPSGraph and OpenCL readbacks passed. The tester reports **12/12 Metal files**, strict signatures and native/fallback verification, with the **24/24 OpenCL set and existing scoped RenderBox retained**. **HDR is untested; reported desktop sluggishness and startup display delay remain open.** The supplied manifest/helper hashes match our reference; the complete new installed Metal hash list and original benchmark files have not been supplied.

The complete successful HAO synchronization combination — shared WindowServer
queue, SDR/HDR ring tracking, commit-time Managed notification and bounded
completed waiting — is integrated in **13/13 independently rebuilt outputs**:
the ten supported family candidates plus Radeon VII and the two exact
RX 6800 XT/RX 6900 XT MPSGraph configurations. All ten family role-to-final
build routes were exercised. **The separate RX 6800 XT and RX 6900 XT
MPSGraph branches now have contributor-tested SDR results above; their
verification depth and open issues differ. The other ten outputs need
their own hardware tests.** Unsupported macOS GPU models are not added.

**Start here:** [current full-sync build, exact inputs, hashes and native
snapshot-update/rollback guide](docs/CHRISTMAS-METAL-SYNC.md)
· [13-way build evidence](evidence/christmas-metal-sync-offline-26b131.json)
· [offline HAO scope checks](evidence/christmas-metal-sync-offline-scope-26b131.json).

### December 24: native snapshot deployment and rollback

**Native snapshot deployment and rollback — December 24:** the supplied
[`--check` / `--deploy` / `--rollback` helper](docs/SNAPSHOT-ROLLBACK.md)
uses native `bless --snapshot UUID` with a fixed, verified stable fallback.
The current post-install guides use this helper rather than HAO's live
revert. Native selection and a one-file deployment have been exercised on
the physical X299; each GPU retains its separately documented test status.

### December 23 checkpoint: Intel HD/UHD and RenderBox ring-sync

The following checkpoint records the earlier ring-only implementation.
Use the December 24 guide above for the complete current synchronization output.

We resolved the Metal-driver header-space obstacle without changing EFI,
BootKC or boot-policy settings: the scoped RenderBox helper carries
the ring-sync library for **six Intel HD/UHD/Iris families** and Polaris.
Vega 10, shared Navi 21 and Navi 23 use a direct Metal-bundle carrier. All
**10/10 family candidates** have been built twice on the Intel X299, matched
file for file, passed strict code-signature checks and passed HAO patch-scope
dry runs. This is a significant **reproducible offline integration** result
across the documented legacy graphics families. See the [complete pinned
build and snapshot guide](docs/RINGSYNC-FAMILY-BUILD.md), [per-family status
matrix](docs/STACK-PARITY-26B131.md) and [hash evidence](evidence/family-ringsync-offline-26b131.json).

The ring-sync code follows [proshkin2019's upstream dual-surface work](https://github.com/nullmoth/liberator/issues/88#issuecomment-7957288840),
whose separate license is retained in local build storage. The new family
overlays have **not** been installed or physically tested on those GPUs.
Our separately built Radeon VII snapshot has a strong but incomplete physical
flicker improvement. Dogansan has now [reported a physical boot of the separate
exact-input RX 6800 XT ring-sync trial](evidence/navi21-z790-ringsync-physical-26b131.json):
HDR active, Geekbench 7 Metal `132,877`, with display flicker still present.
Its visual improvement and installed 12/12 file check are not yet reported.
A signed offline build does not establish an accelerated Intel boot or a
universal flicker fix.

**Immediate flicker-free setting observed on Radeon VII/X299:** In **System
Settings → Accessibility → Display**, turn **Reduce Transparency** **on**
(German UI: **Systemeinstellungen → Bedienungshilfen → Anzeige → Transparenz
reduzieren**). The owner repeated the switch on/off three times on ring-sync
snapshot XID `925717`: visible flicker in the tested UI, including Spotlight
and Apps, disappeared when on and returned when off. No reboot or System
snapshot change was needed. Dock, menu bar and affected window backgrounds
became dark and opaque on that installation. This reversible user setting
does not fix transparent Glass and is **not a hardware result for the ten
offline family candidates**. [Physical observation and limits](docs/AMD-RINGSYNC-TRIAL.md#reduce-transparency-accessibility-workaround-on-x299).

### Current scoped RenderBox source update

The corrected host policy and FileProvider initialization fix are integrated
into the **RX 6800 XT, shared Navi 21, Navi 23 `73ff`, selected Polaris and
Vega 10 RenderBox source candidates**, each with its own GPU guard. The
[source and test guide](docs/SCOPED-RENDERBOX-TRIAL.md) shows a four-file
first-install overlay and a three-file post-install snapshot update that
preserves an existing shader resource.

The change responds to systemwide lag that appeared after broad RenderBox
activation on our Radeon VII/X299. The corrected X299 snapshot retained
widgets, dynamic icons, the first-login clock and working iWork/iCloud
windows through **48 hours 15 minutes of reported fluid operation** on the
earlier scoped RenderBox snapshot. The later Radeon VII ring-sync snapshot
has a separate early physical result. Dogansan has now
also [reported a physical boot of the corrected scoped `rx6800xt` profile](evidence/navi21-z790-scoped-renderbox-physical-20261221.json)
on his Z790/RX 6800 XT, with widgets, live Dock icons, iWork and System
Settings working in the immediate post-boot check. The separate shared Navi
21, Polaris and Vega 10 source variants retain their own test boundaries.
[bliss95 now reports scoped RenderBox on Navi 23/B360](docs/DECEMBER-27-NAVI23-B360-USER-REPORT.md);
exact installed-reference correspondence is not established. The
RX 6800 XT long-uptime test remains separate. Flicker persisted at that
scoped-only checkpoint; the [December 24 full-sync report](docs/DECEMBER-24-RX6800XT-SDR.md)
now records flicker-free SDR with matching supplied 12/12 hashes and active
WindowServer synchronization output; HDR artifacts remain open.

### Featured physical milestone: Z790 with RX 6800 XT

**New independent SDR hardware report — December 24:** [dogansan reports a flicker-free SDR desktop on Z790/Gigabyte RX 6800 XT](docs/DECEMBER-24-RX6800XT-SDR.md), Golden Gate `26B131`, XID **62987**, with **Reduce Transparency off** and Geekbench 7 Metal **133,000**. **HDR remains open:** dynamic black boxes move with the cursor. All **12/12 supplied installed hashes** and the overlay manifest now match our published reference, including the retained MPSGraph helper. Native snapshot/fallback verification, strict-signature output and the active WindowServer synchronization line have been supplied by the tester. The benchmark file, fresh OpenCL/RenderBox hash lists and longer-uptime checks remain separate evidence.

**Earlier physical progression:**

Dogansan reports reaching the **Golden Gate 27.2.1 (`26B131`) desktop on
physical Z790 hardware** using the HAO image built with this repository's
five-bundle Navi 21 userspace candidate. The guarded image transfer passed
readback and EFI checks. RX 6800 XT DisplayPort output, Ethernet and System
Settings work in his reported boot. His first-boot report shows Metal 3 in
System Profiler, loaded X6000 kexts and an IORegistry graphics accelerator;
Later physical probes report successful Metal render/compute readback,
OpenCL compilation/readback, accelerated OpenGL contexts and H.264/HEVC
VideoToolbox encode sessions. In later Golden Gate snapshots, Finder navigation and the Control
Center panel work; its disabled Wi-Fi/Bluetooth controls are visible. An
`msdos` EFI volume auto-mounted, one exFAT volume passed read/write and eject,
and the physical RX 6800 XT RenderBox probe passed explicit destination-copy
readback (`0/256` mismatches) while native framebuffer read failed
(`256/256`). **Two later physical RenderBox stages succeeded:** the
IconServices-only trial plus per-user cache recovery restored Finder, Dock
and application icons; the broader XID `11402` trial brought back the
network/Wi-Fi menu bar icon and dropdown, the live Dock Calendar icon and
Liquid Glass in the initial spot test. He subsequently reported Finder/Dock
flicker during some operations that persists until reboot. [Dogansan's reported hashes
and snapshot results](evidence/navi21-z790-renderbox-physical-20261219.json)
are recorded separately. A subsequent OpenCL overlay and MPSGraph heap
adapter enabled the reported Geekbench 7 Metal (126,800) and OpenCL runs;
licensed NTFS/extFS drivers mounted volumes in Finder. See the
[post-boot qualification report](evidence/navi21-z790-qualification-20261219.md)
for exact test scope and installed hashes. A [later scoped RX 6800 XT snapshot](evidence/navi21-z790-scoped-renderbox-physical-20261221.json)
passed its initial boot, widget, live-icon, iWork and System Settings checks.
Long-uptime testing and sustained video work remain open. The subsequent
December 24 full-sync report above supersedes this earlier SDR flicker status;
HDR artifacts remain open.
The OpenCL source, 24-file reference manifest and documented MPSGraph
patch/sign sequence are in
[dogansan's PR #1](https://github.com/kgp-macPro/HAO-Graphics-Stacks/pull/1).
The independent shared MPSGraph source builds a complete signed bundle;
dogansan physically tested its exact 11-file output on his RX 6800 XT.
Compute passed, while Dock, Control Center, Terminal and Finder rendering
artifacts remain.

Thank you to [dogansan](https://github.com/dogansan) for testing the Z790 /
RX 6800 XT stack on physical hardware, recording the snapshot hashes and
remaining UI failures, and contributing the sanitized OpenCL and MPSGraph
source, builder and manifests in [merged PR #1](https://github.com/kgp-macPro/HAO-Graphics-Stacks/pull/1).

**[Z790: start from zero](ports/z790-navi21/START-HERE.md)**
· **[RX 6800 XT build and installation guide](ports/z790-navi21/BUILD.md)**
· **[post-boot fix plan](ports/z790-navi21/POST-BOOT.md)**
· [physically tested RenderBox stages and icon-cache recovery](ports/z790-navi21/RENDERBOX-TRIAL.md)
· [reported hardware summary](ports/z790-navi21/README.md#reported-hardware-summary)
· [Navi 21 graphics stack evidence](stacks/NAVI21.md)

The Z790 route complements the [X299/Radeon VII build guide](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/BUILD.md).
The HAO foundation is shared; board EFI, GPU donors, image checks and
physical results remain separate. This report is a successful physical boot
and a reported physical graphics qualification for one RX 6800 XT. The
[optional shared Navi 21 compute trial](docs/NAVI21-COMPUTE-TRIAL.md) uses
the PR source but has only been checked offline for other Navi 21 IDs.
The [RX 6800 XT and Radeon VII ring-sync flicker trial](docs/AMD-RINGSYNC-TRIAL.md)
builds three-file snapshot overlays without changing scoped RenderBox. The
Radeon VII variant has now [booted on the physical X299](evidence/radeonvii-ringsync-physical-20261223.json):
apps and Dock are stable and System Settings > Appearance no longer triggers
flicker, while Spotlight and a few menu bar surfaces still show residual
transparency changes. Dogansan subsequently [reported booting the RX 6800 XT
trial](evidence/navi21-z790-ringsync-physical-26b131.json), with HDR active
and Geekbench 7 Metal `132,877`; flicker still occurs and its change from the
previous snapshot is not yet established.

For maintenance and contributions, see [UPDATING](UPDATING.md) and
[CONTRIBUTING](CONTRIBUTING.md). Every PR receives an offline manifest, licence
and checksum check; hardware claims require a separate human review.

## Graphics cards and test status

Intel builders: the [Xcode selection, staging-permission and hash-recovery
guide](docs/INTEL-BUILD-REPRODUCIBILITY.md) provides read-only comparisons,
guarded corrections into new copies and a Kaby role/full-sync resume route.
Existing reference hashes are unchanged; the reported ZBook signing variant,
including scoped RenderBox, was reproduced and recovered locally. The
tester-host rerun has now passed with matching final role/Full-Sync hashes.
Physical qualification remains pending. Continue through
the [public ZBook handoff](docs/ZBOOK-UHD630-BUILD.md) for role registration
and the final combined scoped RenderBox/Full-Sync snapshot.

The [candidate parity and installation matrix](docs/STACK-PARITY-26B131.md)
separates the common offline GPU/RenderBox baseline from the two physical
branches and the new, driver-specific ring-sync trial. It also distinguishes
a fresh HAO image from a post-install snapshot update.

This index links each GPU family to its available material and summarizes
its status for **HAO Golden Gate `26B131`**. A physical result
applies only to the named card and machine. An **offline candidate** has been
built and checked as files but has not booted on that GPU; a **source
candidate** or upstream reference is earlier research. The rows follow AMD
generations first, then Intel HD graphics. Check each card page for exact PCI
IDs, inputs and remaining tests before using its material.

The [pinned KDK PCI-binding audit](docs/AMD-KERNEL-PCI-BINDING.md) now checks
the RX 6600 `73ff`, selected Polaris and Vega 10 IDs as stock matches. It
also supplies **offline, opt-in personality edits** for Navi 21 `73af` and
`73a5` at the correct HAO build stage. A PCI match is not a successful boot
or graphics test.

The [shared Navi 21 source candidate](stacks/NAVI21-SHARED-RENDERBOX.md)
covers the effective IDs selected for RX 6800, RX 6800 XT, RX 6900 XT and
RX 6950 XT **as a guarded RenderBox trial**. The PCI audit and each card's
board-specific image remain separate steps; dogansan's RX 6800 XT result
does not qualify the other models.

Dogansan's [RX 6800 XT OpenCL and MPSGraph PR source](opencl-mpsgraph/README.md)
is included as source. The [shared Navi 21 compute work](docs/NAVI21-COMPUTE-TRIAL.md)
has a complete offline OpenCL set (24/24) and signed MPSGraph bundle
(11/11 against its generated manifest) without dogansan's backup. The
shared MPSGraph helper has a physical result on dogansan's RX 6800 XT
(`1002:73bf`): Metal readback passed and Geekbench 7 Metal completed all
11 workloads. Galisrule then [reported the same installed 11-file output on
an RX 6900 XT (`1002:73bf`)](evidence/navi21-rx6900xt-mpsgraph-physical-20261223.json):
Metal and MPSGraph readback passed, and Geekbench 7.1.0 Metal completed with
score `138,665` after previously aborting in Background Blur. Its other Navi
21 IDs remain untested. On a [separate OpenCL snapshot](evidence/navi21-rx6900xt-opencl-physical-20261223.json),
galisrule then passed a 1,024-word readback and all 11 Geekbench 7.1.0
OpenCL workloads at score `121,447`, compared with an earlier score of zero.
Geekbench Metal was rerun on that combined snapshot with all 11 workloads
valid and score `136,904`. A later [exact-input ring-sync snapshot](evidence/navi21-rx6900xt-ringsync-physical-26b131.json)
booted with 12/12 installed files and passed Metal/OpenCL tests, but galisrule
reported no flicker improvement and possibly slight worsening on that older
ring-only snapshot. The later [full-sync result](docs/RX6900XT-FULL-SYNC-RESULT.md)
is SDR flicker-free, with Metal/OpenCL passed; HDR is untested and reported
sluggishness remains open.
This is not a complete bootable
GPU installation or board EFI.
The following paragraph describes the earlier ring-only checkpoint; the
full-sync reports above supersede its SDR visual status.

The earlier [ring-sync trial](docs/AMD-RINGSYNC-TRIAL.md) builds on the exact
tested 11-file MPSGraph bundle for RX 6800 XT and RX 6900 XT, and separately
on the current Radeon VII bundle. The [RX 6900 XT variant](evidence/navi21-rx6900xt-ringsync-offline-26b131.json)
was built twice on X299 and passed 12/12 signature and disposable-root patch
checks. Its [physical snapshot](evidence/navi21-rx6900xt-ringsync-physical-26b131.json)
booted and passed compute tests; visual benefit was not reported. The Radeon VII variant has an early physical improvement report,
while dogansan reports a clean RX 6800 XT boot and Metal benchmark on the
separate exact-input variant. Its flicker benefit and 12/12 installed hashes
remain unconfirmed in the public report.

| GPU | Source and implementation | HAO Golden Gate result |
| --- | --- | --- |
| Polaris RX 560/570/580 (`67df`, `67ef`, `67ff`, `67e3`) | [Bronze/X4000 userspace and HAO role](stacks/POLARIS.md), [offline role procedure](docs/AMD-LEGACY-HAO-ROLE.md), guarded RenderBox source | **Offline candidate:** five-bundle userspace and HAO extensions role built and checked locally. A board-specific image, physical display, GPU acceleration and RenderBox remain untested. |
| RX Vega 56/64 (`1002:687f`, Vega 10) | [X5000 userspace and HAO role](stacks/VEGA10.md), [offline role procedure](docs/AMD-LEGACY-HAO-ROLE.md), guarded RenderBox source | **Offline candidate:** five-bundle userspace and HAO extensions role built and checked locally. A board-specific image, physical display, GPU acceleration and RenderBox remain untested. Radeon VII is a separate Vega 20 result. |
| Radeon VII | [Source and tested helper binaries](drivers/radeon-vii-26b131/README.md) and [full X299 build path](stacks/RADEON-VII.md) | **Physically tested** on our X299; local Apple Vega 20 driver inputs required.  **[December 25 HDR follow-up](docs/RADEON-VII-HDR.md):** owner reports artifact-free HDR/SDR switching with original RadeonBoost after disabling the old LG EDID override; same System snapshot. |
| Navi 10 RX 5700 / RX 5700 XT (`1002:731f`) | [Complete candidate](stacks/NAVI10.md), [build with Scoped RenderBox and Full-Sync](docs/NAVI10-731F-BUILD.md) | **Offline checked:** two matching complete builds, signatures/manifests, PCI guard and inactive-helper checks. **All hardware tests OPEN**; board-specific collection/EFI integration remains separate. |
| Navi 23 RX 6600/6600 XT (`1002:73ff`) | [X6000 userspace and offline HAO role](stacks/NAVI23.md), [role procedure and hashes](docs/OFFLINE-EXTENSIONS-ROLES.md), guarded RenderBox source | **[User-reported flicker-free RX 6600 XT desktop](docs/DECEMBER-27-NAVI23-B360-USER-REPORT.md):** bliss95, ASUS B360 / i5-8400 / `26B131`, with scoped RenderBox, synchronization/MPSGraph activation, shader compilation, video and OpenGL/OpenCL results reported. Follow-up reports flicker-free transparent Glass and stable sleep/wake; supplies 11 Metal / 7 RenderBox hashes and activation/dependency output. Local variant, not an identical generic Full-Sync artifact. HDR/extended stability not qualified. Offline role references are unchanged; other Navi 23 IDs remain excluded. **First Ryzen milestone:** [artefvck reports an RX 6600 desktop boot on Ryzen 5 3400G](docs/DECEMBER-29-RYZEN-NAVI23-PICASSO-USER-REPORT.md) after an unreviewed Zen+ workaround; its post-installation remains OPEN. |
| Ryzen Picasso APU (`1002:15d8`), contributor path only | [artefvck’s separate Ryzen boot report](docs/DECEMBER-29-RYZEN-NAVI23-PICASSO-USER-REPORT.md); TurboAPU named in the preceding issue report | **User-reported desktop boot**, alongside Navi 23, on Ryzen 5 3400G / preceding `26B131` baseline. Zen+ patch unreviewed; post-installation, exact driver provenance and graphics qualification OPEN. No maintained HAO Picasso package; outside the `navi23-73ff` guard. |
| RX 6800 XT (`1002:73bf`) on ASUS Z790 Dark Hero | [Integrated Navi 21 candidate and exact Z790 build](ports/z790-navi21/BUILD.md), [post-boot results](ports/z790-navi21/POST-BOOT.md), [RenderBox stages](ports/z790-navi21/RENDERBOX-TRIAL.md), [scoped snapshot evidence](evidence/navi21-z790-scoped-renderbox-physical-20261221.json), [later qualification](evidence/navi21-z790-qualification-20261219.md), [OpenCL/MPSGraph source PR](opencl-mpsgraph/README.md) | **Contributor-reported physical graphics success:** earlier DisplayPort desktop, scoped RenderBox/widgets/live icons, iWork/System Settings and Metal/OpenCL/OpenGL/video probes are recorded in the linked reports. **Latest full-sync SDR test:** dogansan reports a flicker-free Dock, Finder, Control Center and Spotlight with Reduce Transparency off on XID `62987`, Geekbench 7 Metal **133,000**. **HDR cursor-following black boxes remain open.** [Current SDR/HDR report](docs/DECEMBER-24-RX6800XT-SDR.md); **12/12 supplied installed hashes and manifest match the published output**, with supplied native/fallback, strict-signature and WindowServer activation checks. Benchmark file, fresh OpenCL/RenderBox hashes and sustained stability remain separate. Long-uptime stability remains separate. The older `132,877` ring-only result is historical. |
| Shared Navi 21 source candidate: RX 6800/6800 XT/6900 XT/6950 XT (effective `73bf`, `73af`, `73a5`) | [Navi 21 stack and offline HAO role](stacks/NAVI21.md), [role procedure and hashes](docs/OFFLINE-EXTENSIONS-ROLES.md), [shared RenderBox source](stacks/NAVI21-SHARED-RENDERBOX.md), [complete compute source](docs/NAVI21-COMPUTE-TRIAL.md) | **Offline HAO role:** twice built and matched in HAO hash scope; `73bf` already matches the donor and missing `73af`/`73a5` PCI personalities are added in the local role. OpenCL reproduced 24/24 and MPSGraph 11/11 separately. Dogansan physically tested the `73bf` RX 6800 XT compute output; galisrule reports the same [11-file MPSGraph output](evidence/navi21-rx6900xt-mpsgraph-physical-20261223.json) and a [separate 24-file OpenCL snapshot](evidence/navi21-rx6900xt-opencl-physical-20261223.json) on an RX 6900 XT, with completed Geekbench Metal and OpenCL runs. Metal completed again on the combined snapshot at `136,904`. An exact-input [ring-sync snapshot](evidence/navi21-rx6900xt-ringsync-physical-26b131.json) then booted and passed Metal/OpenCL tests, but no flicker improvement was reported at that checkpoint. The later [full-sync snapshot](docs/RX6900XT-FULL-SYNC-RESULT.md) is SDR flicker-free, with Metal **138,539**, OpenCL **119,209** and 11/11 valid workloads each; existing scoped RenderBox and compute fixes are retained. **HDR untested.** A [separate Runtime-only user report](docs/GALISRULE-RUNTIME-PERFORMANCE.md) describes improved responsiveness; sustained stability remains open. No fresh Z370 image/EFI or physical `73af`/`73a5` graphics result is claimed. |
| RDNA3 RX 7900 XTX/XT, 7800 XT/7700 XT, 7600 XT/7650 GRE/7600, 7400/7300 (nine desktop PCI/revision mappings) | [Common family source candidate](stacks/RDNA3.md), [build with Scoped RenderBox and Full-Sync](docs/RDNA3-FAMILY-BUILD.md) | **Offline checked:** actual builds, native member UUID link, strict signatures and CPU/source models. **All GG hardware tests OPEN**; experimental inherited-display SDR trial; full modesetting, HDR, media and sleep/wake open. |
| RDNA4 RX 9070 XT/9070/9070 GRE, AI PRO R9700, RX 9060 XT (`7550`, `7551`, `7590`; C8 excluded) | [Common family source candidate](stacks/RDNA4.md), [complete build with Scoped RenderBox and Full-Sync](docs/RDNA4-FAMILY-BUILD.md) | **Offline verified:** exact native-kernel UUID link, matching UI-component rebuilds, strict signatures and CPU checks. **All Golden Gate hardware tests OPEN**; RX 9060 non-XT mapping unqualified. |
| Intel Ivy Bridge HD 4000 | [Source candidate, HAO role and test guide](docs/intel/IVY-BRIDGE.md) | **Offline GPU, HAO role and separate RenderBox reproduced.** Lythka separately reports physical HD 4000 acceleration on MBP9,2; this exact package has no target EFI, BootKC or hardware test. |
| Intel Haswell HD 4200/4400/4600/5000, Iris 5100/Pro 5200 | [Source candidate, HAO role and test guide](docs/intel/HASWELL.md) | **Offline GPU, HAO role and separate RenderBox reproduced;** target EFI, BootKC and hardware test open. Exact PCI mapping matters. |
| Intel Broadwell HD 5300/5500/5600/6000, Iris 6100/Pro 6200 | [Source candidate, HAO role and test guide](docs/intel/BROADWELL.md) | **Offline GPU, HAO role and separate RenderBox reproduced;** no exact-package acceleration test. |
| Intel Skylake HD 515/520/530, Iris 540/550/Pro 580 | [Source candidate, HAO role and test guide](docs/intel/SKYLAKE.md) | **Offline GPU, HAO role and separate RenderBox reproduced;** target EFI, BootKC and hardware test open. HD 510 excluded. |
| Intel Kaby/Coffee/Comet HD 615/620/630, Iris Plus 640/645/650/655, UHD 617/620/630 | [Source candidate, HAO role and test guide](docs/intel/KABY-COFFEE-COMET.md) | **Offline GPU, HAO role and separate RenderBox reproduced;** exact-package Metal readback remains open. HD 610/UHD 610 excluded. |
| Intel Ice Lake Iris Plus G4/G7 (`8a5a`, `8a5c`, `8a51`, `8a52`, `8a53`) | [Source candidate, HAO role and test guide](docs/intel/ICE-LAKE.md) | **Offline GPU, HAO role and separate RenderBox reproduced;** target EFI, BootKC and hardware test open. G1 excluded. |
| Intel Tiger Lake Iris Xe (`8086:9a49` only in GG1) | [Original source port and complete build guide](docs/IRIS-XE-9A49-BUILD.md) | **Offline built and exact-UUID linked**, with Xe GPUBundles, scoped RenderBox and Full-Sync. Owner Surface EFI/full-image binding and all physical GPU/display tests remain open. The original GG1 package is unchanged; four additional IDs use the separate GG2 guide. |
| Intel Tiger Lake Xe-LP (`8086:9a40`) | [GG2 family build and qualification guide](docs/XE-LP-FAMILY-BUILD.md) | **Offline built twice and exact-UUID linked**, with 81-file userspace, scoped RenderBox and Full-Sync. All physical GPU/display/workload tests pending. |
| Intel Tiger Lake Xe-LP (`8086:9a59`) | [GG2 family build and qualification guide](docs/XE-LP-FAMILY-BUILD.md) | **Offline built twice and exact-UUID linked**, with 81-file userspace, scoped RenderBox and Full-Sync. All physical GPU/display/workload tests pending. |
| Alder Lake-S UHD 770 (`8086:4680`) on a compatible Z690/Z790 CPU/board | [GG2 family build and qualification guide](docs/XE-LP-FAMILY-BUILD.md) | **Offline built twice and exact-UUID linked**, using the upstream ADLS small-GT path, scoped RenderBox and Full-Sync. All physical tests pending; owner-board EFI required. |
| Raptor Lake-S UHD 770 (`8086:a780`) on a compatible Z690/Z790 CPU/board | [GG2 family build and qualification guide](docs/XE-LP-FAMILY-BUILD.md) | **Offline built twice and exact-UUID linked**, using the upstream ADLS small-GT path, scoped RenderBox and Full-Sync. All physical tests pending; owner-board EFI required. |
| Core Ultra 200S: exact Intel `8086:7d67` | [WTLIntelGfx/XeGfx source candidate](stacks/CORE-ULTRA-200S.md), [complete build guide](docs/CORE-ULTRA-200S-7D67-BUILD.md) | **Offline checked, all hardware tests OPEN.** Kernel, HAOWTLMetal/ANV, Scoped RenderBox and Full-Sync are intentionally bound to `26B131` / Darwin `27.2.0`. No family-wide 200S/200S Plus qualification or later-build compatibility. |

The table is an index, not an interchangeable driver or EFI list. The next
section points to the appropriate build or test path for each group.
The [scoped RenderBox revision](docs/SCOPED-RENDERBOX-TRIAL.md) is a later
source candidate; its physical status is stated separately from the earlier
driver and RenderBox results in the table.

## The simple path for a tester

1. Find your **effective PCI device ID** in the table above. Check the card's
   revision, any OpenCore spoof and the exact Golden Gate build. Use a
   recoverable test installation and an EFI made for your board.
2. For the two documented physical routes, follow the matching guide:
   [Radeon VII on X299](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/BUILD.md)
   or [RX 6800 XT on Z790](ports/z790-navi21/BUILD.md). Their EFIs and image
   instructions are specific to those machines.
3. For another AMD card, start with the candidate for its exact family:

   - **Polaris RX 560/570/580 or Vega 56/64:** build the
     [offline HAO extensions role](docs/AMD-LEGACY-HAO-ROLE.md) from your own
     matching Tahoe inputs and select it in your board's image recipe. Their
     [KDK PCI personalities already match](docs/AMD-KERNEL-PCI-BINDING.md). No
     physical HAO result has been reported for these roles.
   - **RX 5700 / RX 5700 XT (`1002:731f`, Navi 10):** use the
     [complete two-build candidate guide](docs/NAVI10-731F-BUILD.md) for the
     X6000 role, Scoped RenderBox and final Full-Sync. Offline checks pass;
     board/image integration and all hardware tests remain open.
   - **RX 6600/6600 XT (`1002:73ff`, Navi 23):** use the
     [offline X6000 userspace candidate](stacks/NAVI23.md) and its
     [already-matching KDK personalities](docs/AMD-KERNEL-PCI-BINDING.md)
     as starting points. The offline HAO role is now built; a linked BootKC,
     board image and physical test are still needed.
   - **RX 6800, RX 6900 XT or RX 6950 XT (Navi 21):** review the
     [shared, PCI-gated RenderBox source candidate](stacks/NAVI21-SHARED-RENDERBOX.md)
     alongside the [Navi 21 stack record](stacks/NAVI21.md). After a visible,
     accelerated desktop, treat the [OpenCL and MPSGraph review](docs/NAVI21-COMPUTE-TRIAL.md)
     as source complete: MPSGraph has post-install results on one RX 6800 XT and
     one RX 6900 XT; the RX 6900 XT also has a separate OpenCL snapshot result.
     The existing `73bf` driver route is documented there; `73af` and `73a5` now have an
     [optional offline PCI-matching trial](docs/AMD-KERNEL-PCI-BINDING.md)
     that still needs a linked BootKC and hardware test. RenderBox source is not a
     complete driver or EFI. Dogansan's Z790/RX 6800 XT whole-system report
     and galisrule's Z370/RX 6900 XT post-install compute report have separate
     test boundaries.
4. For [Intel HD graphics](stacks/INTEL-IGPU.md), follow the record for your
   exact generation and machine. The five source candidates have offline
   builds, while the separate HD 5500 report has not demonstrated hardware
   acceleration. The [common RX-7000 source route](docs/RDNA3-FAMILY-BUILD.md) now builds the experimental native SDR boot trial with Scoped RenderBox and Full-Sync; all hardware tests remain open. The separate
   [RDNA4 family route](docs/RDNA4-FAMILY-BUILD.md) now builds the common
   RX 9000 candidate with Scoped RenderBox and Full-Sync; its hardware
   tests remain open.
5. After a physical test, send the source, reproducible build steps and a
   redacted [hardware report](CONTRIBUTING.md) by PR. Record display output,
   shader/readback, RenderBox and stability separately. Only the verified
   card/build result can move into [tested](tested/README.md).

The Radeon VII directory contains our **finished x86_64 helper binaries**,
their hashes and exact scope. They do not replace Apple's Vega 20 driver, so
the complete local graphics stack still needs the owner's Apple donor inputs.
Other GPU entries link to their original authors and specify each reported
test scope. A future HAO-specific package in this repository
will include source and build instructions in Git, with the corresponding
binary and hashes in a release only after a physical result and a
component-by-component licence review. Candidate research may be recorded
here before hardware validation, always labelled as such.

## Scope and licences

This repository covers the documented AMD and Intel GPU paths. An Intel
result is specific to its graphics generation and machine; the HD 4000,
HD 5500 and HD 630 paths are not interchangeable. Ryzen APUs remain outside
the maintained driver-package/build scope. The separate [Picasso desktop-boot
user report](docs/DECEMBER-29-RYZEN-NAVI23-PICASSO-USER-REPORT.md) is recorded with its unreviewed Zen+
workaround and open post-installation; it does not add an APU package or
extend a Navi 23 GPU guard. Our original documentation and helpers are [MIT-licensed](LICENSE).
Each new driver directory retains its own licence and notices. Upstream
driver code, firmware and Apple files retain their own terms; see
[third-party sources and notices](THIRD-PARTY.md). Nothing in this repository
changes the licensing of NullMoth, RX4Darwin or Apple software.

## Credits

- **[artefvck](https://github.com/artefvck):** the [first user-reported successful
  Ryzen build reaching the desktop in this project](docs/DECEMBER-29-RYZEN-NAVI23-PICASSO-USER-REPORT.md), on Ryzen 5 3400G
  with Navi 23 and Picasso, and the supplied screenshots. Thank you for the
  investigation and persistence. The announced Zen+ workaround is unreviewed;
  graphics/desktop post-installation and exact package qualification remain open.

- **Navi 10 RX 5700 / RX 5700 XT integration:** Apple donor/native components,
  [lythka/HAO](https://github.com/lythka/hao),
  [NullMoth/RenderBox](https://github.com/nullmoth/liberator) and
  [proshkin2019/Full-Sync](https://github.com/proshkin2019) provide the component
  foundations. KGP/Codex implemented the [731f candidate and offline checks](docs/NAVI10-731F-BUILD.md).
  Original licences remain in force; all hardware tests are open.


- **[watchthelight / WTLIntelGfx/XeGfx](https://github.com/watchthelight-labs/WTLIntelGfx):**
  primary driver foundation for the separate [Core Ultra 8086:7d67 / 26B131 candidate](docs/CORE-ULTRA-200S-7D67-BUILD.md).
  FreeBSD/LinuxKPI/i915, Intel, NullMoth's inherited carrier/display work,
  steelbrain/Metal2Vulkan, Mesa/ANV/libdrm, Khronos, LLVM/Rust/MacPorts and NVIDIA
  header authors retain their component credits and licenses. lythka/HAO,
  vit9696/Acidanthera, NullMoth/RenderBox and proshkin2019/Full-Sync retain their
  existing attribution. KGP/Codex implemented this HAO integration, namespaced
  carrier, scoped UI and offline checks. **Exact 26B131 binding retained; all
  hardware tests OPEN.** [License boundaries and source notices](tools/core_ultra/NOTICE.md).


- **Common RDNA3 source and targeted ports:** **[Sunneva N. Mariu/RX4Darwin](https://github.com/RX4Darwin/AMDRadeonRDNA4.kext)** and **[NullMoth](https://github.com/nullmoth/nvidia-macos-driver)** provide the v0.5.0/GEN=3 foundation; **[Helemen7/RedNavi](https://github.com/Helemen7/RedNavi)** supplies selected BSD GC11 clear-state logic and **[leolivm/Vermilion](https://github.com/leolivm/vermilion)** selected canonical queue-address handling. AMD/Linux, Mesa/AddrLib, LLVM, vit9696/Acidanthera, lythka/HAO, NullMoth/RenderBox and proshkin2019/Full-Sync retain their component credits. KGP/Codex implemented the [common HAO source candidate, proof-gated UI integration and offline checks](docs/RDNA3-FAMILY-BUILD.md). Original [notices and licenses](tools/rdna3/NOTICE.md) are retained; all Golden Gate RDNA3 hardware tests remain open.

- **[bliss95](https://www.insanelymac.com/forum/profile/1215226-bliss95/):**
  the first [user-reported accelerated Navi 23 desktop](docs/DECEMBER-27-NAVI23-B360-USER-REPORT.md)
  on ASUS B360 / i5-8400 / RX 6600 XT / `26B131`, with a detailed working
  configuration, screenshot and follow-up documenting flicker-free operation,
  component hash inventories and synchronization activation. Thank you for sharing it.
  Also reported the separate [Setup Assistant account-preparation workaround](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/SETUP-BYPASS-USER-WORKAROUND.md),
  recorded with its limits and without changing the standard installation route.
  Also supplied the [LuLu 4.6.0 Tahoe-migration activation report](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/DECEMBER-28-LULU-USER-REPORT.md) and its screenshot; thank you.


- **[b00t0x and WhateverXe contributors](https://github.com/b00t0x/WhateverXe):**
  WhateverXe 0.9.0, AppleIntelTGLCompat and [WhateverXe Graphics 0.4.6](https://github.com/b00t0x/WhateverXe-Graphics/releases/tag/v0.4.6)
  are the foundation of the separate [experimental Iris Xe 9a49 HAO port](docs/IRIS-XE-9A49-BUILD.md)
  and [four additional Tiger Lake/UHD 770 GG2 candidates](docs/XE-LP-FAMILY-BUILD.md).
  Their inherited notices remain intact; KGP/Codex implemented the HAO port,
  scoped integration and offline verification. Physical Xe qualification is open.

- **[Jeremy Legendre / TCCPlus](https://github.com/jslegendre/tccplus), Dortania and [NullMoth / Liberator](https://github.com/nullmoth/liberator):** technique, configuration documentation and reviewed API reference for the separate [X299 app-permission repair](docs/APP-DEVICE-PERMISSIONS.md). The source and exact physical attribution are hosted in HAO-X299.
- **KGP / HAO-X299:** Radeon VII adaptation, the two HAO helper binaries,
  physical X299 testing and this repository. Development and documentation
  were carried out with **Codex** as an assistant.
- **lythka and HAO contributors:** [HAO Patcher](https://github.com/lythka/hao-patcher)
  and [HAO Runtime](https://github.com/lythka/hao-runtime), the translation
  foundation for the X299 project. Our Intel family builds pin lythka's
  [HD 4000 HAO profile and Metal repairs](https://github.com/lythka/hao/tree/b3367205d7244fb4289a186cb487fea3f3a40235);
  his MBP9,2 result is a separate physical reference, not a test of our
  newly generated family packages.
- **[StefanAlMare](https://github.com/StefanAlMare):** His
  [MacBookPro9,1 Golden Gate record](https://github.com/StefanAlMare/GoldenGate-HAO)
  is an independent hardware and desktop comparison for the Intel guides.
  The X299 project also adapted his Finder/IconServices, Dock/SkyLight,
  Foundation and compressed-APFS work, as credited in the
  [X299 provenance](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/PROVENANCE.md).
  No Stefan Intel GPU binary is included in our new family outputs.
- **[dogansan](https://github.com/dogansan):** Physical Z790 / RX 6800 XT testing,
  snapshot hashes and graphics diagnostics, and the sanitized OpenCL and
  MPSGraph source, builder and manifests in [merged PR #1](https://github.com/kgp-macPro/HAO-Graphics-Stacks/pull/1).
  His [December 24 full-sync SDR hardware report](docs/DECEMBER-24-RX6800XT-SDR.md)
  records flicker-free SDR, matching supplied 12/12 hashes, signature/native
  checks and active synchronization output; HDR artifacts remain open.
- **[galisrule](https://www.insanelymac.com/forum/profile/848298-galisrule/):** Physical RX 6900 XT / Z370 verification of the
  shared MPSGraph and OpenCL fixes and the [later full-sync SDR result](docs/RX6900XT-FULL-SYNC-RESULT.md),
  including readbacks, benchmark outcomes, retained scoped RenderBox and
  the remaining responsiveness finding. HDR remains untested.
- **[proshkin2019](https://github.com/proshkin2019):** Published the
  [Liberator Community Kit ring-sync source](https://github.com/nullmoth/liberator/issues/88#issuecomment-7957288840),
  including independent tracking of `CoreDisplay Scanout` and
  `CoreDisplay Assembly` surfaces. We adapted that source locally for the
  HAO Radeon VII and RX 6800 XT trials and the separate offline Intel/AMD
  family candidates; his report did not test HAO.
  The HAO adaptation of his [v20 Metal/ring-sync package](https://github.com/nullmoth/liberator/issues/88#issuecomment-8030911703)
  brought the December 24 flicker-free Radeon VII result. We combined its
  queue, dual-ring, commit-time Managed sync and completed-wait mechanisms
  while retaining scoped RenderBox. The [video](https://youtu.be/85fCpgX5zas)
  and [exact result](docs/CHRISTMAS-METAL-SYNC.md) distinguish that physical
  result from the untested family candidates.
  His PolyForm Noncommercial license remains in force for the derived helper.
- **NullMoth Systems:** [Liberator](https://github.com/nullmoth/liberator)
  informed our RenderBox comparison; its separate GPU research is linked as
  an upstream porting candidate.
- **[Sunneva N. Mariu / RX4Darwin contributors](https://github.com/RX4Darwin/AMDRadeonRDNA4):**
  v0.6.0 supplies the kernel, native Metal/runtime/display and compiler
  foundation for the [common RDNA4 HAO candidate](docs/RDNA4-FAMILY-BUILD.md).
  KGP/Codex adapted the native kernel/KPI boundary, scoped RenderBox and
  Full-Sync with offline checks. Upstream/component notices are retained;
  Golden Gate hardware tests remain open.

### Community testing and reports

Thank you to the community members whose hardware tests, reproducibility work
and diagnostic reports help improve these projects, including contributions
shared outside pull requests. The linked records retain their individual
verification limits.

- **[Doğan (dogansan)](https://github.com/dogansan):** Z790 / RX 6800 XT
  hardware testing, snapshot and signature checks, and graphics diagnostics;
  contributed the OpenCL/MPSGraph source, builder and manifests in
  [merged PR #1](https://github.com/kgp-macPro/HAO-Graphics-Stacks/pull/1).
  His [Full-Sync report](docs/DECEMBER-24-RX6800XT-SDR.md)
  documents flicker-free SDR; HDR artifacts remain open.
- **[Mike (mnfesq)](https://www.insanelymac.com/forum/profile/270804-mnfesq/):**
  Kaby/UHD 630 build and signing reproducibility reports, preserved manifests
  and reconstruction of his X299-origin ZBook assembly. His signature-allocation
  observations helped establish the [recovery procedure](docs/INTEL-BUILD-REPRODUCIBILITY.md).
  His reduced shader-sampling test cases and compiler-crash evidence support
  the ongoing UHD 630 investigation; flicker-free desktop operation is not
  yet confirmed. [ZBook build and integration guide](docs/ZBOOK-UHD630-BUILD.md).
- **[bliss95](https://www.insanelymac.com/forum/profile/1215226-bliss95/):**
  detailed ASUS B360 / Core i5-8400 / RX 6600 XT `26B131` configuration,
  screenshots, installed hashes and activation output for his
  [flicker-free Navi 23 user report](docs/DECEMBER-27-NAVI23-B360-USER-REPORT.md).
  His result uses Scoped RenderBox and his own dual weak-link synchronization
  and MPSGraph variant; he did not test our generic Full-Sync package. Also shared
  the [LuLu Tahoe-migration report](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/DECEMBER-28-LULU-USER-REPORT.md) and
  the separate [Setup Assistant workaround](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/SETUP-BYPASS-USER-WORKAROUND.md).
- **[artefvck](https://github.com/artefvck):** the
  [first user-reported Ryzen desktop milestone in these projects](docs/DECEMBER-29-RYZEN-NAVI23-PICASSO-USER-REPORT.md),
  on Ryzen 5 3400G with Navi 23 and Picasso; supplied screenshots and
  investigated the Zen+ AvatarKit/VFX setup failure in
  [HAO-X299 issue #2](https://github.com/kgp-macPro/HAO-X299/issues/2).
  The announced Zen+ workaround is unreviewed and post-installation remains open.
- **[galisrule](https://www.insanelymac.com/forum/profile/848298-galisrule/):**
  Z370 / Core i9-9900K / RX 6900 XT hardware testing of MPSGraph, OpenCL,
  retained scoped RenderBox and Full-Sync, with readbacks, benchmarks and
  detailed performance/spindump investigations. His
  [Full-Sync user report](docs/RX6900XT-FULL-SYNC-RESULT.md)
  records flicker-free SDR; HDR is untested and desktop responsiveness is
  documented separately.

The upstream projects' own licences and notices continue to apply. See
[credits and provenance](CREDITS.md) and [third-party notices](THIRD-PARTY.md)
for the exact source boundaries.
