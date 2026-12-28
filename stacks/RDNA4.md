# RDNA4: common Navi 44 / Navi 48 HAO candidate

**Status: offline verified; Golden Gate hardware tests OPEN.**

The [complete source/build guide](../docs/RDNA4-FAMILY-BUILD.md) now provides
one common RDNA4 candidate for Golden Gate **27.2.1 / `26B131`**, native
Darwin **27.2.0**, with **corrected Scoped RenderBox and RDNA4 Full-Sync**.
This replaces the earlier link-only RDNA4 research status. Existing Apple
X4000/X5000/X6000 and Intel candidate references are unchanged.

| Model to test | PCI ID | Family / distinction | Golden Gate status |
|---|---|---|---|
| RX 9070 XT | `1002:7550` | Navi 48, revision C0 | Hardware OPEN |
| RX 9070 | `1002:7550` | Navi 48, revision C3 | Hardware OPEN |
| RX 9070 GRE | `1002:7550` | Navi 48, revision C2 | Hardware OPEN |
| AI PRO R9700 | `1002:7551` | Navi 48 | Hardware OPEN |
| RX 9060 XT 8/16 GB | `1002:7590` | Navi 44 | Hardware OPEN |

Both firmware sets are in one kext/Metal build. Revision **C8 is excluded**
because the pinned firmware fetch does not supply its kicker inputs.
RX 9060 without XT shares `7590`, but its upstream name/CU mapping is not
qualified here. Other unknown/mobile 9000-series models are not admitted
by a model-level hardware claim.

[RX4Darwin / Sunneva N. Mariu's v0.6.0](https://github.com/RX4Darwin/AMDRadeonRDNA4/releases/tag/v0.6.0)
is pinned at `9b20d0f5b663a4a4289957cc9f3b9eda45f700d9`.
The HAO adaptation adds exact OS/opt-in/device guards, native PCI/KPI repairs,
guarded helper behavior, separate UI scope and native RDNA4 Metal synchronization.
[Sources, notices and boundaries](../tools/rdna4/NOTICE.md).

The [qualification record](../evidence/rdna4-family-26b131.json) records the
native kernel link with exact RDNA4/Lilu UUIDs, identical complete builds,
98 payload entries, 13 Mach-O signatures, three strict bundles, CPU scope/
synchronization tests and both copy-shader translations. The kernel remains
unchanged when Scoped RenderBox and Full-Sync are added. These checks do
not establish display bring-up, acceleration, flicker-free SDR/HDR, media,
sleep/wake, OpenCL or MPSGraph on physical hardware.

Build/check tooling is public; generated Apple frameworks and derived
synchronization binaries remain local. The guide stops before a machine's
physical deployment and separates System snapshot rollback from Data/EFI
restoration. A complete automatic installer or universal board EFI is not
provided. The first card/build report can be submitted through the
[hardware reporting workflow](../CONTRIBUTING.md).
