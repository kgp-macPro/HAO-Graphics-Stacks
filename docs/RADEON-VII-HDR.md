# Radeon VII / X299: artifact-free HDR switching with original RadeonBoost

<a href="../screenshots/images/december-25-native-hdr/hdr-enabled-lg-5k.png"><img src="../screenshots/images/december-25-native-hdr/hdr-enabled-lg-5k.png" alt="Physical X299 Radeon VII with LG 34WK95U-W: LG HDR 5K Displays settings at 60 Hz with High Dynamic Range switched on" width="420"></a>

*Physical X299/Radeon VII: LG 34WK95U-W (LG HDR 5K in macOS), 60 Hz, High Dynamic Range enabled. Original RadeonBoost and the disabled LG override were verified separately; artifact-free HDR/SDR switching is the owner's observed result.*

**December 25 HDR follow-up:** on the physical X299/Radeon VII, the owner now reports **artifact-free HDR/SDR switching with original RadeonBoost enabled**. Disabling only `LGUltraWide.kext` in the EFI restores the monitor's 384-byte HDR-capable EDID, replacing the old 256-byte no-HDR override. System XID **972053**, scoped RenderBox and full-sync remain unchanged; no new System snapshot was created. [Evidence, build and existing-EFI instructions](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/DECEMBER-25-NATIVE-HDR.md). This is specific to the tested LG 34WK95U-W (macOS display name: LG HDR 5K); dogansan's RX 6800 XT HDR artifacts remain open and galisrule's RX 6900 XT HDR remains untested.

The physical system is Golden Gate 27.2.1 (`26B131`), Radeon VII `1002:66af`
and the tested LG 34WK95U-W (macOS display name: LG HDR 5K) over DisplayPort. The current GPU role, corrected
scoped RenderBox and full-sync files remain unchanged. The EFI correction
is monitor-specific and is not embedded in a GPU role or System overlay.

| Evidence | Result |
| --- | --- |
| Monitor | LG 34WK95U-W, owner-confirmed model; macOS display name LG HDR 5K; DisplayPort |
| Owner test | HDR option restored; no flicker or other artifacts reported during HDR/SDR switching |
| Effective EDID | Old 256-byte injected EDID without HDR metadata replaced by 384-byte native-path EDID with PQ/HDR Static Metadata; all checksums pass |
| RadeonBoost | Original bundle retained; firmware request, workload policy and version label confirmed live |
| System | Same XID 972053, unchanged scoped RenderBox and full-sync; no new snapshot |
| HDR state evidence | Earlier API capture was not conclusive for active HDR; the later owner screenshot visibly confirms High Dynamic Range switched on at 60 Hz |
| Performance and sustained stability after correction | New benchmarks and longer tests remain pending |

The API readback's 30-bit color and potential EDR headroom are not by themselves
proof of active HDR output at the capture instant. Scaled render-framebuffer
dimensions are not the panel's native resolution.

For fresh images, apply the [X299 display delta before EFI registration](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/DECEMBER-25-NATIVE-HDR.md#fresh-x299-build-apply-before-efi-registration).
For an already installed system, use the [EFI-only working-copy, validation
and rollback procedure](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/DECEMBER-25-NATIVE-HDR.md#existing-installation-efi-only-preserve-the-current-system).
Preserve the actual boot EFI and private identifiers. Do not substitute a
System-snapshot rollback for an EFI backup.

[Machine-readable evidence](../evidence/radeonvii-lg-native-hdr-26b131.json) ·
[Full-sync build and System snapshot routes](CHRISTMAS-METAL-SYNC.md).

This finding does not resolve [dogansan's RX 6800 XT HDR artifacts](DECEMBER-24-RX6800XT-SDR.md)
or establish an HDR result for [galisrule's RX 6900 XT](RX6900XT-FULL-SYNC-RESULT.md).
The legacy injector and original RadeonBoost retain their existing authorship;
this is an EFI/display configuration result, not a new graphics driver.
