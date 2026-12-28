# Core Ultra 200S: exact 8086:7d67 candidate

**Experimental source candidate for Golden Gate 27.2.1 / 26B131 only. All
hardware tests OPEN.** This separate WTLIntelGfx/XeGfx route is not WhateverXe
GG1/GG2 and does not add a PCI ID to an Apple Kaby/Ice driver.

| Target | Current status |
| --- | --- |
| Physical/effective Intel `8086:7d67` | Offline kernel/userspace build, native exact-member collection links and CPU tests. No physical Metal or display result. |
| Core Ultra 200S / 200S Plus product names | Names alone do not establish this PCI identity. No family-wide qualification; do not spoof another device to 7d67. |
| Later Golden Gate builds | Not enabled by this candidate. Runtime and kernel version gates remain intentionally enforced. |

| Component | Implementation / boundary |
| --- | --- |
| Kernel | XeGfx + XeGfxAccel + XeGfxAGDC; `-hao-xegfx`, exact native kernel version and actual 7d67 required. Accelerator registration requires real upstream GT/engine/store stages to pass. |
| Display | XeGfxIntelFB firmware-display variant; separate optional NMIntelFB panel variant. Never combine both. Modesetting/connectors and power paths need hardware qualification. |
| Metal / compiler | Namespaced HAOWTLMetal carrier, Intel Mesa ANV, Vulkan loader, AIR runtime and Metal2Vulkan translator; local dependency closure checked. |
| Scoped RenderBox | Corrected status/FileProvider scope, qualified HAOWTL device selection, exact OS/device/backend gates. |
| Full-Sync | Mandatory carrier dependency, queue tracking, SDR/HDR copy-ring code and Managed-range synchronization. CPU tests do not establish real WindowServer use or HDR. |

The upstream [desktop 7d67 report](https://github.com/watchthelight-labs/WTLIntelGfx/issues/15)
with a separate Radeon driving the display is not a HAO iGPU desktop result.

[Exact source/build guide](../docs/CORE-ULTRA-200S-7D67-BUILD.md) ·
[Offline record](../evidence/core-ultra-7d67-26b131.json) ·
[Sources, credits and licensing](../tools/core_ultra/NOTICE.md).
