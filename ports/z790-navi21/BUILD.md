# Z790 / RX 6800 XT: HAO Golden Gate build

**December 24 full synchronization update:** after the GPU/RenderBox base
described here, use the [current full-sync build and native snapshot guide](../../docs/CHRISTMAS-METAL-SYNC.md)
for the complete WindowServer queue, SDR/HDR ring, commit-time Managed sync
and completed-wait candidate. All 13 outputs were independently rebuilt;
only the Radeon VII output has the new flicker-free hardware result.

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
| 7. Optional exact RX 6800 XT ring-sync snapshot | **Offline built twice; physical Z790 boot reported by dogansan.** New snapshot `com.apple.bless.C77BCD84-6A51-458C-9DBC-AE3F9FF912CD` booted with HDR active and Geekbench 7 Metal `132,877`; display flicker remains. [Report and limits](../../evidence/navi21-z790-ringsync-physical-26b131.json). | Follow [Step 7 below](#step-7-optional-rx-6800-xt-metal-ring-sync-trial) only after the installed MPSGraph bundle passes its 11/11 input check. The public report does not yet include a flicker comparison or installed 12/12 output hashes. |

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

For a fresh machine, the [hardware/source reference](STEP-BY-STEP.md),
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
"$Z790_PYTHON" -I "$Z790_FIRSTBOOT/inspect_navi21_image.py" \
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
"$Z790_PYTHON" -I \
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
"$Z790_PYTHON" -I \
  "$Z790_GRAPHICS/ports/z790-navi21/firstboot/inspect_navi21_image.py" \
  --final-root "$Z790_FINAL"
)
```

The audit hashes the existing image, mounts it read-only, compares the five
installed Navi 21 bundles and the GPU compiler with their pinned inputs,
detaches the image and writes `navi21-image-audit.json`. It does not rebuild
or change the file image and does not access the ADATA.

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
and the final optional [RX 6800 XT ring-sync trial](../../docs/AMD-RINGSYNC-TRIAL.md).
HurricanX's RX 6900 XT shader/compiler findings and
the X299 Radeon VII RenderBox fixes are reference evidence, not automatic
Z790 patches.

## Step 7: optional RX 6800 XT Metal ring-sync trial

**Physical update:** dogansan [reports a clean boot](../../evidence/navi21-z790-ringsync-physical-26b131.json)
of this trial on his Z790, with HDR active and Geekbench 7 Metal `132,877`.
Flicker still occurs. The report does not yet establish a visual improvement
or document the post-boot 12/12 installed-file and signature checks. Keep the
input, dry-run, fallback and output gates below for any new installation.

This step is the same for a **freshly built Z790** after Steps 1–6 and an
**already installed Z790** that has the exact tested MPSGraph stack. The
fresh `navi21-2` image supplies the initial Navi 21 graphics driver, but
not the later desktop, compute, scoped RenderBox or ring-sync snapshots.
First establish the accelerated desktop, build and boot the
[complete shared 11-file MPSGraph output](../../docs/NAVI21-COMPUTE-TRIAL.md),
and boot the corrected `rx6800xt` scoped RenderBox status profile via its
[separate first-install or post-install route](../../docs/SCOPED-RENDERBOX-TRIAL.md).
For dogansan, the reported XID `41850` is the latest scoped RenderBox
baseline, while XID `31866` contains the physically tested MPSGraph bundle.
Do not assume those facts still describe a later live snapshot: the exact
input check below is the gate.

Run the following on the booted Golden Gate `26B131` Z790 test installation,
**not** against the Tahoe image-builder's System volume. Use Xcode 26.5
x86_64 clang and SDK, the pinned HAO Patcher source, and the published
Community Kit described in the [full ring-sync guide](../../docs/AMD-RINGSYNC-TRIAL.md).
The upstream Kit and the Apple-derived output remain in local storage under
their respective licences. Replace paths with your own; `out` must be new.

```sh
gfx=/path/to/HAO-Graphics-Stacks
hao=/path/to/pinned-hao-patcher
kit=/path/to/Golden-Gate-27.3-Community-Kit-26C62
clang=/path/to/Xcode26.5/Toolchains/XcodeDefault.xctoolchain/usr/bin/clang
sdk=/path/to/Xcode26.5/Platforms/MacOSX.platform/Developer/SDKs/MacOSX.sdk
py=/usr/local/lib/hao/python/bin/python3.12
bundle=/System/Library/Extensions/AMDRadeonX6000MTLDriver.bundle
out=/path/to/new-rx6800xt-ringsync-output

sw_vers -buildVersion
diskutil apfs listSnapshots /
"$py" -I -B "$gfx/tools/stage_rx6800xt_ringsync_trial.py" \
  --kit "$kit" --bundle "$bundle" --hao "$hao" \
  --clang "$clang" --sdk "$sdk" --out "$out"
"$py" -I -B "$gfx/tools/check_ringsync_bundle.py" \
  --record "$out/source-record.json" --bundle "$bundle" --which input
cat "$out/overlay/manifest.json"
snapshot="$gfx/tools/snapshots/snapshot.py"
state="${out}-snapshot"
fallback_uuid="REPLACE_WITH_YOUR_VERIFIED_COMPUTE_AND_SCOPED_RENDERBOX_SNAPSHOT_UUID"
fallback_xid=REPLACE_WITH_YOUR_STABLE_XID
sudo "$py" -I -B "$snapshot" --check --hao "$hao" \
  --overlay "$out/overlay" --state "$state" \
  --fallback-uuid "$fallback_uuid" --fallback-xid "$fallback_xid"
```

Follow the [native snapshot guide](../../docs/SNAPSHOT-ROLLBACK.md) for your
own Snapshot UUID/XID. If the combined compute/RenderBox baseline was a
previous native deployment, add its `--inherit-state /path/to/previous-state`
to the first check. The builder and checker must confirm **11/11 exact input files** and a strict
bundle signature. An older `navi21-2` bundle, dogansan's earlier private
MPSGraph patch, or an unexpected signature must stop here. The dry run
must name exactly three X6000 Metal-bundle paths: the main driver, new
`libHAORingSync.dylib` and `_CodeSignature/CodeResources`. No RenderBox,
shader-resource, kernel or EFI path belongs in this update. The complete
locally signed output has **12 files** and keeps `libHAOMPSGraphHeap.dylib`
byte-identical. This step does not link a BootKC or replace the scoped
RenderBox fix. Keep the known-good boot snapshot and backup; record the
current RenderBox hashes before applying.

Only if the input check, dry-run scope and fallback all pass, create a **new**
test snapshot and reboot before evaluating the change:

```sh
sudo "$py" -I -B "$snapshot" --deploy --state "$state"
```

Reboot into the newly selected snapshot. Then run:

```sh
diskutil apfs listSnapshots /
"$py" -I -B "$snapshot" --verify --state "$state"
"$py" -I -B "$gfx/tools/check_ringsync_bundle.py" \
  --record "$out/source-record.json" --bundle "$bundle" --which output
```

The installed bundle must pass
**12/12** hashes and strict signature verification. Compare the same Dock,
Control Center, Terminal and Finder flicker triggers with transparency on;
check DisplayPort, Metal render/compute readback, the MPSGraph workloads,
OpenCL, widgets, dynamic icons, iWork and responsiveness across restarts.
Record the native receipt, new snapshot UUID/name/XID and any regressions. Do not
reapply the older MPSGraph overlay: it would replace this newly signed Metal
driver. Rollback is `sudo "$py" -I -B "$snapshot" --rollback --state "$state"`;
it selects the same fixed stable UUID. Follow the
[native rollback procedure](../../docs/SNAPSHOT-ROLLBACK.md), including the
compatible maintenance route if the candidate cannot boot.
The Radeon VII improvement is not
an RX 6800 XT test result.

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
