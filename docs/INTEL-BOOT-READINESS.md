# Intel graphics candidates: offline and boot readiness

**Existing installation or new source build?** Start with the
[current Intel route overview](INTEL-EXISTING-HAO.md). The six-family table
below records the original offline packages, not a requirement to reinstall
an already working system. Existing or repaired variants retain their own
records and qualification; they do not prove every original package.

**Separate Iris Xe 9a49 update:** the [dedicated port](IRIS-XE-9A49-BUILD.md)
now includes an exact-UUID offline collection proof for its three TGL kernel
extensions. That proof concerns this new 9a49 port, not the six donor-family
packages documented below, and does not qualify the Surface's full image/EFI
or physical boot. There is now an Xe test candidate; hardware remains open.


This record applies to the six Golden Gate `26B131` Intel source families.
It distinguishes four outcomes: an **offline GPU/RenderBox build**, a **static
review of an exact target-board EFI**, a **linked and accepted BootKC**, and a
**physical boot on the target iGPU**. None implies the next. The existing
Z790 reference EFI is for an AMD GPU and is not an Intel target-board EFI.

## Completed on the Intel X299

The [source controller](../tools/rebuild_intel_families.py) assembled the
original five GPU payloads and their four-file RenderBox overlays. Ice Lake
and the updated Kaby variant were assembled from the same pinned inputs in
two independent local runs; the expanded controller has not yet been rerun
end to end. The
[independent verifier](../tools/verify_intel_families.py) compared every file,
mode and symlink with a separate build and checked the HAO payload row hashes.
All six pairs matched the [committed reference locks](../tools/intel_build_reference.json);
the [hash verification report](../evidence/intel-family-verification-26b131.json)
records their payload and overlay hashes.
The [metadata auditor](../tools/audit_intel_candidate_metadata.py) independently
reopened each emitted kext `Info.plist` and program, compared them with its
manifest, confirmed that each RenderBox PCI ID appears in both an accelerator
and a framebuffer personality, and found every declared non-kernel kext ID in
the pinned offline extensions catalog. The
[six-family metadata report](../evidence/intel-metadata-26b131.json) records
those checks. The exact dependency versions and
personality records remain in each candidate's `manifest.json`.

This catalog check establishes **name presence only**. It does not resolve
kernel symbols, prove dependency version compatibility, validate a BootKC,
authorize a signature for boot, or show physical driver attachment. The
assembler's `codesign --verify` checks the produced code objects locally; an
ad-hoc signature is not evidence that enforced platform integrity accepts a
modified system component.

The existing [AMD kernel/PCI audit](AMD-KERNEL-PCI-BINDING.md) and
[Z790 hardware record](../stacks/NAVI21-Z790-HAO-TEST.md) provide the comparison:
an AMD card also needs an exact accelerator/framebuffer match and an exact
board-specific image. These Intel candidates now supply their GPU-specific
kext inventory, userspace layers, PCI pairings, RenderBox guards and hashes.
They do **not** inherit the Z790 EFI, its board inputs, a linked BootKC, or
dogansan's RX 6800 XT physical result. The AMD boot mechanism's security
requirements are common to HAO; changing the GPU family does not remove them.

| Integration question | Existing AMD reference | Six Intel candidates |
| --- | --- | --- |
| GPU programs and userspace | Radeon VII and Navi 21 records identify their own Apple/HAO inputs | Six family payloads and four-file RenderBox overlays rebuilt and independently matched |
| PCI pairing and guarded helper | AMD candidates audit their own accelerator/framebuffer and device guards | Each Intel guard ID is present in both emitted kext personalities; HD 510/610 GT1 guards excluded |
| Declared kext dependencies | AMD build uses a board-specific extension role | Intel declarations match the emitted plists; all non-KPI bundle IDs occur in the pinned offline extensions catalog |
| Board EFI and BootKC | Existing AMD routes document their own board and HAO boot mechanism | No Intel board EFI supplied; no Intel BootKC linked or accepted |
| Hardware | X299 Radeon VII and contributor Z790 RX 6800 XT have separate physical records | No physical result for the six new packages; other Intel reports have different test depth |

## Board-specific work and current boundary

For each target board, record its CPU and firmware, exact iGPU PCI device and
revision, PCI location, display connectors and panel, framebuffer identity,
memory reservation, existing device mapping, original EFI, and a recoverable
boot target. The family manifests provide candidate kext names, bundle IDs,
declared dependencies and PCI personalities. A board-specific static EFI review
can then compare the effective iGPU identity and proposed kext inventory with
those records under the owner's established HAO boot configuration.
**No such Intel board EFI was supplied or statically passed at this original
six-family offline checkpoint.**

The pinned HAO boot route has its own modified-component startup prerequisites.
This documentation does not change those settings or introduce an additional
requirement to restore stock enforcement before a test. Local ad-hoc signature
verification alone does not establish kernel admission. Any changed kernel
stack still needs its exact target's actual collection link and existing
EFI/KC binding review before boot. **No six-family Intel BootKC was linked
at this offline checkpoint.** The separate GG1/GG2/Core Ultra link proofs
retain the scopes stated in their own guides.
The X299's only displayed GPU is an AMD Radeon VII, so **no Intel hardware
boot or GPU readback was performed here**.

## Repeat the available offline checks

Set `HAO_SOURCE` to the pinned source checkout, `INTEL_CANDIDATES` to a fresh
controller's `candidates` directory, and `INTEL_BASELINE_EXTENSIONS` to the
matching `25G342` HAO extensions role's `System/Library/Extensions` directory.
On the X299, the complete command is:

```sh
PY=/usr/local/lib/hao/python/bin/python3.12
"$PY" tools/verify_intel_families.py \
  --hao "$HAO_SOURCE" --root "$INTEL_CANDIDATES" \
  --report /private/tmp/hao-intel-verify.json
"$PY" tools/audit_intel_candidate_metadata.py \
  --root "$INTEL_CANDIDATES" --baseline "$INTEL_BASELINE_EXTENSIONS" \
  --lock tools/intel_build_reference.json \
  --report /private/tmp/hao-intel-metadata.json
```

An independent build can additionally be supplied to the verifier with
`--reference /path/to/other-build/candidates`. The family guides give the
specific IDs, locks and acceptance checks. No command in this document writes
to an installed system, EFI, snapshot or BootKC.

## Physical acceptance record

For an authorized target installation, record the actual loaded accelerator
and framebuffer, effective PCI ID and installed file hashes. Verify the
physical display at its native resolution, all intended connectors, hotplug
and sleep/wake. Run a Metal render **and** compute readback on the Intel device
and compare output bytes, then check Finder, Dock, widgets, dynamic icons,
first-login UI and the scoped RenderBox behavior. Repeat after restart and
record sustained responsiveness. Keep software-only boots, visible desktops,
and fully accelerated readbacks as separate evidence levels.

The controller also emits read-only `components/probes/intel-renderbox-probe`
and `intel-metal-compute-probe`. Their [source and run arguments](../tools/stage_intel_renderbox_probes.py)
are included for the matching physical Intel Metal device. Compiling these
probes on the X299 is **not** a GPU execution result.
