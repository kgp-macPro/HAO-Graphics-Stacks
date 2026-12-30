# Ivy Bridge HD 4000 — Golden Gate 26B131 source candidate

**Already running HAO?** Retain a matching accelerated GPU base and the
working EFI/Runtime. The [existing-installation overview](../INTEL-EXISTING-HAO.md#other-intel-families-and-separate-xe-ports)
identifies this family's separate continuation. Preserve the ordered
OCLP/Metal 3802 layers, driver adapters and repaired shader libraries. The
final `ivybridge` Scoped RenderBox/Full-Sync output is installed together;
its “first install” means the framework, not a clean OS installation.
The Kaby/Broadwell collector and ZBook compiler repair do not verify Ivy.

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
snapshot procedure](../RINGSYNC-FAMILY-BUILD.md) (family `ivybridge`) and the
[10-family evidence](../../evidence/family-ringsync-offline-26b131.json).
No ring-sync hardware result or Intel BootKC link is claimed for this package.

**Status:** GPU payload, offline HAO extensions role and separate scoped
RenderBox overlay rebuilt and independently matched on an Intel X299.
No Intel target-board EFI check, linked BootKC or
physical boot of this exact package has been completed.

## Identity and source assignment

The paired accelerator/framebuffer and RenderBox guard were checked for
`8086:0162` and `8086:0166`. The stock Capri/HD4000 personalities also name
`0152` and `0156`, but this source profile does **not** qualify those IDs for
RenderBox. HD 2500 display acceleration and unrelated Intel generations are
outside this candidate. See [`TARGETS`](../../tools/stage_intel_renderbox_helper.py),
[`KEXTS` and the paired-binding assertion](../../tools/assemble_intel_family.py),
and the emitted `candidates/ivybridge/manifest.json`.

The kernel pair is `AppleIntelHD4000Graphics.kext` plus
`AppleIntelFramebufferCapri.kext`. Their declared dependencies include
`IOAcceleratorFamily2`, `IOGraphicsFamily`, `IOPCIFamily`, `IOSurface`,
`IOACPIFamily`, `AppleGraphicsDeviceControl` and kernel KPI families; the
exact per-kext names and required versions are in the manifest. The offline
catalog check found those non-KPI bundle IDs, **without** linking a BootKC.

The source base is the pinned HAO `b3367205` MBP9,2 OCLP profile,
PSP `2.0.5` (SHA-256 `1c290781bc726759ff37a110ffcb7182a6c6fd3d8ebce112d134d482c8de52a3`),
Golden Gate `26B131`, macOS `26.5` SDK and cached Metal toolchain `32023.883`.
The [Ivy layer builder](../../tools/intel_hd4000_oclp_base.py),
[legacy runtime builder](../../tools/build_intel_legacy_runtime.py),
[driver core builder](../../tools/build_hd4000_driver_core.py) and
[family controller](../../tools/rebuild_intel_families.py) fix the selection.
The [shared input guide](../INTEL-FAMILY-BUILD.md) defines the read-only donor
mounts and `INTEL_INPUTS` JSON; no M1 or private tester binary is used.

## Build and offline verification

From the repository root, after preparing the input JSON and Metal tool
environment from the shared guide:

```sh
: "${INTEL_INPUTS:?set path to the documented source-inputs JSON}"
: "${HAO_SOURCE:?set path to pinned HAO b3367205 checkout}"
: "${INTEL_BASELINE_EXTENSIONS:?set path to 25G342 extensions role}"
PY=/usr/local/lib/hao/python/bin/python3.12
INTEL_OUT="/private/tmp/hao-intel-ivy-$(date +%Y%m%d%H%M%S)"
"$PY" tools/rebuild_intel_families.py --inputs "$INTEL_INPUTS" --output "$INTEL_OUT"
"$PY" tools/verify_intel_families.py --hao "$HAO_SOURCE" --root "$INTEL_OUT/candidates"
"$PY" tools/audit_intel_candidate_metadata.py --root "$INTEL_OUT/candidates" \
  --baseline "$INTEL_BASELINE_EXTENSIONS" --lock tools/intel_build_reference.json
```

Use `candidates/ivybridge/payload/gpu`, `renderbox-overlay/manifest.json`,
`manifest.json`, `inputs.lock.json` and `gpu_payload.row`. The reference
contains **1,322 payload entries**, 66 signed Mach-O files, 11 complete code
objects and a four-file RenderBox overlay. Expected full-payload SHA-256:
`0b5578c710acd16d993f2f84f58b29a1a4b9dc48a6d95162fa5db36d1ea64225`;
HAO row: `b1ce11818e73f632eeed189584a406b065802e8989f77b59453928964719ecb0`;
RenderBox manifest: `35b567d14aec3c8e9373e16bd65f23ccf38f84eba09e600c711381d128f89dc6`.
The committed [reference](../../tools/intel_build_reference.json) records the
independent 5/5 comparison. Run a second build in another new output folder
and pass its `candidates` to the verifier's `--reference` for a fresh byte
comparison. The 109-entry RenderBox shader is checked by the verifier.

## Offline HAO extensions role

Using the pinned `25G342` stock role and HAO `b3367205` from above, package
the verified `ivybridge` GPU payload into a local HAO `extensions` role:

```sh
"$PY" tools/build_offline_extensions_role.py --family ivybridge \
  --stock-role "$INTEL_BASELINE_EXTENSIONS" --hao "$HAO_SOURCE" \
  --input "$INTEL_OUT/candidates/ivybridge" \
  --out /path/to/new-local-roles/run-a/ivybridge
"$PY" tools/verify_offline_extensions_roles.py --hao "$HAO_SOURCE" \
  --run-a /path/to/new-local-roles/run-a \
  --run-b /path/to/new-local-roles/run-b --family ivybridge
```

Build `run-b/ivybridge` with the same role builder and an **independent**
Intel candidate tree as shown in the [eight-role procedure](../OFFLINE-EXTENSIONS-ROLES.md).
The role path is `run-a/ivybridge`; its input and component manifest is
`run-a/ivybridge/manifest.json`, the lock is `run-a/ivybridge/build.json`,
and the expected HAO hash excluding `build.json` is
`bbf06ed98a0aaefb6d997a192681e6176108cb6f2aca47110d3f7abbc59ecdfd`.
Two local X299 builds matched per file, mode and symlink in that scope.
This role contains the Capri/HD4000 kexts and associated userspace bundles;
its separately built RenderBox overlay is **not** included.

## Boot and hardware acceptance

The GPU-specific offline inputs now identify the two kexts, their file hashes,
declared dependencies and paired PCI bindings, as in the AMD candidate audit.
An Ivy target still needs its exact board/CPU and EFI, PCI revision/location,
effective device mapping, Capri framebuffer identity, panel/connector map and
memory reservation. **Static target EFI: not checked. BootKC link: not run.
Hardware boot of this package: not run.** Retain the owner's established HAO startup prerequisites. Local
file-signature checks do not establish kernel admission, a collection
link or device attachment. See the
[common readiness record](../INTEL-BOOT-READINESS.md).

On a qualifying authorized target, record the loaded HD4000/Capri pair and
exact hashes, native display and all connectors, hotplug and sleep/wake. Run
Metal render and compute readbacks on the Intel device, then inspect Finder,
Dock, widgets, dynamic icons, first-login UI and RenderBox after repeated
restarts and sustained uptime. Lythka reports physical HD4000 acceleration on
his MBP9,2; StefanAlMare reports a separate MBP9,1 Golden Gate system. These
are [upstream/community records](../../stacks/INTEL-IGPU.md), not a boot or
readback of this exact package.
