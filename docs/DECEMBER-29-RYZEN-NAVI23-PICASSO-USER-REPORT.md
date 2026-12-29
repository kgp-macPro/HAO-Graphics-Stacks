# First Ryzen desktop-boot success reported in this project

**December 29, 2026 — thank you and congratulations, [artefvck](https://github.com/artefvck)!**
He [reports successful desktop boots with both Navi 23 and Picasso](https://github.com/kgp-macPro/HAO-X299/issues/2#issuecomment-8199589353)
after a Zen+-related workaround that gets past the earlier AvatarKit/VFX
Setup Assistant failure. This is the **first user-reported successful Ryzen
build reaching the desktop recorded by HAO-X299 / HAO Graphics Stacks**.
The milestone is scoped to the contributor results collected by these two
projects.

**Qualification: contributor report, not a maintainer hardware rerun. The
Zen+ patch is unreviewed and the graphics/desktop post-installation remains
open.** No new driver package, CPU patch or installable image is published
with this report.

## Source and configuration context

The success comment was published at `2026-12-29T20:55:11Z`. The issue was
subsequently closed by its author; closure records his reported progress,
not maintainer acceptance of the proposed patch.

The configuration below combines his preceding issue reports with the
fields displayed in the second screenshot. A new complete final
build/installed-file fingerprint was not included with the success comment:

| Component | Previously reported baseline / latest result |
| --- | --- |
| Board / CPU | ASRock B450M-HDV R4.0 / AMD Ryzen 5 3400G, Zen+ / Picasso |
| macOS | Golden Gate 27.2.1 is displayed in the second screenshot; build `26B131` comes from the preceding build fingerprint |
| Memory | Second screenshot displays 16 GB 3200 MHz DDR4 |
| Discrete GPU | Radeon RX 6600, Navi 23, reported `1002:73ff`; successful desktop boot now reported |
| Integrated GPU | Picasso, reported `1002:15d8`; successful desktop boot now reported; `TurboAPU.kext` was named in the preceding iGPU report |
| Earlier blocker | Setup Assistant AvatarKit/VFX invalid access at `0x8` after Data & Privacy, reported on both GPU paths |
| Workaround | Author describes a Zen+-related, not yet clean workaround sufficient to skip the AvatarKit/VFX problem; exact mechanism and affected features are unreviewed |
| Proposed source contribution | Author intends to pin his work and submit a Zen+-related PR; this record does not accept or distribute that patch |

The source comment does not establish that the normal AvatarKit/VFX path
has been repaired or that the CPU workaround applies to all AMD processors.
It also does not identify a final TurboAPU source revision or prove that
the two GPU boots used identical graphics settings.

## Screenshot and observed limits

<a href="../screenshots/images/december-29-artefvck-ryzen/ryzen-navi23-picasso-desktop.png"><img src="../screenshots/images/december-29-artefvck-ryzen/ryzen-navi23-picasso-desktop.png" alt="artefvck's supplied Ryzen desktop screenshot: Applications and Dock still show placeholder icons, and widgets are black" width="760"></a>

<a href="../screenshots/images/december-29-artefvck-ryzen/ryzen-3400g-about-this-mac.png"><img src="../screenshots/images/december-29-artefvck-ryzen/ryzen-3400g-about-this-mac.png" alt="artefvck's second screenshot displays AMD Ryzen 5 3400G, 16 GB 3200 MHz DDR4 and Golden Gate 27.2.1 in About This Mac" width="760"></a>

*Both original unmodified contributor screenshots were also supplied by the
repository owner. [SHA-256 checksums](../screenshots/images/december-29-artefvck-ryzen/SHA256SUMS).
The serial-number redaction is already present in the supplied second image.*

The first image shows a running desktop, Applications and Terminal windows,
with remaining placeholder application/Dock icons and black widgets. The
second shows System Settings and About This Mac displaying **AMD Ryzen 5
3400G, 16 GB 3200 MHz DDR4 and Golden Gate 27.2.1**, also with incomplete UI
graphics. Neither image identifies the active GPU or exact OS build,
demonstrates both GPU runs, or establishes Metal acceleration, Full-Sync
activation or long-term stability. Those distinctions are retained in the
[machine-readable report](../evidence/ryzen-artefvck-boot-user-report-26b131.json).

## Post-installation and remaining qualification

Preserve the newly working Zen+ source changes, EFI and kernel-collection
binding. The next documented work for the RX 6600 is the appropriate
[Navi 23 stack](../stacks/NAVI23.md),
[corrected Scoped RenderBox status profile](SCOPED-RENDERBOX-TRIAL.md),
[final Full-Sync](CHRISTMAS-METAL-SYNC.md), and applicable
[X299 desktop / compatibility fixes](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/FIX-SOURCE-INDEX.md).
Their installation/activation, Finder/Dock and Control Center/menu icons,
widgets, flicker, media/compute and sustained operation remain unqualified
for this Ryzen report. Existing partial installations must be inventoried;
this report does not assert that every post-install component is absent.

**Picasso `15d8` is outside the maintained `navi23-73ff` GPU guard.** Its
reported success is recorded as a separate contributor path, not as a new
HAO Picasso package or qualification of the Navi 23 RenderBox/Full-Sync
payload on an APU. The TurboAPU maintainer/source revision belongs in the
eventual contributor provenance record.

The exact Zen+ changes, their build/application commands and feature limits,
final per-GPU fingerprints, installed overlay identities/activation and
post-install observations are still needed for a reproducible final result.
The CPU patch should remain a focused source contribution, separate from
graphics and desktop overlays.

Existing GPU packages, reference hashes, runtime sources, EFI templates and
installation sequences are unchanged. This milestone does not supersede
[bliss95's separate Intel B360 / RX 6600 XT report](DECEMBER-27-NAVI23-B360-USER-REPORT.md)
or qualify its different synchronization layout as our generic Full-Sync
reference.

Credit to **artefvck** for the Ryzen investigation, reported workaround,
hardware boots and screenshot, and to **lythka / HAO** and the respective
GPU-driver and post-install contributors for their existing foundations.
[Project credits and provenance](../CREDITS.md).
