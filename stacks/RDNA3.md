# RDNA3: common RX-7000 source candidate

**Status: offline checked experimental HAO candidate; every hardware test OPEN.**
Golden Gate **27.2.1 / 26B131**, native Darwin **27.2.0**.

One RX4Darwin-derived GEN=3 build combines the Navi31/32/33 kernel and native
Metal path with **Scoped RenderBox and Full-Sync**. Selected RedNavi clear-state
and Vermilion queue-address logic are integrated into that common route.

| Model | PCI ID | Revision | ISA | GG hardware |
| --- | --- | --- | --- | --- |
| RX 7900 XTX | `1002:744c` | `c8` | `gfx1100` | OPEN |
| RX 7900 XT | `1002:744c` | `cc` | `gfx1100` | OPEN |
| RX 7800 XT | `1002:747e` | `c8` | `gfx1101` | OPEN |
| RX 7700 XT | `1002:747e` | `ff` | `gfx1101` | OPEN |
| RX 7600 XT | `1002:7480` | `c0` | `gfx1102` | OPEN |
| RX 7650 GRE | `1002:7480` | `c2` | `gfx1102` | OPEN |
| RX 7600 | `1002:7480` | `cf` | `gfx1102` | OPEN |
| RX 7400 | `1002:7499` | `c0` | `gfx1102` | OPEN |
| RX 7300 | `1002:7499` | `c1` | `gfx1102` | OPEN |

These are exact source mappings, not physical successes. RX 7900 GRE, unknown,
mobile/Pro and APU variants are outside the admitted set. The actual GC/firmware
and boot proofs must match. RADV/Vulkan is not qualified by this source route.

[Complete source and step-by-step build](../docs/RDNA3-FAMILY-BUILD.md)
· [Tools and retained notices](../tools/rdna3/README.md)
· [Qualification evidence](../evidence/rdna3-family-26b131.json)

The native link, exact member UUIDs, real component builds, strict signatures,
per-ISA shader/loader checks and CPU/source models pass offline. Actual compute,
VM, render/client-fence and live-display boot proofs gate Metal/UI activation.
Mode 1 retains the survey; mode 2 is an explicit accelerated inherited-display
**SDR trial**, not a complete hardware-qualified driver.

Accelerated boot, visible flicker correction, full DML32/modesetting, additional
connectors, HDR, media, sleep/wake and hardware compute/readbacks remain OPEN.
Source/build tools stop before deployment; no installed System, EFI, Data,
snapshot, security or boot changes are made by qualification.

Credit: RX4Darwin, NullMoth, RedNavi, Vermilion, AMD/Linux, Mesa/AddrLib, LLVM,
vit9696/Acidanthera, lythka/HAO, NullMoth/RenderBox and proshkin2019/Full-Sync;
KGP/Codex for this HAO integration. [Exact sources and licenses](../tools/rdna3/NOTICE.md).
