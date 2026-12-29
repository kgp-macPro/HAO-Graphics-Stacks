# HAO graphics results and contributor reports

**Radeon VII / Vega 20 — X299, Golden Gate 27.2.1 (`26B131`):**
[physical test and build instructions](../stacks/RADEON-VII.md).

## Contributor hardware reports

| Configuration | Report and evidence depth |
| --- | --- |
| ASRock B450M-HDV R4.0 / Ryzen 5 3400G / RX 6600 `73ff` and Picasso `15d8`, artefvck | **[First user-reported successful Ryzen build reaching the desktop in this project](../docs/DECEMBER-29-RYZEN-NAVI23-PICASSO-USER-REPORT.md).** Both GPU boots reported after a Zen+-related AvatarKit/VFX workaround; screenshot supplied. Patch unreviewed, final build fingerprint pending, post-installation and graphics qualification OPEN. |
| Z790 / RX 6800 XT / `26B131`, dogansan | [Full-sync SDR report](../docs/DECEMBER-24-RX6800XT-SDR.md); supplied 12/12 installed hashes and manifest match the published branch. HDR artifacts remain open. |
| Z370 / RX 6900 XT / `26B131`, galisrule | [Full-sync SDR, Metal/OpenCL report](../docs/RX6900XT-FULL-SYNC-RESULT.md); verification output and selected hashes supplied, complete new Metal hash list pending. HDR untested; responsiveness open. |
| ASUS B360 / i5-8400 / RX 6600 XT / `26B131`, bliss95 | [User-reported accelerated Navi 23 desktop](../docs/DECEMBER-27-NAVI23-B360-USER-REPORT.md), with configuration, validation summary and screenshot. Complete hashes/source matching, HDR and extended stability remain unqualified. |

Thank you to the testers for sharing their results. Contributor reports are
not maintainer hardware reruns, and their evidence depth differs. A report
does not automatically qualify every offline output for the same GPU family.
Candidate pages in `stacks/` retain their exact package/build boundaries;
[CONTRIBUTING.md](../CONTRIBUTING.md) describes the source and artifact evidence
needed for full package qualification.

## Other contributor reports: application activation

| Application and system | Report and evidence depth |
| --- | --- |
| LuLu 4.6.0 / Golden Gate 27.2.1 / `26B131`, bliss95 | **User-reported success after migrating a Tahoe-approved installation.** Screenshot shows the extension `[activated enabled]` and LuLu enabled. [Canonical report and screenshot](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/DECEMBER-28-LULU-USER-REPORT.md) · [Application-list entry](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/APP-COMPATIBILITY.md#december-28-community-report-lulu-460-after-tahoe-migration). Controlled allow/block and repeated-reboot tests are not documented; no general migration recipe is supplied. |

This application report does not qualify a graphics package or a maintainer
X299 result. Credit to bliss95 for the report and [Objective-See](https://github.com/objective-see/LuLu)
for LuLu.
