# Z790 / RX 6800 XT: HAO Golden Gate build

**New build, starting from zero?** Begin with [downloads, prerequisites and
AI-assisted preparation](START-HERE.md), then return here after reviewing
your own board/host/EFI adaptation. Existing Doğan builds continue below.

**December 24 full synchronization update:** after the GPU/RenderBox base
described here, use the [current full-sync build and native snapshot guide](../../docs/CHRISTMAS-METAL-SYNC.md)
for the complete WindowServer queue, SDR/HDR ring, commit-time Managed sync
and completed-wait candidate. All 13 outputs were independently rebuilt.
Radeon VII has the verified installed-output result. Dogansan reports
[flicker-free SDR on Z790/RX 6800 XT](../../docs/DECEMBER-24-RX6800XT-SDR.md), with supplied 12/12 hashes
matching the reference; HDR cursor artifacts remain open. Galisrule reports
[flicker-free SDR on Z370/RX 6900 XT](../../docs/RX6900XT-FULL-SYNC-RESULT.md), with Metal/OpenCL passed,
HDR untested and desktop sluggishness still open. His native/signature and
12/12 output checks are supplied tester output; the manifest/helper hashes
match, while a complete new installed Metal hash list remains pending.
The other ten outputs await their own full-sync hardware tests.

This is the **single current installation sequence** for the ASUS ROG Maximus
Z790 Dark Hero, i5-14600K and Gigabyte RX 6800 XT (`1002:73bf`, revision
`c1`). Target macOS is Golden Gate `27.2.1 (26B131)`; the Intel Tahoe donor is
`25G342`; HAO Patcher is pinned to
`b3367205d7244fb4289a186cb487fea3f3a40235`. Hardware-specific ACPI,
USB, PCI paths, EFI identity and firmware settings must be checked again for
another machine.

For a different GPU or an existing installation, start with the
[fresh-build and snapshot route map](../../docs/FRESH-BUILD-AND-SNAPSHOT-ROUTES.md)
before using this Z790-specific sequence.

For an Intel GPU adaptation, use the separate [Intel build reproducibility
and recovery guide](../../docs/INTEL-BUILD-REPRODUCIBILITY.md): explicit Xcode
selection, stock staging permissions, per-file Kaby/scoped RenderBox checks
and offline resume are separate from this board's image/EFI procedure.
Its [signing follow-up](../../docs/INTEL-BUILD-REPRODUCIBILITY.md#recover-the-reproduced-signature-reservation-variant)
also covers the exactly reproduced 18-path signature-reservation variant and
the unchanged-reference recovery in a separate offline copy.
That route leaves reference hashes unchanged and does not qualify another
board's BootKC or physical boot.

For the HP ZBook Fury 17 G7/UHD 630 adaptation, use the
[public ZBook handoff](../../docs/ZBOOK-UHD630-BUILD.md). It retains the
existing ZBook EFI, registers the Kaby role in the original board recipe,
and gives the later combined scoped RenderBox/Full-Sync native snapshot
steps. The real ZBook image/collection review and hardware test remain pending.

**First-setup preflight for a newly built image:** verify that the EFI
actually used has no `prev-lang:kbd` in OpenCore `NVRAM/Add` and has it once
in `NVRAM/Delete` under Apple GUID
`7C436110-AB2A-4BBB-A880-FE41995C9F82`. Validate that config with the
matching `ocvalidate`. Temporarily disconnect or firmware-disable other
Windows/Linux drives and additional FAT16/FAT32/exFAT **data** volumes for
the first Setup Assistant boot, where possible. Keep the Golden Gate target
and its FAT EFI connected; reconnect other drives after setup. See the
[exact EFI trial](firstboot/LANGUAGE-CHOOSER-EFI-TRIAL.md) and
[physical boot report](firstboot/PHYSICAL-BOOT-REPORT.md) for what was
observed and what remains unproven for other boards.

**Current state:** dogansan completed Steps 2–5 on Tahoe. The full 100 GiB
`navi21-2` [file image and EFI](firstboot/final-evidence-reported-navi21-20261218.json)
and the separate [read-only installed-bundle audit](firstboot/navi21-image-audit-reported-20261218.json)
passed. The image SHA-256 is
`3824344b52dcfd872b1212c42a98e8106a79164aad6c866b6bddfb4c5a60f492`.
He reports that the guarded ADATA transfer and readback passed, APFS grew to
239,847,653,376 bytes, and all 430 substantive EFI files matched. The first
physical Navi 21 boot reached userspace with a black DisplayPort output.
`agdpmod=pikera` brought DisplayPort online; clearing `prev-lang:kbd` brought
up the Language Chooser; and a later boot with three non-APFS SATA drives
disconnected and three mixed-format NVMe controllers hidden in OpenCore
DeviceProperties reached the macOS 27 desktop. He reports visible RX 6800 XT
output on a Samsung Odyssey G85SB at 3440 × 1440, Ethernet and working System
Settings. System Profiler reports Metal 3; X6000 kexts and the Navi 21
accelerator are present. Later ADATA snapshots restored Finder navigation,
the Control Center panel, Finder/Dock/app icons, network/Wi-Fi menu bar
graphics, the live Calendar tile and Liquid Glass in dogansan's reported
physical tests. The broader RenderBox stage is XID `11402`; the earlier
XIDs `474`, `7214`, `8304` and `10314` were preserved. Later reported tests
passed Metal render/compute readback and the full Geekbench 7 Metal suite
on the [shared MPSGraph source output](../../docs/NAVI21-COMPUTE-TRIAL.md).
See the
[physical boot report](firstboot/PHYSICAL-BOOT-REPORT.md#navi-21-image-physical-boots-december-19),
[post-boot results](POST-BOOT.md) and [RenderBox installed hashes](../../evidence/navi21-z790-renderbox-physical-20261219.json).
The ADATA EFI was edited after the image transfer; preserve its current
working state.
In an earlier post-setup trial, he restored ADATA `config.plist` SHA-256
`2f36308a56eaf120af626108c83383ff8681e7891b35eda0e1727ff84ed705f5`
and reached the desktop with all three NVMe drives active. At that snapshot,
Finder opened but did not navigate folders and its icons were placeholders;
the later post-boot fixes above resolved those reported faults. This
does not retroactively qualify the Language Chooser with those drives active.
The earlier `final-3` image and its corrected CryptexFixup EFI reached
WindowServer, which aborted in CoreDisplay. That image lacks the Navi 21
userspace overlay and retains `-radvesa`; it is historical evidence, not a
starting point to patch or boot again.

## Reuse boundary

This is a reproducible procedure for the **recorded Z790 test configuration**,
not a universal HAO image or disk installer. The offline Navi 21 overlay
producer is reusable with the pinned `25G342` donor. The final image builder
[`build_z790_final.py`](firstboot/build_z790_final.py) accepts a work folder,
separate APFS build/input volumes and a fresh attempt name, but it also
requires the reviewed `z790_navi21` recipe, dogansan's board-specific private
EFI and audit, `26B131`/`25G342`, and an Intel Tahoe `25G429` build host.
Another machine needs its own validated EFI, hardware audit and target recipe
before using that builder. Changing volume paths alone does not make the
image suitable for another board or GPU.

The physical writer in Step 5 is narrower still: its target model, capacity,
serial fingerprint, existing two-partition layout, backup and finished image
hashes are fixed to dogansan's ADATA SU630. Other testers **must not** run it
against another disk or substitute a `diskN`. A reusable transfer tool would
need a separately reviewed target profile and image/EFI evidence, plus the
same read-only preflight, readback and installed-EFI checks. That general
transfer tool has not been implemented or qualified. The current dogansan
test remains on the exact pinned path below.

For a different work volume, EFI, board or destination, the
[adaptation map](ADAPTATION.md) lists the corresponding commands **and** code
checks. Editing only shell variables will not bypass the source-specific
guards.

For a **different AMD or Intel GPU**, select its
[fresh-build route](../../docs/FRESH-BUILD-AND-SNAPSHOT-ROUTES.md) and
[family role](../../docs/STACK-PARITY-26B131.md) before the image's final
KDK merge, BootKC link and EFI binding. Check the resulting collection's
actual GPU kexts and PCI personalities; an offline role hash alone cannot
establish that those files survived into the final image. This Z790
RX 6800 XT recipe, its `navi21-2` hashes and ADATA transfer guard cannot
be reused for another GPU or board by changing a model string. A matching
accelerated desktop and scoped RenderBox must precede any family ring-sync
snapshot update. The family guides mark the missing EFI, BootKC and physical
tests explicitly.

## The one build line

| Step | State | Required output before continuing |
| --- | --- | --- |
| 1. Pin source, Apple inputs and private Z790 EFI | **Reported complete** on dogansan's Tahoe host. Preserve these inputs. | HAO input rows checked, historical private six-kext reference locked, pinned CryptexFixup trial files available separately, dedicated ADATA backup verified. Step 3 creates the corrected seven-kext reference. |
| 2. Build Navi 21 userspace offline | **Reported complete** by dogansan on Tahoe; the published manifest is byte-identical to his reported SHA-256. | Five signed bundles, `manifest.json`, eight reconstructed cache files and ten signed Mach-O files. No installed system changes. |
| 3. Bind the overlay into HAO's Tahoe extensions input | **Reported complete.** Dogansan registered role hash `b2a1d24d35fc35b320c7c4252178250ec5d177fdd08d5f25d177abf4b797a60c` and locked the private GPU reference. | New source-identified, checksum-locked donor artifact selected only by the Z790 final recipe; five bundle signatures and exact executable hashes checked. |
| 4. Assemble a new 100 GiB file image and matching EFI | **Reported complete for `navi21-2`, including the separate read-only audit.** | Rebuilt BootKC and image-specific EFI binding, CryptexFixup, `-crypt_force_avx`, `-v` and no `-radvesa`; installed bundle files, signatures, compiler pairing, EFI and image hashes checked offline. |
| 5. Transfer and boot on the dedicated ADATA SU630 | **Transfer, readback and first desktop reported complete.** The Language Chooser and storage-isolation trials preceded the successful boot. | Keep the ADATA image and edited EFI unchanged as the working baseline. |
| 6. Qualify Navi 21 and restore desktop functions | **Physical RX 6800 XT desktop, Metal readback, OpenCL, complete 11-file shared MPSGraph trial and scoped RenderBox boot reported.** Finder navigation, icons, Control Center, widgets and menu bar graphics work in later snapshots; Glass hover/modal flicker remains with Reduce Transparency off. | Follow the [post-boot plan](POST-BOOT.md), the [RenderBox trial](RENDERBOX-TRIAL.md), and the [compute trial](../../docs/NAVI21-COMPUTE-TRIAL.md) on the booted Golden Gate system. Long-uptime responsiveness of scoped XID `41850` remains under test. |
| 7. Full RX 6800 XT Metal synchronization (December 24) | **Contributor-tested SDR success on XID 62987, Metal 133,000, Reduce Transparency off.** All supplied 12/12 installed hashes and the manifest match; native/fallback, strict-signature and active WindowServer synchronization output are supplied. HDR cursor artifacts remain open. [Current report](../../docs/DECEMBER-24-RX6800XT-SDR.md). | Follow [Step 7](#step-7-full-rx-6800-xt-metal-synchronization): Route A for a new/11-file MPSGraph base, Route B for the existing 12-file ring base. Install only the final full-sync overlay, then verify 12/12 and activation. |

This table is the gate order. A successful intermediate command does not
authorize the next disk operation. The initial X299 Radeon VII image included
its Vega overlay **before** its physical boot; this Z790 line now follows the
same ordering. The Navi 21 binaries are installed in the new image and the
DisplayPort desktop is visible. Later snapshots have reported passing Metal
render/compute readback and compute workloads; those results do not describe
the initial file image before its post-boot snapshots.

## First-boot desktop scope

The Navi 21 integration supplies the **graphics driver candidate**, not the
later X299 desktop repairs. The `1,635` paths noted in the
[X299 reference-root analysis](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/KERNEL-REPAIRS-26B131.md#exact-reproducibility-boundary)
are KDK-only kernel-extension paths relative to HAO's filtered Tahoe donor
role. HAO's pristine-image stage merges the 25G342 KDK into System Extensions
after installing that donor role. These paths are unrelated to Control Center;
the new Z790 image must still be inspected before claiming its exact contents.

Separately, the working X299 Control Center required a matched set of
[1,895 HAO interface-unit and thunk files](https://github.com/kgp-macPro/HAO-X299/blob/main/tools/controlcenter/README.md).
The source-built Runtime variant used for this Z790 first boot explicitly
lacks those external interface units and prebuilt thunks. The X299's visible
Wi-Fi/Bluetooth menu bar images also required a later, **Radeon VII-specific**
[RenderBox correction](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/DECEMBER-5-BREAKTHROUGH.md).
Neither repair is included or qualified for Navi 21 by this image build.
Dogansan has no Broadcom card and disabled his BE200 in BIOS for this test.
That does not defer the UI work: Wi-Fi and Bluetooth icons must render
correctly in their disabled state wherever their controls are shown. Test
their drawing with Control Center and the menu bar, separately from any
future wireless-driver qualification. Use a separate Navi 21-specific
graphics test after establishing a stable Finder and GPU readback. The
RenderBox adaptation follows the other desktop and filesystem fixes; its
widgets, dynamic icons and glass effects are a separate Navi 21 trial.

## Step 1: retain the verified Tahoe inputs

Dogansan reports that his 26B131 IPSW, 25G342 installer and matching KDK
passed their published SHA-256 pins; the HAO input inventory reached 25/25
core rows with zero mismatches; his private Z790 EFI passed OpenCore 1.0.5
`ocvalidate`; the ADATA backup was gzip-tested and hashed. The old 100 GiB
image, its BootKC and its ADATA transfer also have recorded hashes, but **do
not** become inputs to the corrected graphics image by assumption.

For a fresh machine, first complete [the start-from-zero preparation](START-HERE.md).
The [hardware/source reference](STEP-BY-STEP.md),
[Tahoe-host input producer record](firstboot/INPUT-PRODUCTION.md) and
[seven-kext EFI handoff](firstboot/README.md) identify these inputs and their
provenance. Those pages include earlier failed and superseded attempts; they
are evidence, not an alternative run order. A fresh end-to-end reproduction
remains unqualified until Steps 3–5 have executable, checked producers.

## Step 2: build the five-bundle Navi 21 candidate on Tahoe

For a fresh reproduction, run the following in the working **Tahoe Terminal**.
Dogansan has already completed this step; he should continue at Step 3,
because the command stops if `candidate-1` already exists. It reads verified
local files and writes only a new scratch output directory on `HAOBUILD`.
The `AMDShared.bundle`
shell is selected from the extensions role or from the complete same-build
installer extraction. The script pins its metadata, reconstructs four absent
AMDShared executables from the `25G342` OS cache, normalizes the two recorded
Mach-O subtypes, signs nested libraries before bundle executables and checks
AMD dependencies.

```zsh
(
set -e
Z790_WORK="$HOME/z790-hao-work"
Z790_INPUTS="/Volumes/HAOBUILD/z790-hao-inputs"
Z790_PYTHON="$HOME/.local/bin/python3.14"

git -C "$Z790_WORK/HAO-Graphics-Stacks" pull --ff-only

Z790_EXT="$Z790_INPUTS/tahoe-extensions-25G342-26B131/payload/extensions/System/Library/Extensions"
Z790_CACHE="$Z790_INPUTS/donor-inputs-25G342-26B131/out/os-cache"
Z790_OUT="$Z790_INPUTS/navi21-userspace-25G342-z790-candidate-1"
Z790_EXTRA=()
if test ! -f "$Z790_EXT/AMDShared.bundle/Contents/Info.plist"; then
  Z790_AMD_TEMPLATE="$Z790_INPUTS/tahoe-25G342-unpack/tree/System/Library/Extensions/AMDShared.bundle"
  if test ! -f "$Z790_AMD_TEMPLATE/Contents/Info.plist"; then
    Z790_AMD_TEMPLATE="$Z790_WORK/tahoe-25G342-unpack/tree/System/Library/Extensions/AMDShared.bundle"
  fi
  test -f "$Z790_AMD_TEMPLATE/Contents/Info.plist" || {
    echo "AMDShared.bundle shell not found in either 25G342 unpack location."
    exit 1
  }
  Z790_EXTRA=(--amdshared-template "$Z790_AMD_TEMPLATE")
fi

test -d "$Z790_EXT"
test -f "$Z790_CACHE/dyld_shared_cache_x86_64h"
test -f "$Z790_CACHE/SystemVersion.plist"
test -x "$Z790_PYTHON"
test ! -e "$Z790_OUT"

"$Z790_PYTHON" -I "$Z790_WORK/HAO-Graphics-Stacks/tools/navi21_overlay.py" \
  --donor-extensions "$Z790_EXT" \
  "${Z790_EXTRA[@]}" \
  --cache "$Z790_CACHE" \
  --extractor "$Z790_WORK/hao-patcher/tools/cache-dylib/cache_dylib.py" \
  --python "$Z790_PYTHON" \
  --out "$Z790_OUT"

shasum -a 256 "$Z790_OUT/manifest.json"
cat "$Z790_OUT/manifest.json"
)
```

Dogansan reported `manifest.json` SHA-256
`9c9bb38017e9ff5c0b1b13545f2dd1630b2a228a16c185961377ca05d5e6a432`.
The [local Z790-shaped replay
manifest](../../evidence/navi21-z790-offline-check-25g342.json) proves the
producer completed against our pinned local donor; the
[reported Tahoe-host manifest](../../evidence/navi21-z790-dogansan-offline-25g342.json)
records his independent result. Do not publish or transfer Apple-derived
bundle files. Neither result proves the RX 6800 XT works on Golden Gate.

## Steps 3–4: integrate graphics and rebuild the file image

Run this block as the regular user in dogansan's **Tahoe 25G429 Terminal**.
It copies the complete, locked Tahoe extensions role to a new HAO artifact,
changes only the eight added and seven modified Navi 21 files, and selects
that role in the Z790 final recipe. If the artifact already exists from a
stopped registration, the producer **reads and audits its complete file tree**
before adding the missing lock row; it does not overwrite the artifact.
The private-reference producer accepts dogansan's locked six-kext source,
uses only the two pinned CryptexFixup files from his previously staged
`cryptex-efi-trial-1`, adds `-crypt_force_avx`, `-v` and the physically
observed DisplayPort argument `agdpmod=pikera`, and removes `-radvesa` in a
new private copy. It also accepts a corrected seven-kext
source. It never uses the image-bound ADATA config as the reference EFI.
The pinned Tahoe role already contains the X6000, framebuffer, HWServices and
X6800HWLibs kernel extensions; the new role retains them and supplies the
five matching userspace bundles before the collection and image are rebuilt.
The old private reference, historical `final-3` image and installed EFIs
remain available. The file-image builder then stages a fresh kit and rebuilds
the 100 GiB image and its BootKC/EFI binding. HAO's generic post removes
`-v` intentionally; the Z790 builder now finalizes the completed file image
by adding `-v` to both its image ESP and exported EFI, then updates the
manifest and validates the whole result. The last command mounts only
that file image read-only and compares its installed bundles and compiler
file with the staged inputs before writing a small audit report.

```zsh
(
set -e
Z790_WORK="$HOME/z790-hao-work"
Z790_GRAPHICS="$Z790_WORK/HAO-Graphics-Stacks"
Z790_FIRSTBOOT="$Z790_GRAPHICS/ports/z790-navi21/firstboot"
Z790_PYTHON="$HOME/.local/bin/python3.14"
Z790_ATTEMPT="navi21-1"
Z790_FINAL="/Volumes/HAOIMG/z790-hao-final-26B131-$Z790_ATTEMPT"

git -C "$Z790_GRAPHICS" status --short
git -C "$Z790_GRAPHICS" pull --ff-only
Z790_SCRATCH=/Volumes/HAOBUILD "$Z790_PYTHON" -I \
  "$Z790_FIRSTBOOT/produce_navi21_extensions.py" \
  --expected-manifest-sha256 \
  9c9bb38017e9ff5c0b1b13545f2dd1630b2a228a16c185961377ca05d5e6a432
"$Z790_PYTHON" -I "$Z790_FIRSTBOOT/prepare_navi21_reference.py"
Z790_BUILD_VOLUME=/Volumes/HAOIMG Z790_SCRATCH=/Volumes/HAOBUILD \
  "$Z790_PYTHON" -I "$Z790_FIRSTBOOT/build_z790_final.py" \
  --attempt "$Z790_ATTEMPT"
sudo "$Z790_PYTHON" -I "$Z790_FIRSTBOOT/inspect_navi21_image.py" \
  --final-root "$Z790_FINAL"
)
```

The block stops at the first failed gate and preserves the earlier build
folders. If it completes, send the printed role hash and private config hash,
the small `final-evidence.json` and `navi21-image-audit.json` reports, and the
OpenCore validator result. Keep the private EFI and Apple binaries local.
The role is selected only by `z790-navi21-26B131.json`; the old bootstrap
recipe remains an historical record. The image audit is an offline file check,
not evidence of a working DisplayPort output or Metal acceleration.

### Finish dogansan's existing `navi21-2` image

Dogansan has **already run** both producers and the complete 100 GiB assembly.
Do not rerun them and do not start `navi21-3`. In the working Tahoe terminal,
pull the updated public checkout and run only the image finalizer below. It
requires the already completed `assembly/work/build.json`, the HAO exported
EFI and an identical EFI partition inside the named file image. It changes
only `boot-args` in those two EFI copies, records the new EFI manifest, runs
OpenCore validation and emits `final-evidence.json`. The ADATA and the
working Tahoe EFI are not targets. On Tahoe `25G429`, `hdiutil` has returned
both slice-only output and two whole disks: the image's GPT disk and a
separate APFS container disk. The finalizer selects the GPT disk by its
`GUID_partition_scheme` hint, or a single unambiguous slice parent when no
whole-disk row is present. The attempts with `c9b1264` and `b2745e3`
stopped at this check before mounting the EFI or changing the image.

**Attachment parser failures on Tahoe 25G429:**

| Finalizer revision | `hdiutil attach -nomount -plist` result | Why it stopped |
| --- | --- | --- |
| `c9b1264` | Only `/dev/diskNs1` and `/dev/diskNs2` slice entries, no `/dev/diskN` whole-disk entry. | The fallback derived the parent correctly, then an unconditional failure discarded it. |
| `b2745e3` | `/dev/disk25` (`GUID_partition_scheme`) and its slices **plus** `/dev/disk26` (`Apple_APFS`) and its slices. | The parser treated both virtual whole disks as equally eligible and refused the ambiguous choice. |

The current parser chooses the unique `GUID_partition_scheme` whole disk
with an `s1` slice, or derives the sole slice parent when `hdiutil` omits all
whole-disk entries. It rejects mixed or incomplete output. In both reported
stops, OpenCore validation had passed, but the image EFI had not been mounted;
no EFI or ADATA bytes were changed.

Dogansan then ran the corrected finalizer successfully. The separate
read-only `inspect_navi21_image.py` still had an older one-whole-disk parser
and stopped at the same GPT/APFS virtual-disk pair before checking installed
files. That audit now calls the **same GPT selection function** as the
finalizer. This third stop did not alter the image or ADATA.

```zsh
(
set -e
Z790_GRAPHICS="$HOME/z790-hao-work/HAO-Graphics-Stacks"
Z790_FINAL="/Volumes/HAOIMG/z790-hao-final-26B131-navi21-2"
Z790_PYTHON="$HOME/.local/bin/python3.14"
git -C "$Z790_GRAPHICS" status --short
git -C "$Z790_GRAPHICS" pull --ff-only
test ! -e "$Z790_FINAL/final-evidence.json"
test -f "$Z790_FINAL/assembly/work/build.json"
sudo "$Z790_PYTHON" -I \
  "$Z790_GRAPHICS/ports/z790-navi21/firstboot/finalize_navi21_efi.py" \
  --final-root "$Z790_FINAL" --apply
sudo "$Z790_PYTHON" -I \
  "$Z790_GRAPHICS/ports/z790-navi21/firstboot/inspect_navi21_image.py" \
  --final-root "$Z790_FINAL"
)
```

Preserve `navi21-2`, `final-3`, the previous ADATA installation and all
private EFI copies. Send the two small JSON reports and the OpenCore
validation result. Dogansan has completed this section; continue at Step 5.

### Resume after the completed EFI finalization

Dogansan already has `navi21-2/final-evidence.json`; do **not** rerun the
finalizer or any builder. On the Tahoe host, pull the current graphics
checkout and run only this read-only audit:

```zsh
(
set -e
Z790_GRAPHICS="$HOME/z790-hao-work/HAO-Graphics-Stacks"
Z790_FINAL="/Volumes/HAOIMG/z790-hao-final-26B131-navi21-2"
Z790_PYTHON="$HOME/.local/bin/python3.14"
git -C "$Z790_GRAPHICS" status --short
git -C "$Z790_GRAPHICS" pull --ff-only
test -f "$Z790_FINAL/final-evidence.json"
test ! -e "$Z790_FINAL/navi21-image-audit.json"
sudo "$Z790_PYTHON" -I \
  "$Z790_GRAPHICS/ports/z790-navi21/firstboot/inspect_navi21_image.py" \
  --final-root "$Z790_FINAL"
)
```

The audit hashes the existing image, mounts it read-only, compares the five
installed Navi 21 bundles and the GPU compiler with their pinned inputs,
detaches the image and writes `navi21-image-audit.json`. It does not rebuild
or change the file image and does not access the ADATA.

### KDK order and compiler pairing: comparison with the Intel ZBook

The [shared order audit](../../docs/GPU-ASSEMBLY-ORDER.md) documents the newly
corrected Kaby/ZBook path. It does not change this Navi 21 role, its AMD
compiler or its verified reference hashes. Where the separate AMD PCI-binding
source correction is used, it remains after the KDK merge and before KCs;
see [AMD kernel/PCI binding](../../docs/AMD-KERNEL-PCI-BINDING.md).

This Z790 route already requires `inspect_navi21_image.py` **after the full
image build and before the writer**: complete installed Navi 21 bundle trees,
strict signatures and the exact `26B131` GPUCompilerImplLazy pairing must
match. Keep that ordering. A successful role producer or disk readback alone
cannot replace the completed-image audit. The Intel subtype/LLVM finalizer
must not be applied to AMD; its source hook explicitly skips this role.

## Step 5: ADATA transfer after the file-image audit

The historical `final-3` ADATA writer remains disabled. The new
[`inspect_navi21_adata.py`](firstboot/inspect_navi21_adata.py) and
[`write_navi21_adata.py`](firstboot/write_navi21_adata.py) are pinned to
dogansan's exact `navi21-2` image, its EFI and read-only audit, the verified
ADATA backup and the known ADATA serial fingerprint. They are **not generic
writers for another tester's disk**. The preflight expects the dedicated
**240.1 GB ADATA SU630 SATA SSD** with the two partitions left by the old GG
test. The entire ADATA, including that installation, will be erased. The
working Tahoe and Samsung boot drives must be on other physical disks.

Run the following on dogansan's **Tahoe 25G429** system. The first command is
read-only and has no mount or disk-write operation. `set -e` stops the block
if it fails. The writer then repeats every source, backup, target and hash
check under `sudo` before unmounting and writing the dynamically discovered
ADATA disk; it does not accept a guessed `diskN`. It writes and reads back the
100 GiB image, relocates and verifies GPT for the 240.1 GB disk, expands APFS,
and compares the installed EFI byte for byte with the image-bound EFI.

```zsh
(
set -e
Z790_GRAPHICS="$HOME/z790-hao-work/HAO-Graphics-Stacks"
Z790_FIRSTBOOT="$Z790_GRAPHICS/ports/z790-navi21/firstboot"
Z790_PYTHON="$HOME/.local/bin/python3.14"
git -C "$Z790_GRAPHICS" status --short
git -C "$Z790_GRAPHICS" pull --ff-only
"$Z790_PYTHON" -I "$Z790_FIRSTBOOT/inspect_navi21_adata.py"
sudo "$Z790_PYTHON" -I "$Z790_FIRSTBOOT/write_navi21_adata.py" \
  --write --erase ADATA-SU630 \
  --target-serial-sha256 83b6fdfc25e5603db3543069177115ab752df29ec50156633335585446015c2c
)
```

Proceed to a physical boot **only** if the final output says
`NAVI21_ADATA_TRANSFER_COMPLETE`, `EFI MATCH`, and the disk verification and
APFS resize succeed. Otherwise preserve the terminal output and stay in
Tahoe. The image and backup hashes are read again during the guarded write;
this can take time but does not rebuild the image.

## Step 6: physical graphics qualification

Perform the remaining fix development and trials while booted into the
working **Golden Gate installation on the ADATA**, using recoverable System
snapshots. Tahoe remains the initial image-build host and a fallback if Golden
Gate fails to boot; it is not the host for the post-boot Finder, Dock, Control
Center, filesystem and RenderBox adaptations. See the [current post-boot
guide](POST-BOOT.md) for the ordered procedure; the older
[`AFTER-FIRST-BOOT.md`](AFTER-FIRST-BOOT.md) is a historical record.

The physical attempts, `agdpmod=pikera` and Language Chooser EFI edits, and
the storage-isolation boot are recorded in the
[physical boot report](firstboot/PHYSICAL-BOOT-REPORT.md#navi-21-image-physical-boots-december-19).
The initial spinner after language selection disappeared when dogansan
disconnected three non-APFS SATA drives and hid three mixed-format NVMe
controllers in OpenCore DeviceProperties. This is a reported outcome of the
combined isolation test, not proof that one named filesystem caused the wait. Keep the
working ADATA EFI, its FAT EFI partition and the same DisplayPort connection.
For a fresh build of the recorded Z790 configuration, build and boot the base
image through Steps 1–5, then stage the separate desktop, RenderBox and
compute overlays from source on **Golden Gate** and apply each only after its
read-only plan to a recoverable snapshot. An already installed system starts
at the same post-boot sequence without rebuilding or rewriting its image.
The initial image recipe does not yet embed these later overlays. Use the
[post-boot plan](POST-BOOT.md) for the ordered desktop work, the
[RenderBox source and snapshot route](../../docs/SCOPED-RENDERBOX-TRIAL.md),
the [shared MPSGraph builder and snapshot route](../../docs/NAVI21-COMPUTE-TRIAL.md),
and the final [RX 6800 XT full-sync step](#step-7-full-rx-6800-xt-metal-synchronization).
HurricanX's RX 6900 XT shader/compiler findings and
the X299 Radeon VII RenderBox fixes are reference evidence, not automatic
Z790 patches.

<a id="step-7-optional-rx-6800-xt-metal-ring-sync-trial"></a>

## Step 7: full RX 6800 XT Metal synchronization

This is the **current December 24 full-sync installation step**, using
`--target rx6800xt-mpsgraph`. It supersedes the older ring-only installation commands.
The final helper combines the WindowServer shared queue, SDR/HDR ring tracking,
commit-time Managed-buffer correction and bounded completed waiting.
[Source, pinned hashes, licence and current test status](../../docs/CHRISTMAS-METAL-SYNC.md).

### 7.1 Choose the correct starting point

| Starting point | What to do |
| --- | --- |
| Newly assembled Golden Gate image | Finish the initial board-specific image/EFI/BootKC and reach an accelerated desktop. Install and verify the exact **11-file MPSGraph output** and the corrected **scoped RenderBox** first. Then use **Route A** below. |
| Existing accelerated installation with that exact 11-file MPSGraph bundle | Preserve the working installation and scoped RenderBox; use **Route A**. No Golden Gate reinstall is needed. |
| Existing exact 12-file MPSGraph + earlier ring-sync bundle | Use **Route B**. It replaces the existing helper rather than stacking a second one. No Golden Gate reinstall is needed. |
| Already running the December 24 full-sync output | Verify its complete output against your existing `source-record.json`; do not rebuild or deploy it again merely because it has twelve files. |
| Original driver, unknown/custom bundle, wrong build, or unverified GPU/RenderBox base | Complete the appropriate base/compute/RenderBox qualification first. Do not select a route by file count alone or bypass a hash mismatch. |

The initial image does **not** contain the later complete current desktop
state. This final userspace snapshot follows the base build; it does not
replace GPU kernel integration or relink BootKC. Existing OpenCL and the
MPSGraph helper must remain intact. Dogansan now [reports a physical SDR
success on XID 62987](../../docs/DECEMBER-24-RX6800XT-SDR.md), with Reduce
Transparency off and Geekbench 7 Metal 133,000. HDR cursor-following black
boxes remain open. His supplied 12/12 installed hashes and manifest match
the published output, with native/fallback, strict-signature and active
WindowServer synchronization output. The earlier ring-only result stays separate.

### 7.2 Set paths and inspect the installed input

Run on the intended **Golden Gate 26B131** installation, after its accelerated
base is verified. For a fresh build, first finish the earlier sections and
its MPSGraph/scoped RenderBox steps. Use Xcode **26.5** x86_64 clang/SDK.
`basekit` is the [original Community Kit](https://github.com/user-attachments/files/36721146/Golden-Gate-27.3-Community-Kit-26C62.zip);
`kit` is the [v20 source package](https://github.com/user-attachments/files/36805730/Golden-Gate-RX6000-Graphics-Installer-v20.zip).
Extract both as data. Content pins are checked by the builders and listed
in the full-sync guide; a ZIP repackage does not replace those content checks.
Never run the upstream `install.sh`. Keep Apple/licensed outputs local.
The `base` and `out` directories below must be **new**:

```sh
gfx=/path/to/HAO-Graphics-Stacks
hao=/path/to/pinned-hao-patcher
py=/usr/local/lib/hao/python/bin/python3.12
basekit=/path/to/Golden-Gate-27.3-Community-Kit-26C62
kit=/path/to/Golden-Gate-RX6000-Graphics-Installer
developer=/path/to/Xcode26.5.app/Contents/Developer
clang="$developer/Toolchains/XcodeDefault.xctoolchain/usr/bin/clang"
sdk="$developer/Platforms/MacOSX.platform/Developer/SDKs/MacOSX.sdk"
bundle=/System/Library/Extensions/AMDRadeonX6000MTLDriver.bundle
base="$HOME/hao-ring-input-rx6800xt-mpsgraph-1"
out="$HOME/hao-full-sync-rx6800xt-mpsgraph-1"

sw_vers -buildVersion
/usr/bin/codesign --verify --deep --strict --verbose=2 "$bundle"
"$py" -I - "$bundle" <<'PYCOUNT'
from pathlib import Path
import sys
root = Path(sys.argv[1])
print("Installed bundle files:", sum(p.is_file() for p in root.rglob("*")))
PYCOUNT
diskutil apfs listSnapshots /
```

Require `26B131`, a valid signature and the expected base. The following
builders/checkers verify **all hash values**, not just the count. Record the
installed scoped RenderBox hashes and preserve the current compute manifests.
**Run one route, not both.**

The documented eleven-file-to-final route was [rebuilt and checked offline](../../evidence/christmas-main-guide-routes-26b131.json) for both Radeon VII and RX 6800 XT. Its final twelve-file payload and manifest equal the published full-sync reference. This is a build validation, not another hardware boot.

### 7.3 Route A: 11-file MPSGraph base, including a fresh build

Create the ring-input container **offline**, check the installed eleven-file
base, then build the final full-sync output from that local intermediate:

```sh
"$py" -I -B "$gfx/tools/stage_rx6800xt_ringsync_trial.py" \
  --bundle "$bundle" --kit "$basekit" --hao "$hao" --model rx6800xt \
  --clang "$clang" --sdk "$sdk" --out "$base"
"$py" -I -B "$gfx/tools/check_ringsync_bundle.py" \
  --record "$base/source-record.json" --bundle "$bundle" --which input
input="$base/complete-bundle/System/Library/Extensions/AMDRadeonX6000MTLDriver.bundle"
"$py" -I -B "$gfx/tools/stage_metal_sync_upgrade.py" \
  --target rx6800xt-mpsgraph --input "$input" --kit "$kit" \
  --clang "$clang" --sdk "$sdk" --out "$out"
```

Require the installed input check to pass **11/11** with a strict signature.
**Do not install `"$base/overlay"`.** It is only an offline intermediate;
the final overlay to install is **`"$out/overlay"`**. Do not compare the
installed eleven-file bundle against the intermediate twelve-file input
inventory in the final record: Route A's installed-input check is the
`check_ringsync_bundle.py` command above. Continue at 7.5.

### 7.4 Route B: existing 12-file MPSGraph + earlier ring-sync installation

Build directly from the installed exact twelve-file input and verify it:

```sh
"$py" -I -B "$gfx/tools/stage_metal_sync_upgrade.py" \
  --target rx6800xt-mpsgraph --input "$bundle" --kit "$kit" \
  --clang "$clang" --sdk "$sdk" --out "$out"
"$py" -I -B "$gfx/tools/check_metal_sync_upgrade.py" \
  --record "$out/source-record.json" --container "$bundle" --which input
```

Require **12/12**, matching modes/symlinks and strict signature. A different
input must stop here. Reusing the earlier native snapshot state is not a
new deployment: create the new state below and retain its stable fallback.

### 7.5 Verify the final twelve-file container and exact three-file overlay

Both routes now use the same commands:

```sh
candidate="$out/complete-bundle/System/Library/Extensions/AMDRadeonX6000MTLDriver.bundle"
"$py" -I -B "$gfx/tools/check_metal_sync_upgrade.py" \
  --record "$out/source-record.json" --container "$candidate" --which output
cat "$out/overlay/manifest.json"
```

Require **12/12**, modes, symlinks and strict signature. Compare the exact
values with the published reference before proceeding:

```sh
"$py" -I - "$out/source-record.json" \
  "$gfx/evidence/christmas-metal-sync-offline-26b131.json" \
  "rx6800xt-mpsgraph" <<'PYLOCK'
import json, sys
local = json.load(open(sys.argv[1]))
expected = json.load(open(sys.argv[2]))["results"][sys.argv[3]]
for key in ("output_hashes", "output_inventory"):
    if local[key] != expected[key]:
        raise SystemExit("STOP: published reference differs: " + key)
if local["overlay_manifest_sha256"]["overlay"] != expected["overlays"]["overlay"]["manifest_sha256"]:
    raise SystemExit("STOP: published overlay manifest differs")
print("PASS: published 12/12 output, modes, symlinks and manifest")
PYLOCK
```

Rebuilding in a second new output directory must reproduce the same locks.
`libHAOMPSGraphHeap.dylib` is unchanged. The final overlay contains exactly:

```text
System/Library/Extensions/AMDRadeonX6000MTLDriver.bundle/Contents/Frameworks/libHAORingSync.dylib
System/Library/Extensions/AMDRadeonX6000MTLDriver.bundle/Contents/MacOS/AMDRadeonX6000MTLDriver
System/Library/Extensions/AMDRadeonX6000MTLDriver.bundle/Contents/_CodeSignature/CodeResources
```

No RenderBox, shader-resource, OpenCL, kernel-extension or EFI path belongs
in this overlay. The helper is replaced at the same dependency path;
executable `__text` and the existing dependencies are retained for Route B.
Route A adds the checked weak dependency only in its local intermediate.

### 7.6 Prepare a native snapshot with a fixed working fallback

Use your **own actual Snapshot UUID and XID** from `diskutil`; the UUID is
not the suffix of the `com.apple.bless.…` name. The fallback must contain
the verified compute/scoped RenderBox base. Do not copy KGP's or another
tester's UUID/XID. Follow the [native snapshot guide](../../docs/SNAPSHOT-ROLLBACK.md).
If this fallback is a previous native deployment, add
`--inherit-state /path/to/previous-state` **at the first check**.
Existing HAO security prerequisites must already be satisfied; do not relax
settings to force the command.

```sh
snapshot="$gfx/tools/snapshots/snapshot.py"
state="${out}-snapshot"
fallback_uuid="REPLACE_WITH_YOUR_ACTUAL_STABLE_SNAPSHOT_UUID"
fallback_xid=REPLACE_WITH_YOUR_STABLE_XID
sudo "$py" -I -B "$snapshot" --check --hao "$hao" \
  --overlay "$out/overlay" --state "$state" \
  --fallback-uuid "$fallback_uuid" --fallback-xid "$fallback_xid" \
  --preserve-dir System/Library/Frameworks/OpenCL.framework \
  --preserve-dir System/Library/Frameworks/OpenGL.framework \
  --preserve-dir System/Library/LaunchAgents \
  --preserve-dir usr/lib/windowserver_filter.dylib \
  --preserve-dir System/Library/LaunchDaemons/com.apple.WindowServer.plist
```

Review all three manifest paths: each must be accounted for as a write,
attribute update or already current, with no deferred/unrelated path. Re-run
Route A's or Route B's installed-input check if anything changed during
building. Native checking preserves scoped RenderBox and the listed compute
components. Do not carry a diagnostic filter or activate a second queue hook.
Only after the complete input, signature, scope and fallback checks pass:

```sh
sudo "$py" -I -B "$snapshot" --deploy --state "$state"
diskutil apfs listSnapshots /
```

Record the candidate UUID/name/XID and receipt. The helper verifies the new
snapshot, restores the backing System and selects the candidate by native
UUID. **Finish all assistant work before a normal reboot.**

### 7.7 After reboot: verify activation, graphics and retained compute

```sh
"$py" -I -B "$snapshot" --verify --state "$state"
"$py" -I -B "$gfx/tools/check_metal_sync_upgrade.py" \
  --record "$out/source-record.json" --container "$bundle" --which output
log show --last 20m --style compact \
  --predicate 'process == "WindowServer" AND eventMessage CONTAINS "hao-v20-metal"'
```

Require **12/12**, strict signature and the matching
`GFX10_MtlDevice; queue=1 ring=1 dmfix=1` startup line,
with completed-wait cap 25000 microseconds. The inherited upstream internal
banner can still say `amd_onequeue_v14`; use the `hao-v20-metal` activation
line to identify this HAO adaptation.

With **System Settings → Accessibility → Display → Reduce Transparency = off**
and **Increase Contrast = off**, repeat Spotlight, Apps, AMC/MEP, Dock,
Finder, Control Center, menu panels and Appearance triggers. Include quiet
and moving mouse periods. Retest Metal render/compute, MPSGraph, OpenCL,
full Geekbench Metal/OpenCL, widgets, dynamic icons, iWork/iCloud and
responsiveness. Keep new uptime and restart results separate.

Record **SDR and HDR separately**, including display settings, stationary
and moving cursor periods and the same UI triggers. The current SDR success
does not close the reported HDR cursor-following black-box issue.

**Do not reapply the older MPSGraph overlay afterwards.** It would replace
the new driver/signature. Instead verify its retained helper and the existing
OpenCL manifest. Dogansan's [SDR hardware result](../../docs/DECEMBER-24-RX6800XT-SDR.md)
now includes matching supplied 12/12 hashes and manifest, native/fallback,
strict-signature and active WindowServer synchronization output. Continue
collecting the fresh OpenCL/RenderBox lists, readback and benchmark files.
Test SDR and HDR separately: cursor-following black boxes remain reported
in HDR. Keep benchmark files, settings,
restart and uptime results specific to this snapshot.

### 7.8 Roll back to the same recorded stable snapshot

```sh
sudo "$py" -I -B "$snapshot" --rollback --state "$state"
```

This selects the existing stable UUID, without creating a replacement
snapshot or restoring payload files. Finish assistant work before rebooting
back. After that boot:

```sh
"$py" -I -B "$snapshot" --verify --which fallback --state "$state"
```

Keep the state accessible from the compatible maintenance system if a test
cannot reach the desktop. HAO live `--revert` is not used. Historical
ring-only observations remain in the dated [December 23 records](../../docs/AMD-RINGSYNC-TRIAL.md).

## Earlier records

The [first physical boot report](firstboot/PHYSICAL-BOOT-REPORT.md),
[`final-3` image evidence](firstboot/final-evidence-reported-20261218.json),
[ADATA transfer record](firstboot/physical-transfer-reported-20261218.json),
[cryptex trial](firstboot/CRYPTEX-EFI-TRIAL.md) and
[December 18 correction rationale](BUILD-CORRECTION-20261218.md) explain the
path to this version. [BUILD-PATH.md](BUILD-PATH.md),
[STEP-BY-STEP.md](STEP-BY-STEP.md) and [AFTER-FIRST-BOOT.md](AFTER-FIRST-BOOT.md)
are earlier records. Keep their hashes and failed attempts for audit, but
use **this** file for the next action and build order.
