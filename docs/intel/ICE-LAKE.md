# Ice Lake G4/G7 — Golden Gate 26B131 source candidate

**Already running HAO?** Use the [existing-installation overview](../INTEL-EXISTING-HAO.md#other-intel-families-and-separate-xe-ports)
to retain a matching accelerated ICL/ICLLP base and the working EFI/Runtime.
Use the final combined `ice` Scoped RenderBox/Full-Sync output; its “first
install” refers to the framework. Keep the family's own compiler chain and
exact G4/G7 guard. Do not select Kaby, apply its compiler repair or use the
Kaby/Broadwell collector as an ICL check.

**December 24 full synchronization update:** after the GPU/RenderBox base
described here, use the [current full-sync build and native snapshot guide](../CHRISTMAS-METAL-SYNC.md)
for the complete WindowServer queue, SDR/HDR ring, commit-time Managed sync
and completed-wait candidate. All 13 outputs were independently rebuilt.
Radeon VII has the verified installed-output result. Dogansan reports
[flicker-free SDR on Z790/RX 6800 XT](../DECEMBER-24-RX6800XT-SDR.md), with supplied 12/12 hashes
matching the reference; HDR cursor artifacts remain open. Galisrule reports
[flicker-free SDR on Z370/RX 6900 XT](../RX6900XT-FULL-SYNC-RESULT.md), with Metal/OpenCL passed,
HDR untested and desktop sluggishness still open. His native/signature and
12/12 output checks are supplied tester output; the manifest/helper hashes
match, while a complete new installed Metal hash list remains pending.
The other ten outputs await their own full-sync hardware tests.

**Ring-sync and RenderBox extension:** This family has a separately built,
twice-matched offline RenderBox carrier with signed first-install and
post-install overlays. Its Metal driver remains byte-identical; the scoped
RenderBox helper loads the ring-sync trial. See the [pinned build, hash and
snapshot procedure](../RINGSYNC-FAMILY-BUILD.md) (family `ice`) and the
[10-family evidence](../../evidence/family-ringsync-offline-26b131.json).
No ring-sync hardware result or Intel BootKC link is claimed for this package.

**Status:** GPU payload, scoped four-file RenderBox overlay and HAO extensions
role built twice with identical files, modes, symlinks and HAO hashes on an
Intel X299. No Ice Lake board EFI, linked BootKC, image or physical GPU boot
has been checked. This is an offline source candidate.

## Device boundary and pinned inputs

The paired stock `AppleIntelICLGraphics.kext` accelerator and
`AppleIntelICLLPGraphicsFramebuffer.kext` bind to G4 `8086:8a5a`, `8a5c` and
G7 `8086:8a51`, `8a52`, `8a53`. The scoped RenderBox helper allows precisely
these five IDs. The G1/GT1 `8a5b`, `8a5d`, `8a70`, `8a71` variants have no
profile here. Do not select by the retail name alone. The
[family map](../../tools/intel_gpu_families.json),
[donor binding check](../../tools/intel_ice_lake.py),
[assembler](../../tools/assemble_intel_family.py) and
[helper guard](../../tools/stage_intel_renderbox_helper.py) are the
machine-readable boundaries.

The donor is Tahoe `25G342`: its unmodified HAO extensions role, matching
x86_64h dyld cache and `KDK_26.7.3_25G342.kdk`. HAO source is pinned to
`b3367205d7244fb4289a186cb487fea3f3a40235`; Golden Gate target is
`26B131`. Use the 26.5 SDK and Metal toolchain `32023.883` as described in
the [shared build guide](../INTEL-FAMILY-BUILD.md). The builder checks the
donor build, stock/KDK metadata, kext versions, exact PCI pairing and pinned
HAO cache extractor/checker before it copies the stock userspace bundles and
extracts the ICL Metal/OpenGL programs. It records component hashes and
structural-check results in its local `manifest.json`. Kernel dependencies
include `IOAcceleratorFamily2`, `IOGraphicsFamily`, `IOPCIFamily`, `IOSurface`,
`AppleGraphicsDeviceControl`, `IOACPIFamily` and `IOReportFamily`; exact
versions and personalities appear in the candidate manifest. A dependency
inventory is not a BootKC link.

## Reproduce and verify offline

Prepare the paths in the [shared input JSON](../INTEL-FAMILY-BUILD.md) and
set the documented Metal tool environment. The controller builds all six
families, including Ice Lake, in a **new** local output directory:

```sh
PY=/usr/local/lib/hao/python/bin/python3.12
INTEL_OUT=/path/to/new-intel-build
HAO_SOURCE=/path/to/hao-patcher-at-b3367205
STOCK_ROLE=/path/to/25G342-assembly-inputs/extensions
"$PY" tools/rebuild_intel_families.py --inputs /path/to/intel-inputs.json \
  --output "$INTEL_OUT"
"$PY" tools/verify_intel_families.py --root "$INTEL_OUT/candidates" \
  --hao "$HAO_SOURCE" --family ice
"$PY" tools/audit_intel_candidate_metadata.py --root "$INTEL_OUT/candidates" \
  --baseline "$STOCK_ROLE" --lock tools/intel_build_reference.json
```

Repeat with a second new output directory and compare with
`--reference /path/to/second-build/candidates --family ice`. The direct
[Ice userspace builder](../../tools/intel_ice_lake.py) is also runnable with
`--kdk`, `--stock-role`, `--cache`, `--extractor`, `--checker` and `--out` paths
from that JSON. The X299 verification used that builder twice, assembled
two candidates, and compared the full inventories; the integrated six-family
controller was updated but not rerun end to end because its read-only PSP
mount was unavailable in that session. The source layer recorded zero
structural errors in both extracted ICL programs; the checker also reports
decoding and older-Ivy-Bridge instruction notices. This does not constitute
an Ice Lake runtime or Metal readback.

Expected local outputs are `candidates/ice/payload/gpu`,
`candidates/ice/renderbox-overlay`, `manifest.json`, `inputs.lock.json` and
`gpu_payload.row`. The [reference lock](../../tools/intel_build_reference.json)
records 138 entries, 14 signed Mach-O files, seven complete code objects,
payload SHA-256
`ad9ca4476e574d54229c18f461275976d2173bb07107dea9656d4679fb9517a6`,
HAO row SHA-256
`3433a743f3c084504aaa7406c0dac74e5d92d982fcebcb631e74fe9e9e1af06a`
and RenderBox manifest SHA-256
`1389e989ca389a7c4d2097c35d317d1ee4b25b6f7b9757e6e91631925bd2354c`.
No generated Apple binary is stored in this repository.

To form the GPU-only HAO extensions role from each independently built
candidate, use the [role builder](../../tools/build_offline_extensions_role.py)
and [verifier](../../tools/verify_offline_extensions_roles.py):

```sh
"$PY" tools/build_offline_extensions_role.py --family ice \
  --stock-role "$STOCK_ROLE" --hao "$HAO_SOURCE" \
  --input "$INTEL_OUT/candidates/ice" --out /path/to/new-roles/run-a/ice
"$PY" tools/verify_offline_extensions_roles.py --hao "$HAO_SOURCE" \
  --run-a /path/to/new-roles/run-a --run-b /path/to/new-roles/run-b \
  --family ice
```

Build `run-b/ice` from the independent candidate. Its role path is
`run-a/ice`, with `manifest.json` and `build.json` inside. The expected HAO
role hash excluding `build.json` is
`f1cf443bb09f2ce53bce6a3f9b4cc7d439635625eeed739b3c769b401c71fb43`.
The role contains Ice Lake GPU extensions; the RenderBox overlay remains a
separate output. The two local X299 roles matched in the HAO hash scope.

## Boot and physical acceptance

The static source inventory and paired PCI bindings passed. **Target-board
EFI: not checked. BootKC link: not run. Physical Ice Lake boot: not run.** A
target needs its exact board/CPU and PCI revision/location, native or mapped
device ID, framebuffer and connector/panel plan, stolen-memory reservation,
firmware/ACPI settings and an independent recovery route. Retain the owner's
established HAO startup prerequisites. Local file-signature checks do not
establish kernel admission, a collection link or device attachment; see the
[boot readiness record](../INTEL-BOOT-READINESS.md).

On an authorized test system, record the loaded ICL accelerator and
framebuffer, exact installed hashes, display and connector modes, hotplug,
sleep/wake and restart behavior. Run Intel-device Metal render **and compute**
readback, then examine Finder, Dock, widgets, dynamic icons, first-login UI and
RenderBox while measuring longer-uptime stability. No community report in
this repository yet tests this exact Ice Lake package.
