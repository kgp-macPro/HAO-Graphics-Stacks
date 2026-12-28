# Xe-LP and Core Ultra source candidates


**December 27 — separate Tiger Lake `8086:9a49` experiment:** the
[HAO kernel/userspace port, scoped RenderBox and Full-Sync build](../IRIS-XE-9A49-BUILD.md)
is now reproducible offline for macOS 27.2.1 / 26B131 (native Darwin 27.2.0),
including an exact-UUID Xe collection link. Physical/effective 9a49 and explicit
opt-in are required. No accelerated Surface/Xe boot is claimed. This route
uses WhateverXe/Graphics and does not expand the Kaby/Ice donor-copy builder.
The [GG2 family build guide](../XE-LP-FAMILY-BUILD.md) covers additional
Tiger Lake 9a40/9a59 and UHD 770 4680/a780 source roles, scoped RenderBox
and Full-Sync. All four private collection links and exact three-member Xe
UUID proofs pass; physical testing remains pending. This separate source route
does not change the original 9a49 evidence.
**December 28 — Core Ultra 8086:7d67:** a separate
[WTLIntelGfx/XeGfx source candidate](../CORE-ULTRA-200S-7D67-BUILD.md) now includes
kernel, HAOWTLMetal/ANV, Scoped RenderBox and Full-Sync. Offline checks pass;
all hardware tests remain OPEN. Its exact 26B131/Darwin27.2.0 activation binding
is retained; later builds and other device IDs are not admitted.

The registry separates the experimental Xe source candidates from the six
Apple donor-copy families. The exact Core Ultra 7d67 candidate is under `experimental_targets`.
The pinned Tahoe KDK has no stock 4680, a780 or 7d67 personalities; these
routes do not extend the Ice/Kaby donor-copy builder by adding PCI IDs.
No Apple binary is redistributed.

| Target | Local identity | Relevant external source and evidence | HAO next gate |
| --- | --- | --- | --- |
| Z690/Z790 UHD 770 | Alder Lake-S `8086:4680`; Raptor Lake-S `8086:a780`. Confirm the actual revision and board. | [WhateverXe](https://github.com/b00t0x/WhateverXe) documents Alder Lake-S Tahoe support; its [Raptor Lake-S report](https://github.com/b00t0x/WhateverXe/issues/82) is a separate fork result. [Alder Lake issue #40](https://github.com/b00t0x/WhateverXe/issues/40) records a remaining Metal blit hang on a specific configuration. | [GG2 source/build guide](../XE-LP-FAMILY-BUILD.md): independent builds, exact roles, scoped RenderBox and Full-Sync; private collection links and exact Xe UUID checks pass. Both physical GPU/board tests remain pending. |
| Z890 Core Ultra 200S / 200S Plus | `8086:7d67` is documented on one Core Ultra 7 265K desktop; the product-family name alone does not establish that all models use this ID. | [WTLIntelGfx](https://github.com/watchthelight-labs/WTLIntelGfx) uses a separate XeGfx/i915 route. Its [desktop `7d67` report](https://github.com/watchthelight-labs/WTLIntelGfx/issues/15) reaches probe stages with an RX 6900 XT driving the display; it does not demonstrate desktop iGPU display or Metal on that system. | [Pinned source/build and offline evidence](../CORE-ULTRA-200S-7D67-BUILD.md): native collection proofs and CPU checks pass. Actual board/image integration, accelerated Metal/display, HDR and sleep/wake all remain OPEN. Exact 26B131 binding retained. |

The upstream projects are valuable starting points, but the two architectures
cannot share the Kaby/Ice Apple donor recipe. The linked guides provide version-pinned offline candidates. Each still needs its own board/image/EFI integration, accepted target BootKC, physical display and Metal render/compute readback, followed by UI and stability qualification. Offline proof is not a physical installation result.
