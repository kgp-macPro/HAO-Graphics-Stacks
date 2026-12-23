# Intel integrated graphics on HAO Golden Gate

Six **different Intel graphics families** now have offline source candidates
with paired driver/RenderBox outputs. They are not a common installable driver,
and no Apple graphics binary is redistributed here. The exact build, security
and physical limits are in the [family build guide](../docs/INTEL-FAMILY-BUILD.md)
and [boot readiness record](../docs/INTEL-BOOT-READINESS.md). For a test result
to enter [`tested/`](../tested/README.md), use the exact-machine evidence in
[`CONTRIBUTING.md`](../CONTRIBUTING.md).
The [candidate parity matrix](../docs/STACK-PARITY-26B131.md) gives the
same release boundary for all six Intel families and the AMD roles.

| Family candidate | Offline build and test guide | Status of this package |
| --- | --- | --- |
| Ivy Bridge HD 4000 | [Ivy Bridge](../docs/intel/IVY-BRIDGE.md) | GPU/RenderBox reproduced; Intel BootKC and exact-package hardware test open |
| Haswell HD 5000 / Azul | [Haswell](../docs/intel/HASWELL.md) | GPU/RenderBox reproduced; Intel BootKC and hardware test open |
| Broadwell HD / Iris | [Broadwell](../docs/intel/BROADWELL.md) | GPU/RenderBox reproduced; Intel BootKC and hardware acceleration test open |
| Skylake HD / Iris | [Skylake](../docs/intel/SKYLAKE.md) | GPU/RenderBox reproduced; Intel BootKC and hardware test open |
| Kaby / Coffee / Comet HD / UHD / Iris Plus | [Kaby/Coffee/Comet](../docs/intel/KABY-COFFEE-COMET.md) | GPU/RenderBox reproduced; Intel BootKC and exact-package hardware test open |
| Ice Lake Iris Plus G4/G7 | [Ice Lake](../docs/intel/ICE-LAKE.md) | GPU/RenderBox reproduced for the five paired G4/G7 IDs; target EFI, BootKC and hardware test open. G1 excluded. |

UHD 770 (`4680`, `a780`) and Z890 Core Ultra 200S / 200S Plus (with a
documented `7d67` configuration) are
[indexed research targets](../docs/intel/XE-FRONTIER.md), not additional
HAO-built stacks. Each needs its own pinned upstream implementation and
hardware qualification.

The reports below are **separate physical/community evidence**. Their test
depth must not be assigned to these newly built packages.

## Intel HD Graphics 4000 (Ivy Bridge)

**Source and test owner:** lythka's [HAO Patcher at
`b3367205`](https://github.com/lythka/hao/tree/b3367205d7244fb4289a186cb487fea3f3a40235).
The upstream target is a 2012 MacBook Pro 13-inch (`MacBookPro9,2`) on
macOS 27.2.1 (`26B131`). HAO reports accelerated Metal, argument buffers,
ASTC textures and video decode on that machine in its [project status](https://github.com/lythka/hao/blob/b3367205d7244fb4289a186cb487fea3f3a40235/README.md).
The corresponding [argument-buffer source and probes](https://github.com/lythka/hao/tree/b3367205d7244fb4289a186cb487fea3f3a40235/tools/metal-argbuf),
[framebuffer-read adapter](https://github.com/lythka/hao/tree/b3367205d7244fb4289a186cb487fea3f3a40235/patches/golden-gate-metal-framebuffer)
and [build instructions](https://github.com/lythka/hao/blob/b3367205d7244fb4289a186cb487fea3f3a40235/docs/building.md)
describe the implementation. The Apple/OCLP HD 4000 inputs are obtained
through HAO's pinned build pipeline; this repository does not host them.

That result belongs to HAO's Ivy Bridge target. It does not establish a
working HD 5500 or HD 630 stack.

[StefanAlMare's GoldenGate-HAO record](https://github.com/StefanAlMare/GoldenGate-HAO)
describes a separate MacBookPro9,1 running Golden Gate with HAO, Cryptex and
OCLP adaptations. Its reported overall system success does not establish a
boot or GPU readback of this repository's new Ivy Bridge package; the active
iGPU on that dual-GPU model must be identified in a graphics-specific test.

## Intel HD Graphics 630 (Kaby Lake)

**Source and test owner:** litemint09's [HP ProDesk port at
`d056d066`](https://github.com/Litemint09/HaoPatcher-HP-Prodesk-400-G3-Mini/tree/d056d06687281f3ef8f39d206e777b67e335d74e),
published with his consent to list the result here. The documented machine
is an HP ProDesk with Core i5-7500T, **Intel HD Graphics 630** (`8086:5912`),
16 GB RAM and a DisplayPort monitor. Its Tahoe 26.7.3 (`25G342`) installation
supplied the working EFI settings and donor files; the Golden Gate target is
27.2.1 (`26B131`) built through HAO's **generic** path. This is the Kaby Lake
**HD 630**, not a Comet Lake **UHD 630** such as `8086:9bc5`.

The contributor reports a [visible desktop on the Intel iGPU](https://github.com/Litemint09/HaoPatcher-HP-Prodesk-400-G3-Mini/blob/d056d06687281f3ef8f39d206e777b67e335d74e/STATUS.md)
and provides a [screenshot](https://github.com/Litemint09/HaoPatcher-HP-Prodesk-400-G3-Mini/blob/d056d06687281f3ef8f39d206e777b67e335d74e/Screenshots/Desktop.jpeg),
[hardware record](https://github.com/Litemint09/HaoPatcher-HP-Prodesk-400-G3-Mini/blob/d056d06687281f3ef8f39d206e777b67e335d74e/HARDWARE.md),
[fix matrix](https://github.com/Litemint09/HaoPatcher-HP-Prodesk-400-G3-Mini/blob/d056d06687281f3ef8f39d206e777b67e335d74e/FIXES.md)
and [original scripts](https://github.com/Litemint09/HaoPatcher-HP-Prodesk-400-G3-Mini/tree/d056d06687281f3ef8f39d206e777b67e335d74e/scripts).
The key graphics steps are the Kaby Lake framebuffer/WhateverGreen EFI
settings, a local `x86_64h` to `x86_64` subtype change for Tahoe's Intel
Metal compiler plug-in, and an Intel driver signing step. Finder/IconServices
and Dock repairs are documented separately in that repository.

This is a **community desktop result**, separate from our new offline
[Kaby/Coffee/Comet source candidate](../docs/intel/KABY-COFFEE-COMET.md).
Neither has qualified this exact package on hardware. The contributor's
source report does not include a reproducible Metal
render/compute readback or full sleep/wake and connector matrix. Some scripts
contain the author's disk identifiers and modify the boot snapshot; adapt
them only after identifying the intended test disk and checking the local
Tahoe donor files. The contributor's own [known issues](https://github.com/Litemint09/HaoPatcher-HP-Prodesk-400-G3-Mini/blob/d056d06687281f3ef8f39d206e777b67e335d74e/KNOWN-ISSUES.md)
remain part of this result.

## Intel HD Graphics 5500 (Broadwell)

**Source and test owner:** litemint09's [Broadwell Golden Gate walkthrough at
`f27091f`](https://github.com/Litemint09/HowTo-Hao-Patcher/tree/f27091f4681fe59669c3660a634413e88b5fa9e6).
It records a laptop with Core i5-5200U, HD Graphics 5500 (`8086:1616`),
4 GB RAM and a 120 GB NVMe drive. Its published
[`release.json`](https://github.com/Litemint09/HowTo-Hao-Patcher/blob/f27091f4681fe59669c3660a634413e88b5fa9e6/release.json)
reports no matching GPU pack. The owner says Golden Gate `26B131` boots via
HAO's **generic** image, but is slow and has glitches. His separate
[ThinkPad X250 repository](https://github.com/Litemint09/ThinkpadX250-Sonoma-Hackintosh/tree/c555af6c4f1c806119a7fb237cb9bb4cdec984a2)
documents the earlier Sonoma hardware baseline, not a Golden Gate graphics
stack.

This establishes a **contributor-reported generic boot**, not HD 5500
hardware acceleration. The HAO generic profile uses software graphics here;
no HD 5500 driver/compiler adaptation, Metal render/readback probe, connector
test or sleep/wake result is published in those repositories. Our separate
[Broadwell source candidate](../docs/intel/BROADWELL.md) has its own driver
and compiler inputs but no physical acceleration result. The useful next
evidence from a tester is exact graphics status, display connection, loaded
kexts, Metal readback and redacted boot/graphics logs.
