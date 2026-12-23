# Kaby / Coffee / Comet Lake — Golden Gate 26B131 source candidate

**Status:** GPU payload, offline HAO extensions role and separate scoped
RenderBox overlay rebuilt and independently matched on an Intel X299.
No Intel target-board EFI check, linked BootKC or
physical boot of this exact package has been completed.

## Identity and source assignment

The paired KBL accelerator with KBL or CFL framebuffer and RenderBox guard
were checked for `8086:5912`, `5916`, `591b`, `591c`, `591e`, `5923`, `5926`,
`5927`, `87c0`, `3e91`, `3e92`, `3e98`, `3e9b`, `3ea5`, `9bc4`, `9bc5` and
`9bc8`. The first nine use the KBL framebuffer personality; the Coffee and
Comet IDs use the CFL framebuffer personality. Identify HD 615/620/630,
Iris Plus 640/650 and UHD 620/630 by the **actual CPU generation and PCI
ID**, not the marketing name. **HD 610 (`8086:5902`, `5906`) and UHD 610/GT1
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
`11474e88e6668aa4d37afee006dc6cfcde22f53b8b8a0a64163a8cc1e58699b9`;
HAO row: `e2931a23df037584fd081b9ef3dad6f83ab321cb6e5731fcdbb62141b7a9bccd`;
RenderBox manifest: `06e11303ec0a448705acf1052ba8d68bd9e9a414910f6343f9ba4e1d2ee26616`.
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
[seven-role procedure](../OFFLINE-EXTENSIONS-ROLES.md). The role path is
`run-a/kaby`; its manifest and lock are `run-a/kaby/manifest.json` and
`run-a/kaby/build.json`. Expected HAO hash excluding `build.json`:
`c0f79ea6796f223b791e3f7a3cee757634cbb25adbb881bf1c973b0073ee82b1`.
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
this package: not run.** The current HAO route depends on relaxed
signing/integrity for modified components and cannot establish an accepted
BootKC with those checks effective. See the
[common readiness record](../INTEL-BOOT-READINESS.md).

On an authorized target, check the loaded accelerator and **correct**
framebuffer, exact hashes, native display, connectors, hotplug and sleep/wake.
Run Metal render and compute readbacks on the Intel device, then inspect
Finder, Dock, widgets, dynamic icons, first-login UI and RenderBox across
restarts and sustained uptime. Litemint09 reports a visible HD 630 desktop
on a ProDesk; that [community record](../../stacks/INTEL-IGPU.md) lacks the
exact-package readbacks and does not qualify the other Kaby/Coffee/Comet IDs.
