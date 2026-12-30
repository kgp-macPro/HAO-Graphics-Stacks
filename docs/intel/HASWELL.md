# Haswell HD 5000 / Azul — Golden Gate 26B131 source candidate

**Already running HAO?** Retain a matching accelerated GPU base and the
working EFI/Runtime. Use the [existing-installation overview](../INTEL-EXISTING-HAO.md#other-intel-families-and-separate-xe-ports)
with this family's HD5000/Azul, own iCBE re-export and selected 3802 layers.
The final `haswell` Scoped RenderBox/Full-Sync output is installed together;
“first install” refers to the framework. Do not substitute Ivy's GPU policy
or the Kaby compiler repair. The Kaby/Broadwell collector is not a Haswell check.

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
snapshot procedure](../RINGSYNC-FAMILY-BUILD.md) (family `haswell`) and the
[10-family evidence](../../evidence/family-ringsync-offline-26b131.json).
No ring-sync hardware result or Intel BootKC link is claimed for this package.

**Status:** GPU payload, offline HAO extensions role and separate scoped
RenderBox overlay rebuilt and independently matched on an Intel X299.
No target-board EFI check, linked BootKC or physical
Haswell boot of this exact package has been completed.

## Identity and source assignment

The paired accelerator/framebuffer and RenderBox guard were checked for
`8086:0412`, `0a26`, `0a2e`, `0d22` and `0d26`. These are **source binding
IDs**, not physical results for every HD 4200/4400/4600/5000, Iris 5100 or
Iris Pro 5200 variant. HD 4400 and any target ID outside the paired stock
personalities require a separate supported mapping and re-audit; do not infer
coverage from the retail name. See [`TARGETS`](../../tools/stage_intel_renderbox_helper.py),
the [family map](../../tools/intel_gpu_families.json) and
[`assemble_intel_family.py`](../../tools/assemble_intel_family.py).

The kernel pair is `AppleIntelHD5000Graphics.kext` plus
`AppleIntelFramebufferAzul.kext`. The accelerator declares
`IOAcceleratorFamily2`, `IOGraphicsFamily`, `IOPCIFamily`, `IOSurface` and KPI
dependencies. Azul also declares `AppleGraphicsDeviceControl`, `IOACPIFamily`
and `IOReportFamily`; exact required versions are in the emitted manifest.
The offline catalog found each non-KPI bundle ID. This is a metadata check,
not BootKC symbol resolution.

The source route uses HAO `b3367205`, the pinned PSP `2.0.5` archive (SHA-256
`1c290781bc726759ff37a110ffcb7182a6c6fd3d8ebce112d134d482c8de52a3`),
the `26B131` system, macOS `26.5` SDK and Metal toolchain `32023.883`.
The [legacy family builder](../../tools/intel_legacy_family.py) selects the
Haswell driver and ordered common Metal 3802/Monterey compiler layers. The
[runtime builder](../../tools/build_intel_legacy_runtime.py) and
[driver core builder](../../tools/build_hd4000_driver_core.py) use the Haswell
HD5000 path, including its own iCBE re-export. The
[shared guide](../INTEL-FAMILY-BUILD.md) defines donor mounts and input JSON.

## Build and offline verification

From the repository root, after preparing `INTEL_INPUTS` and the Metal tool
environment described in the shared guide:

```sh
: "${INTEL_INPUTS:?set path to the documented source-inputs JSON}"
: "${HAO_SOURCE:?set path to pinned HAO b3367205 checkout}"
: "${INTEL_BASELINE_EXTENSIONS:?set path to 25G342 extensions role}"
PY=/usr/local/lib/hao/python/bin/python3.12
INTEL_OUT="/private/tmp/hao-intel-haswell-$(date +%Y%m%d%H%M%S)"
"$PY" tools/rebuild_intel_families.py --inputs "$INTEL_INPUTS" --output "$INTEL_OUT"
"$PY" tools/verify_intel_families.py --hao "$HAO_SOURCE" --root "$INTEL_OUT/candidates"
"$PY" tools/audit_intel_candidate_metadata.py --root "$INTEL_OUT/candidates" \
  --baseline "$INTEL_BASELINE_EXTENSIONS" --lock tools/intel_build_reference.json
```

The selected outputs are `candidates/haswell/payload/gpu`,
`renderbox-overlay/manifest.json`, `manifest.json`, `inputs.lock.json` and
`gpu_payload.row`. The reference has **1,677 entries**, 72 signed Mach-O
files, 17 complete code objects and a four-file RenderBox overlay. Expected
payload SHA-256: `039cd0a264391074540275336aa7451c94d0b3d765479181fde302e6cb07dd7b`;
HAO row: `a2aa5f80894e92785bdd22cafaac53abd3f437a526d062a4171173b399ebf520`;
RenderBox manifest: `e0c5f708b431c43de0abb31bdb798d32f13ed33dadefeab64a21181b3fedc5d0`.
The [reference lock](../../tools/intel_build_reference.json) and
`--reference` option of [the verifier](../../tools/verify_intel_families.py)
support a second independent byte comparison.

## Offline HAO extensions role

Using the pinned `25G342` stock role and HAO `b3367205` from above, package
the verified `haswell` GPU payload into a local HAO `extensions` role:

```sh
"$PY" tools/build_offline_extensions_role.py --family haswell \
  --stock-role "$INTEL_BASELINE_EXTENSIONS" --hao "$HAO_SOURCE" \
  --input "$INTEL_OUT/candidates/haswell" \
  --out /path/to/new-local-roles/run-a/haswell
"$PY" tools/verify_offline_extensions_roles.py --hao "$HAO_SOURCE" \
  --run-a /path/to/new-local-roles/run-a \
  --run-b /path/to/new-local-roles/run-b --family haswell
```

Build `run-b/haswell` from an **independent** Intel candidate tree via the
[eight-role procedure](../OFFLINE-EXTENSIONS-ROLES.md). The role path is
`run-a/haswell`; its manifest and lock are `run-a/haswell/manifest.json` and
`run-a/haswell/build.json`. Expected HAO hash excluding `build.json`:
`e187bcaf7b769b7c0aacb50131648928415b631497c25bc6b9305a763c1f9591`.
Two local X299 builds matched per file, mode and symlink. The role contains
Azul/HD5000 kexts and userspace bundles. Its scoped RenderBox overlay is separate.

## Boot and hardware acceptance

The GPU-specific inventory, PCI pairing and dependency names are checked
offline, corresponding to the GPU inventory stage used by the AMD candidates.
A Haswell target still needs its board/CPU and EFI, PCI revision/location,
effective supported mapping, Azul framebuffer and connector plan, memory
reservation and, for Iris Pro, eDRAM identification. **Static target EFI: not
checked. BootKC link: not run. Hardware boot: not run.** Retain the owner's established HAO startup prerequisites. Local
file-signature checks do not establish kernel admission, a collection
link or device attachment. See the
[common readiness record](../INTEL-BOOT-READINESS.md).

On an authorized target, confirm loaded HD5000/Azul and exact hashes, native
display, panel/ports, hotplug and sleep/wake. Perform Metal render/compute
readbacks on the actual iGPU and inspect Finder, Dock, widgets, dynamic icons,
first-login UI and RenderBox across restarts and longer uptime. No physical
Haswell result is attributed to this package in the repository.
