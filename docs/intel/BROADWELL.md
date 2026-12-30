# Broadwell HD / Iris — Golden Gate 26B131 source candidate

**Already running HAO on HD 5500?** Start with the
[existing-installation continuation](../INTEL-EXISTING-HAO.md), not a new
image build. It provides one read-only inventory command, checks the
distinction between a software desktop and accelerated Broadwell, and
selects the final combined Scoped RenderBox/Full-Sync overlay. Kaby/ZBook
compiler, LLVM and assembly repairs must not be copied to Broadwell.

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
snapshot procedure](../RINGSYNC-FAMILY-BUILD.md) (family `broadwell`) and the
[10-family evidence](../../evidence/family-ringsync-offline-26b131.json).
No ring-sync hardware result or Intel BootKC link is claimed for this package.

**Status:** GPU payload, offline HAO extensions role and separate scoped
RenderBox overlay rebuilt and independently matched on an Intel X299.
No target-board EFI check, linked BootKC or physical
Broadwell acceleration test of this package has been completed.

## Identity and source assignment

The paired accelerator/framebuffer and RenderBox guard were checked for
`8086:1612`, `1616`, `161e`, `1622`, `1626` and `162b`. These are source
binding IDs for the Broadwell HD 5300/5500/5600/6000, Iris 6100 and Iris Pro
6200 family, not a physical result for every model. Other IDs present in one
stock personality but not the paired profile remain outside this candidate.
See [`TARGETS`](../../tools/stage_intel_renderbox_helper.py), the
[family map](../../tools/intel_gpu_families.json) and the
[paired-binding assertion](../../tools/assemble_intel_family.py).

The kernel pair is `AppleIntelBDWGraphics.kext` plus
`AppleIntelBDWGraphicsFramebuffer.kext`. The accelerator declares
`IOAcceleratorFamily2`, `IOGraphicsFamily`, `IOPCIFamily`, `IOSurface` and KPI
dependencies. The framebuffer also declares `AppleGraphicsDeviceControl`,
`IOACPIFamily` and `IOReportFamily`; exact required versions and personality
records are in `candidates/broadwell/manifest.json`. All non-KPI bundle IDs
were found in the offline extensions catalog, which does not establish a
BootKC link.

The [Broadwell layer builder](../../tools/intel_legacy_family.py) selects
the pinned PSP `2.0.5` OCLP driver, Metal and userspace layers. Inputs are
HAO `b3367205`, PSP archive SHA-256
`1c290781bc726759ff37a110ffcb7182a6c6fd3d8ebce112d134d482c8de52a3`,
Golden Gate `26B131`, macOS `26.5` SDK and cached Metal toolchain `32023.883`.
The [family controller](../../tools/rebuild_intel_families.py) does not attach
the Ivy-specific runtime and driver adapters to Broadwell. Read the
[shared input guide](../INTEL-FAMILY-BUILD.md) for read-only donors and JSON.

## Build and offline verification

From the repository root, with the input JSON and Metal tool environment from
the shared guide:

```sh
: "${INTEL_INPUTS:?set path to the documented source-inputs JSON}"
: "${HAO_SOURCE:?set path to pinned HAO b3367205 checkout}"
: "${INTEL_BASELINE_EXTENSIONS:?set path to 25G342 extensions role}"
PY=/usr/local/lib/hao/python/bin/python3.12
INTEL_OUT="/private/tmp/hao-intel-broadwell-$(date +%Y%m%d%H%M%S)"
"$PY" tools/rebuild_intel_families.py --inputs "$INTEL_INPUTS" --output "$INTEL_OUT"
"$PY" tools/verify_intel_families.py --hao "$HAO_SOURCE" --root "$INTEL_OUT/candidates"
"$PY" tools/audit_intel_candidate_metadata.py --root "$INTEL_OUT/candidates" \
  --baseline "$INTEL_BASELINE_EXTENSIONS" --lock tools/intel_build_reference.json
```

Use `candidates/broadwell/payload/gpu`, `renderbox-overlay/manifest.json`,
`manifest.json`, `inputs.lock.json` and `gpu_payload.row`. The reference has
**609 entries**, 37 signed Mach-O files, 15 complete code objects and a
four-file RenderBox overlay. Expected payload SHA-256:
`3bca90dd8ebd07dc18421be40a17472b305604058042d154cb36272f1c8b5401`;
HAO row: `51b90dea8433020868d8cf264f6f7730ca28e002a84f6e117819e610a061b01e`;
RenderBox manifest: `9a61ff411295585b7d54b47da6dcc92a95abdf72b8bed7944ca26ca2601c41ef`.
The [reference lock](../../tools/intel_build_reference.json) records the
independent build; `--reference` on the verifier repeats the byte comparison
against another new build.

## Offline HAO extensions role

Using the pinned `25G342` stock role and HAO `b3367205` from above, package
the verified `broadwell` GPU payload into a local HAO `extensions` role:

```sh
"$PY" tools/build_offline_extensions_role.py --family broadwell \
  --stock-role "$INTEL_BASELINE_EXTENSIONS" --hao "$HAO_SOURCE" \
  --input "$INTEL_OUT/candidates/broadwell" \
  --out /path/to/new-local-roles/run-a/broadwell
"$PY" tools/verify_offline_extensions_roles.py --hao "$HAO_SOURCE" \
  --run-a /path/to/new-local-roles/run-a \
  --run-b /path/to/new-local-roles/run-b --family broadwell
```

Build `run-b/broadwell` from an **independent** Intel candidate tree via the
[eight-role procedure](../OFFLINE-EXTENSIONS-ROLES.md). The role path is
`run-a/broadwell`; its manifest and lock are `run-a/broadwell/manifest.json`
and `run-a/broadwell/build.json`. Expected HAO hash excluding `build.json`:
`d3dd4e9945cba88c18207e65b6c602a82ee7f5bf53df56b77e050afd34a43607`.
Two local X299 builds matched per file, mode and symlink. The role contains
BDW accelerator/framebuffer kexts and userspace bundles. RenderBox remains
a separate overlay.

## Boot and hardware acceptance

The GPU-specific kext inventory, dependencies and paired PCI bindings passed
offline checks, as in the AMD candidate inventory. A Broadwell target needs
its board/CPU and EFI, PCI revision/location, effective ID, BDW framebuffer
and connector plan, panel, memory reservation and any Iris Pro eDRAM details.
**Static target EFI: not checked. BootKC link: not run. Hardware boot with
this package: not run.** Retain the owner's established HAO startup prerequisites. Local
file-signature checks do not establish kernel admission, a collection
link or device attachment. See the
[common readiness record](../INTEL-BOOT-READINESS.md).

On an authorized target, verify loaded BDW accelerator/framebuffer and file
hashes; native display, connectors, hotplug and sleep/wake; Metal render and
compute readbacks; Finder, Dock, widgets, dynamic icons, first-login UI and
RenderBox over restarts and longer uptime. Litemint09 reports an HD 5500
**generic software-graphics boot** on a different machine, not Broadwell
acceleration or a test of this package; see the
[community record](../../stacks/INTEL-IGPU.md).
