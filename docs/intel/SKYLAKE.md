# Skylake HD / Iris — Golden Gate 26B131 source candidate

**Already running HAO?** Begin with the [existing-installation overview](../INTEL-EXISTING-HAO.md#other-intel-families-and-separate-xe-ports)
and retain a matching accelerated GPU base plus the working EFI/Runtime.
An existing Skylake-to-Kaby spoof is a different profile from this native
SKL candidate: review physical/effective IDs and loaded drivers before
selecting `skylake`. Do not reset a working mapping or apply Kaby compiler
surgery by analogy. Final Scoped RenderBox/Full-Sync is one combined
userspace install; the Kaby/Broadwell collector does not verify native SKL.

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
snapshot procedure](../RINGSYNC-FAMILY-BUILD.md) (family `skylake`) and the
[10-family evidence](../../evidence/family-ringsync-offline-26b131.json).
No ring-sync hardware result or Intel BootKC link is claimed for this package.

**Status:** GPU payload, offline HAO extensions role and separate scoped
RenderBox overlay rebuilt and independently matched on an Intel X299.
No target-board EFI check, linked BootKC or physical
Skylake boot of this exact package has been completed.

## Identity and source assignment

The native SKL accelerator/framebuffer pair and RenderBox guard were checked
for `8086:1912`, `1916`, `191b`, `191e`, `1926`, `1927`, `1932` and `193b`.
The family includes HD 515/520/530 and Iris 540/550/Pro 580, subject to the
exact device identity. **HD 510 (`8086:1902`, `1906`, `190b`, `190e`) is
excluded** from the guard and supported build profiles. Some older SKL
personality records still contain GT1 IDs; their presence does not qualify
them. See [`TARGETS`](../../tools/stage_intel_renderbox_helper.py), the
[family map](../../tools/intel_gpu_families.json), and
[GT1 assertion](../../tools/verify_intel_families.py).

The kernel pair is `AppleIntelSKLGraphics.kext` plus
`AppleIntelSKLGraphicsFramebuffer.kext`. The accelerator declares
`IOAcceleratorFamily2`, `IOGraphicsFamily`, `IOPCIFamily`, `IOSurface` and KPI
dependencies. The framebuffer also declares `AppleGraphicsDeviceControl`,
`IOACPIFamily` and `IOReportFamily`; exact versions and PCI personalities are
in `candidates/skylake/manifest.json`. All declared non-KPI IDs were located
in the offline extensions catalog, without a BootKC link.

The [legacy family builder](../../tools/intel_legacy_family.py) selects the
native SKL OCLP driver and Metal layer, with pinned HAO `b3367205`, PSP
`2.0.5` archive SHA-256
`1c290781bc726759ff37a110ffcb7182a6c6fd3d8ebce112d134d482c8de52a3`,
Golden Gate `26B131`, macOS `26.5` SDK and cached Metal toolchain `32023.883`.
The [controller](../../tools/rebuild_intel_families.py) does not apply the
Ivy-specific runtime/driver adapters. A Skylake-to-Kaby device mapping is a
different profile and is **not** qualified by this native-SKL package. See
the [shared input guide](../INTEL-FAMILY-BUILD.md).

## Build and offline verification

From the repository root, with the input JSON and Metal tool environment from
the shared guide:

```sh
: "${INTEL_INPUTS:?set path to the documented source-inputs JSON}"
: "${HAO_SOURCE:?set path to pinned HAO b3367205 checkout}"
: "${INTEL_BASELINE_EXTENSIONS:?set path to 25G342 extensions role}"
PY=/usr/local/lib/hao/python/bin/python3.12
INTEL_OUT="/private/tmp/hao-intel-skylake-$(date +%Y%m%d%H%M%S)"
"$PY" tools/rebuild_intel_families.py --inputs "$INTEL_INPUTS" --output "$INTEL_OUT"
"$PY" tools/verify_intel_families.py --hao "$HAO_SOURCE" --root "$INTEL_OUT/candidates"
"$PY" tools/audit_intel_candidate_metadata.py --root "$INTEL_OUT/candidates" \
  --baseline "$INTEL_BASELINE_EXTENSIONS" --lock tools/intel_build_reference.json
```

Use `candidates/skylake/payload/gpu`, `renderbox-overlay/manifest.json`,
`manifest.json`, `inputs.lock.json` and `gpu_payload.row`. The reference has
**193 entries**, 20 signed Mach-O files, seven complete code objects and a
four-file RenderBox overlay. Expected payload SHA-256:
`a33a9612dc7e11b430b7a9014faa673b64498e04e048fd682225f8b5b6007fd3`;
HAO row: `905e680b5c6f3ba67b4265dfa4f65d16a3f95ca07c760bd36440d32b1655146e`;
RenderBox manifest: `def64aea1bdf8f988d7d5ab804f1dc02f684fe505615b426a978676c7787c341`.
The [reference lock](../../tools/intel_build_reference.json) records the
independent build, and the verifier's `--reference` checks another new one.

## Offline HAO extensions role

Using the pinned `25G342` stock role and HAO `b3367205` from above, package
the verified `skylake` GPU payload into a local HAO `extensions` role:

```sh
"$PY" tools/build_offline_extensions_role.py --family skylake \
  --stock-role "$INTEL_BASELINE_EXTENSIONS" --hao "$HAO_SOURCE" \
  --input "$INTEL_OUT/candidates/skylake" \
  --out /path/to/new-local-roles/run-a/skylake
"$PY" tools/verify_offline_extensions_roles.py --hao "$HAO_SOURCE" \
  --run-a /path/to/new-local-roles/run-a \
  --run-b /path/to/new-local-roles/run-b --family skylake
```

Build `run-b/skylake` from an **independent** Intel candidate tree via the
[eight-role procedure](../OFFLINE-EXTENSIONS-ROLES.md). The role path is
`run-a/skylake`; its manifest and lock are `run-a/skylake/manifest.json` and
`run-a/skylake/build.json`. Expected HAO hash excluding `build.json`:
`68a36fa8dcc6e3f6165f292c07e7c9efb658598a8f9ef2dc584b43db094d8069`.
Two local X299 builds matched per file, mode and symlink. The role contains
SKL accelerator/framebuffer kexts and userspace bundles; RenderBox is separate.

## Boot and hardware acceptance

The GPU-specific inventory, dependency names and paired PCI bindings passed
offline checks, matching the AMD inventory stage. A Skylake target needs its
board/CPU and EFI, PCI revision/location, actual native device ID, SKL
framebuffer, connector/panel plan and memory reservation. **Static target
EFI: not checked. BootKC link: not run. Hardware boot: not run.** Retain the owner's established HAO startup prerequisites. Local
file-signature checks do not establish kernel admission, a collection
link or device attachment. See the
[common readiness record](../INTEL-BOOT-READINESS.md).

On an authorized target, check loaded SKL pair and exact hashes, native
display, panel/ports, hotplug and sleep/wake. Run Metal render/compute
readbacks on the actual iGPU; inspect Finder, Dock, widgets, dynamic icons,
first-login UI and RenderBox after repeated restarts and sustained uptime.
No physical Skylake result is attributed to this package in the repository.
