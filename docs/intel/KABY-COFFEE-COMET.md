# Kaby / Coffee / Comet Lake — Golden Gate 26B131 source candidate

**Already running HAO on HD 630?** Start with the
[existing-installation continuation](../INTEL-EXISTING-HAO.md), not a new
image build. It provides one read-only inventory command, distinguishes
base GPU/compiler problems from userspace updates, and selects the final
combined Scoped RenderBox/Full-Sync overlay. The ZBook's target, framebuffer,
assembly preparation and private repairs are not generic HD 630 instructions.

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
snapshot procedure](../RINGSYNC-FAMILY-BUILD.md) (family `kaby`) and the
[10-family evidence](../../evidence/family-ringsync-offline-26b131.json).
No ring-sync hardware result or Intel BootKC link is claimed for this package.

**Status:** GPU payload, offline HAO extensions role and separate scoped
RenderBox overlay rebuilt and independently matched on an Intel X299.
No Intel target-board EFI check, linked BootKC or
physical boot of this exact package has been completed.

## Identity and source assignment

The paired KBL accelerator with KBL or CFL framebuffer and RenderBox guard
were checked for `8086:5912`, `5916`, `591b`, `591c`, `591e`, `5923`, `5926`,
`5927`, `87c0`, `3e91`, `3e92`, `3e98`, `3e9b`, `3ea5`, `3ea6`, `9bc4`, `9bc5` and
`9bc8`. The first nine use the KBL framebuffer personality; the Coffee and
Comet IDs use the CFL framebuffer personality. Identify HD 615/620/630,
Iris Plus 640/650/645/655 and UHD 617/620/630 by the **actual CPU generation
and PCI ID**, not the marketing name. The newly explicit model assignments are
UHD 617 `8086:87c0`, Iris Plus 645 `8086:3ea6` and Iris Plus 655
`8086:3ea5`; each has a paired stock accelerator/framebuffer binding.
**HD 610 (`8086:5902`, `5906`) and UHD 610/GT1
are excluded** from the guard and supported profiles. See
[`TARGETS`](../../tools/stage_intel_renderbox_helper.py), the
[family map](../../tools/intel_gpu_families.json),
[paired-binding assertion](../../tools/assemble_intel_family.py) and
[GT1 check](../../tools/verify_intel_families.py).

The kernel inventory is `AppleIntelKBLGraphics.kext`,
`AppleIntelKBLGraphicsFramebuffer.kext` and
`AppleIntelCFLGraphicsFramebuffer.kext`. The accelerator declares
`IOAcceleratorFamily2`, `IOGraphicsFamily`, `IOPCIFamily`, `IOSurface` and KPI
dependencies. Both framebuffers also declare `AppleGraphicsDeviceControl`,
`IOACPIFamily` and `IOReportFamily`; exact versions and per-ID personalities
are in `candidates/kaby/manifest.json`. Every non-KPI bundle ID appeared in
the offline extensions catalog. The catalog check does not link a BootKC.

The [extractor](../../tools/intel_igpu_extract.py) and
[userspace builder](../../tools/intel_igpu_overlay.py) reconstruct the
`25G342` Kaby Metal/OpenGL programs and six-bundle userspace from the pinned
Tahoe donor cache and extensions role. The
[assembler](../../tools/assemble_intel_family.py) copies the corresponding
accelerator and both framebuffer kernel programs from
`KDK_26.7.3_25G342.kdk`. Common shader/RenderBox inputs use HAO `b3367205`,
PSP `2.0.5` SHA-256
`1c290781bc726759ff37a110ffcb7182a6c6fd3d8ebce112d134d482c8de52a3`,
Golden Gate `26B131`, macOS `26.5` SDK and cached Metal toolchain `32023.883`.
See the [shared input guide](../INTEL-FAMILY-BUILD.md).

## Build and offline verification

For a focused GPU + HAO role + final full-sync build, or to resume after a
Stage 07 reference mismatch, use the [Kaby reproducibility and recovery
procedure](../INTEL-BUILD-REPRODUCIBILITY.md). It fixes compiler/signing selection
and compares actual files. Separate guarded tools recover mode-only differences
or the exactly reproduced 18-path signature-reservation variant in new copies.
The GPU and scoped RenderBox hashes were recovered locally without changing
references. Mike's Tahoe `25G5511c` completion report now confirms all four
offline stages, with matching final role and Full-Sync hashes.
[Completion/configuration record](../../evidence/zbook-tahoe-host-completion-20261227.json).
That completion record is offline-only. The [later ZBook continuation](../ZBOOK-UHD630-BUILD.md)
now records a repaired desktop boot with remaining sampling/artifact problems;
it is not a flicker-free UHD 630 qualification.

For mnfesq's selected fresh ZBook route, the
[complete public handoff](../ZBOOK-UHD630-BUILD.md) includes assembly review,
GPU-role registration, installed-file checks and the final five-file scoped
RenderBox/Full-Sync deployment. It retains the working EFI unchanged and
uses the reviewed original X299 assembly that supplied the working image.
The new image, working-EFI/KC compatibility and physical validation remain open.

From the repository root, with the input JSON and Metal tool environment from
the shared guide:

```sh
: "${INTEL_INPUTS:?set path to the documented source-inputs JSON}"
: "${HAO_SOURCE:?set path to pinned HAO b3367205 checkout}"
: "${INTEL_BASELINE_EXTENSIONS:?set path to 25G342 extensions role}"
PY=/usr/local/lib/hao/python/bin/python3.12
INTEL_OUT="/private/tmp/hao-intel-kaby-$(date +%Y%m%d%H%M%S)"
"$PY" tools/rebuild_intel_families.py --inputs "$INTEL_INPUTS" --output "$INTEL_OUT"
"$PY" tools/verify_intel_families.py --hao "$HAO_SOURCE" --root "$INTEL_OUT/candidates"
"$PY" tools/audit_intel_candidate_metadata.py --root "$INTEL_OUT/candidates" \
  --baseline "$INTEL_BASELINE_EXTENSIONS" --lock tools/intel_build_reference.json
```

Use `candidates/kaby/payload/gpu`, `renderbox-overlay/manifest.json`,
`manifest.json`, `inputs.lock.json` and `gpu_payload.row`. The reference has
**151 entries**, 16 signed Mach-O files, nine complete code objects and a
four-file RenderBox overlay. Expected payload SHA-256:
`4aa518a3f626cd2dedbf85a25b319cd5ed8fcf11bcda4443f51639fa10d44b06`;
HAO row: `a1ca7eacc3b2fbc5e0ea29478d374c28b7980bf7b45fe5ba4e297c609e3a2cf4`;
RenderBox manifest: `9d550ab09ef5ca8c5435dd0a8a7b7331a90277f521d87b664e1621e31aa489da`.
The [reference lock](../../tools/intel_build_reference.json) records the
independent build; the verifier's `--reference` compares a second new build.

## Offline HAO extensions role

Using the pinned `25G342` stock role and HAO `b3367205` from above, package
the verified `kaby` GPU payload into a local HAO `extensions` role:

```sh
"$PY" tools/build_offline_extensions_role.py --family kaby \
  --stock-role "$INTEL_BASELINE_EXTENSIONS" --hao "$HAO_SOURCE" \
  --input "$INTEL_OUT/candidates/kaby" \
  --out /path/to/new-local-roles/run-a/kaby
"$PY" tools/verify_offline_extensions_roles.py --hao "$HAO_SOURCE" \
  --run-a /path/to/new-local-roles/run-a \
  --run-b /path/to/new-local-roles/run-b --family kaby
```

Build `run-b/kaby` from an **independent** Intel candidate tree via the
[eight-role procedure](../OFFLINE-EXTENSIONS-ROLES.md). The role path is
`run-a/kaby`; its manifest and lock are `run-a/kaby/manifest.json` and
`run-a/kaby/build.json`. Expected HAO hash excluding `build.json`:
`0f41bd68ebbf32ac89a40d60f7a4bfc5df7f23141d2ef5c1c3a7a35922251653`.
Two local X299 builds matched per file, mode and symlink. The role contains
KBL accelerator, KBL/CFL framebuffers and associated userspace components.
The merged `AppleIntelGraphicsShared.bundle` has no Bundle ID in this donor
shell, so the role records a null ID for it. RenderBox is a separate overlay.

## Boot and hardware acceptance

The GPU-specific inventory, dependency names and paired PCI bindings passed
offline checks, matching the AMD candidate inventory stage. A target still
needs its board/CPU and EFI, PCI revision/location, effective ID, correct
KBL-versus-CFL framebuffer, connector/panel plan and memory reservation.
**Static target EFI: not checked. BootKC link: not run. Hardware boot with
this package: not run.** Retain the owner's established HAO startup prerequisites. Local
file-signature checks do not establish kernel admission, a collection
link or device attachment. See the
[common readiness record](../INTEL-BOOT-READINESS.md).

On an authorized target, check the loaded accelerator and **correct**
framebuffer, exact hashes, native display, connectors, hotplug and sleep/wake.
Run Metal render and compute readbacks on the Intel device, then inspect
Finder, Dock, widgets, dynamic icons, first-login UI and RenderBox across
restarts and sustained uptime. Litemint09 reports a visible HD 630 desktop
on a ProDesk; that [community record](../../stacks/INTEL-IGPU.md) lacks the
exact-package readbacks and does not qualify the other Kaby/Coffee/Comet IDs.
