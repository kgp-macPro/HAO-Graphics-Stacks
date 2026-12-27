# HAO graphics results and contributor reports

**Radeon VII / Vega 20 — X299, Golden Gate 27.2.1 (`26B131`):**
[physical test and build instructions](../stacks/RADEON-VII.md).

## Contributor hardware reports

| Configuration | Report and evidence depth |
| --- | --- |
| Z790 / RX 6800 XT / `26B131`, dogansan | [Full-sync SDR report](../docs/DECEMBER-24-RX6800XT-SDR.md); supplied 12/12 installed hashes and manifest match the published branch. HDR artifacts remain open. |
| Z370 / RX 6900 XT / `26B131`, galisrule | [Full-sync SDR, Metal/OpenCL report](../docs/RX6900XT-FULL-SYNC-RESULT.md); verification output and selected hashes supplied, complete new Metal hash list pending. HDR untested; responsiveness open. |
| ASUS B360 / i5-8400 / RX 6600 XT / `26B131`, bliss95 | [User-reported accelerated Navi 23 desktop](../docs/DECEMBER-27-NAVI23-B360-USER-REPORT.md), with configuration, validation summary and screenshot. Complete hashes/source matching, HDR and extended stability remain unqualified. |

Thank you to the testers for sharing their results. Contributor reports are
not maintainer hardware reruns, and their evidence depth differs. A report
does not automatically qualify every offline output for the same GPU family.
Candidate pages in `stacks/` retain their exact package/build boundaries;
[CONTRIBUTING.md](../CONTRIBUTING.md) describes the source and artifact evidence
needed for full package qualification.
