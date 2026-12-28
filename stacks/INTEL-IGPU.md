# Intel integrated graphics on HAO Golden Gate

**Separate Iris Xe 9a49 test candidate:** the [kernel/GPU/scoped RenderBox/Full-Sync route](../docs/IRIS-XE-9A49-BUILD.md)
is now built and exact-UUID linked offline for physical/effective 8086:9a49.
No physical Xe boot is claimed. It uses its own builder, outside the six
Apple/OCLP donor-family profiles below. Other Xe IDs remain outside this port.


**December 24 full synchronization update:** after the GPU/RenderBox base
described here, use the [current full-sync build and native snapshot guide](../docs/CHRISTMAS-METAL-SYNC.md)
for the complete WindowServer queue, SDR/HDR ring, commit-time Managed sync
and completed-wait candidate. All 13 outputs were independently rebuilt.
Radeon VII has the verified installed-output result. Dogansan reports
[flicker-free SDR on Z790/RX 6800 XT](../docs/DECEMBER-24-RX6800XT-SDR.md), with supplied 12/12 hashes
matching the reference; HDR cursor artifacts remain open. Galisrule reports
[flicker-free SDR on Z370/RX 6900 XT](../docs/RX6900XT-FULL-SYNC-RESULT.md), with Metal/OpenCL passed,
HDR untested and desktop sluggishness still open. His native/signature and
12/12 output checks are supplied tester output; the manifest/helper hashes
match, while a complete new installed Metal hash list remains pending.
The other ten outputs await their own full-sync hardware tests.

Six **Apple/OCLP Intel donor families** have offline source candidates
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
| Kaby / Coffee / Comet HD / UHD / Iris Plus | [Kaby/Coffee/Comet](../docs/intel/KABY-COFFEE-COMET.md), [hash recovery and resume](../docs/INTEL-BUILD-REPRODUCIBILITY.md) | GPU/RenderBox reproduced; Intel BootKC and exact-package hardware test open; reported ZBook RenderBox mismatch unresolved |
| Ice Lake Iris Plus G4/G7 | [Ice Lake](../docs/intel/ICE-LAKE.md) | GPU/RenderBox reproduced for the five paired G4/G7 IDs; target EFI, BootKC and hardware test open. G1 excluded. |
| Tiger Lake Iris Xe (`8086:9a49` only) | [Separate kernel/graphics/RenderBox/Full-Sync guide](../docs/IRIS-XE-9A49-BUILD.md) | Offline built and exact-UUID linked; physical Xe/Surface tests open; separate from six donor profiles |
| Tiger Lake 9a40/9a59 and UHD 770 4680/a780 | [GG2 family guide](../docs/XE-LP-FAMILY-BUILD.md) | Separate offline source candidates; all hardware tests open |
| Core Ultra exact 8086:7d67 | [WTLIntelGfx/XeGfx build guide](../docs/CORE-ULTRA-200S-7D67-BUILD.md) | Kernel/Metal/Scoped RenderBox/Full-Sync offline candidate; exact 26B131 binding; all hardware tests OPEN |

These separate source routes do not expand the six Apple donor-copy profiles.
The [frontier registry](../docs/intel/XE-FRONTIER.md) records exact identities
and upstream boundaries; a product-family name is not a PCI match.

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

## Historical community boot reports

These earlier reports are **external tests**, not the source of the six GPU
roles, RenderBox overlays or ring-sync candidates above. They do not qualify
those exact outputs.

[litemint09's HP ProDesk report](https://github.com/Litemint09/HaoPatcher-HP-Prodesk-400-G3-Mini/tree/d056d06687281f3ef8f39d206e777b67e335d74e)
records a visible Golden Gate desktop on Kaby Lake HD 630
(`8086:5912`). It does not provide Metal render/compute readback or a
hardware test of this repository's [Kaby/Coffee/Comet candidate](../docs/intel/KABY-COFFEE-COMET.md).

His separate [Broadwell HD 5500 walkthrough](https://github.com/Litemint09/HowTo-Hao-Patcher/tree/f27091f4681fe59669c3660a634413e88b5fa9e6)
records a generic Golden Gate boot with software graphics, slowness and
glitches. It does not demonstrate HD 5500 acceleration or a test of our
[Broadwell candidate](../docs/intel/BROADWELL.md). Credit for both reported
results remains with their author; neither external stack is packaged or
used as an input to our family builds.
