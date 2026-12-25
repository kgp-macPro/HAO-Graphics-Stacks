# Radeon VII (Vega 20) on HAO Golden Gate

**December 25 HDR follow-up:** on the physical X299/Radeon VII, the owner now reports **artifact-free HDR/SDR switching with original RadeonBoost enabled**. Disabling only `LGUltraWide.kext` in the EFI restores the monitor's 384-byte HDR-capable EDID, replacing the old 256-byte no-HDR override. System XID **972053**, scoped RenderBox and full-sync remain unchanged; no new System snapshot was created. [Evidence, build and existing-EFI instructions](../docs/RADEON-VII-HDR.md). This is specific to the tested LG 34WK95U-W (macOS display name: LG HDR 5K); dogansan's RX 6800 XT HDR artifacts remain open and galisrule's RX 6900 XT HDR remains untested.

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

**Status:** physically tested on the owner's ASUS WS X299 Sage/10G,
Golden Gate 27.2.1 (`26B131`), GPU PCI `1002:66af`.

**Ready component:** [our compiled x86_64 helper package](../drivers/radeon-vii-26b131/README.md).
It includes the shader-free RenderBox helper with the Maps exception and the
MPSGraph heap helper, with exact SHA-256 values. These helpers are only the
HAO-specific additions; they are not Apple's Radeon display or Metal driver.

**Local Apple inputs:** the Vega 20 kexts, Radeon userspace/Metal components
and required compiler path from the owner's own Tahoe `25G342` installer and
the matching Golden Gate `26B131` installation. Follow the complete
[HAO-X299 build guide](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/BUILD.md),
[RenderBox builder](https://github.com/kgp-macPro/HAO-X299/blob/main/tools/renderbox/README.md),
[MPSGraph builder](https://github.com/kgp-macPro/HAO-X299/blob/main/tools/mpsgraph-heap/README.md)
and [OpenGL/OpenCL builder](https://github.com/kgp-macPro/HAO-X299/blob/main/tools/radeon-opencl/README.md).
The system and cache binaries produced by those builders stay local.

The tested shaderless snapshot kept the Maps and widget fixes. The separate
Liberator shader experiment caused system-wide lag and did not remove the
remaining Spotlight/AppleMonitorCenter flicker; it is not part of this helper
package. See the [physical progress record](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/EXPERIMENTAL-4-PROGRESS.md).
The later [scoped RenderBox stability fix](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/DECEMBER-20-SCOPED-RENDERBOX.md)
remains the current X299 baseline. A separate [GFX9 ring-sync
trial](../docs/AMD-RINGSYNC-TRIAL.md) targets the remaining Spotlight and
AppleMonitorCenter flicker without replacing RenderBox. It has since
[booted on the physical X299](../evidence/radeonvii-ringsync-physical-20261223.json)
and substantially reduced, but did not eliminate, visible flicker.

This reference belongs to the tested X299 setup. Another board needs its own
EFI and HAO build-bound patches.
