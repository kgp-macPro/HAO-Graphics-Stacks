# HP ZBook Fury 17 G7: GPU role, scoped RenderBox and final Full-Sync

**Current qualification:** Mike now reports reaching the desktop after the
existing-image repair and account preparation in Recovery. He reports the
corrected Scoped RenderBox/Full-Sync activation and matching interface set,
but substantial black artifacts and flicker persist; UHD 630 sampling and
compiler faults remain under investigation. This is a user-reported boot,
not a flicker-free or fully qualified graphics result. The dated build and
first-boot failures below remain history, not instructions to rebuild his
current installation. Other HD 630/HD 5500 owners should start with the
[existing-installation guide](INTEL-EXISTING-HAO.md), not this ZBook's target.

This is the public continuation of mnfesq's Kaby/UHD 630 build handoff.
It targets Golden Gate `26B131`, the verified Tahoe `25G342` donor/KDK and
HAO Patcher `b3367205d7244fb4289a186cb487fea3f3a40235` on an Intel build host.
The reported machine is an i9-10885H ZBook with effective Intel PCI ID
`8086:9bc4`, platform ID `0x3EA50009`, an FHD internal panel and a Quadro
RTX 3000. The Quadro is not part of this Intel graphics package.

**Retain the complete working ZBook EFI unchanged**, including its current
`iMac20,2` SMBIOS, device properties, platform ID and existing Quadro handling.
The earlier `MacBookPro16,4` custom target is historical metadata; it is not
an instruction to change the working EFI.

**December 28 review of Mike's December 27 completion report:** the explicit
**8-byte signing allocation** succeeded on his Tahoe **`25G5511c`** host.
His `finish-result.json` records four successful stages: stock-role check,
GPU/scoped RenderBox signature recovery, reference comparison, and the
Extensions-role/final Full-Sync build. The three reported final hashes match
the unchanged published references below. This is a **tester-confirmed
offline build**, not a physical ZBook GPU or display result.
[Sanitized completion and configuration review](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/zbook-tahoe-host-completion-20261227.json).

**Use the reviewed X299 origin.** Mike's workflow reconstruction identifies
his experimental.3 **X299 assembly** as the source of the working image,
which he subsequently adapted for the ZBook. It does not establish a
successful image build with the enclosed custom ZBook recipe. That custom
target selects `efi_build.base = provided`, which the pinned builder does
not support. The [published X299 source patch](https://github.com/kgp-macPro/HAO-X299/blob/main/patches/0001-hao-patcher-x299-local.patch)
adds `x299_reference` to the upstream `oclp` / `qemu_reference` choices; it
does not implement `provided`. The actual selector was checked against both
targets during review.

The continuation therefore derives the UHD 630 image from
`pipeline/assemblies/x299-26B131-local.json` in the **actual X299 image-build
checkout**, changing only `inputs.extensions` and `repo`. Keep the old
custom ZBook preparation as a record.

**December 28 image-build follow-up: the X299-origin UHD 630 image is now
assembled successfully (`rc=0`). Do not rebuild it.** Both recorded
config-reasons checks passed, and the 1,993-entry working-EFI comparison
passed. The generated-image and working-EFI hashes of `HaoExec` and
`IntelCommpage` match exactly. The later transfer passed, but the first boot failed before Welcome; see the
December 29 prevention note below and the current qualification above.
[Sanitized assembly review and metadata correction](https://github.com/kgp-macPro/HAO-X299/blob/main/evidence/zbook-x299-assembly-20261228.json).

The initial language-entry rejection was a missing **JSON reason**, not a
GPU, runtime or EFI-schema failure: the old X299 target ledger explained
`NVRAM/Add/prev-lang:kbd` but omitted the known `NVRAM/Delete` workaround.
The X299 source patch now includes that reason. Validation remains enabled.
Mike's successful private retry removed the entry only from a staged build
EFI; his working ZBook EFI was not changed. Keep the successful image and
existing graphics outputs; no repeat of the build is required.

> [!IMPORTANT]
> **December 29: fresh-image prevention, not a repair-based installation.**
> Mike's first physical boot failed before Welcome. The old role-before-KDK
> order mixed three signed Intel bundles, and the retained Intel compiler
> needed architecture/LLVM finalization. For future images, section 4 now
> installs the post-KDK/pre-KC source correction and requires a read-only
> audit of the completed image **before transfer or first boot**. Existing
> role/reference hashes and the working EFI remain unchanged. Mike's already
> transferred image uses its separate narrow repair; do not rebuild it.
> [Cause, implementation, X299/Z790 comparison and validation](GPU-ASSEMBLY-ORDER.md).

## 1. Complete or recover the offline graphics build

Follow the [Intel build recovery guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/INTEL-BUILD-REPRODUCIBILITY.md#finish-the-preserved-kaby-build-in-one-command).
Its completion helper creates a separate corrected candidate and resumes
stages 06–09 without extracting the donor again. **If the completion report
already passed, keep that output and do not repeat the successful GPU build.**
Keep the original inputs, reports, generated overlays and transaction records
locally.

The following paths refer to that successful build. Replace the examples
with the actual paths printed by the recovery procedure:

```sh
PY=python3.14
REVIEW="/absolute/path/to/zbook-signature-recovery-directory"
COMPLETED="$REVIEW/completed"
X299="/absolute/path/to/your-original-X299-build-project"
HAO_SOURCE="$X299/build/intel-stage-source"
```

Use a current helper checkout for assembly. Revision `9c8c9fc` remains valid
for GPU recovery/completion, but predates the registration/reuse and EFI-check
changes below. **Do not repeat the successful GPU build.** Obtain a separate
current tool checkout and retain the existing completed output:

```sh
TOOLS_REVIEW="$(mktemp -d "$HOME/hao-zbook-tools.XXXXXX")"
git clone https://github.com/kgp-macPro/HAO-Graphics-Stacks.git \
  "$TOOLS_REVIEW/HAO-Graphics-Stacks"
GFX="$TOOLS_REVIEW/HAO-Graphics-Stacks"
git -C "$GFX" rev-parse HEAD
ZBOOK_TOOLS="$GFX/tools/zbook"
test -f "$ZBOOK_TOOLS/register_assembly.py"
test -f "$ZBOOK_TOOLS/check_efi_unchanged.py"
```

Both HAO repositories contain identical copies of the preparation,
registration and read-only checks in [`tools/zbook/`](../tools/zbook/README.md).
`ZBOOK_TOOLS` may instead identify `tools/zbook` in the HAO-X299 checkout.
No additional private ZIP is required.

| Completed output | Unchanged expected identity |
| --- | --- |
| GPU payload inventory | `4aa518a3f626cd2dedbf85a25b319cd5ed8fcf11bcda4443f51639fa10d44b06` |
| GPU HAO payload row | `a1ca7eacc3b2fbc5e0ea29478d374c28b7980bf7b45fe5ba4e297c609e3a2cf4` |
| Base scoped RenderBox manifest | `9d550ab09ef5ca8c5435dd0a8a7b7331a90277f521d87b664e1621e31aa489da` |
| `roles/kaby`, HAO hash excluding `build.json` | `0f41bd68ebbf32ac89a40d60f7a4bfc5df7f23141d2ef5c1c3a7a35922251653` |
| `roles/kaby/manifest.json` | `7fa7ae1f2b62f287c2842e84fa028a53f364b4df0c606d00c53b63c60c10a250` |
| Final five-file first-install manifest | `1349957ed1164d747e28392571a87eb0ab419d40b2f9c5217305d201e3aebca9` |
| Final four-file update manifest | `b8c8e0f44f0f57eae50dab2088c03ee27b851a39ec965e77f8ffe7a2b4245eb6` |

The role contains the Extensions payload. Its base scoped RenderBox is a
separate output. Final scoped RenderBox and Full-Sync are installed together
after the first verified accelerated boot, using the five-file overlay.
There is no intermediate ring-only boot in this sequence.

<a id="2-prepare-a-derivative-of-the-original-zbook-assembly"></a>

## 2. Prepare a derivative of the proven X299 assembly

**Existing source trees prepared before the language-reason correction:**
only before staging a **future** image, add the missing X299 JSON reason:

```sh
"$PY" -I -B "$ZBOOK_TOOLS/fix_language_reason.py" \
  --target "$HAO_SOURCE/pipeline/targets/x299.json" --apply
```

This changes one reason entry in source metadata, not config.plist, an EFI,
a role or a completed image. New checkouts using the current X299 source
patch already have the reason; repeating the helper preserves an existing
nonempty reason without rewriting the file. **Mike's completed image needs
no rebuild, restaging or repeated preparation/registration for this reason-only change.** Retain
its original records. An old kit's metadata is not silently rewritten by
updating the source tree.

Use `HAO_SOURCE` from the X299 project that supplied the working image,
normally `$X299/build/intel-stage-source`. A separate checkout used only for
the graphics build is not automatically the checkout used by the image
stager. The original X299 assembly, target, patch set and locked inputs must
already be present there. Their HAO source pin remains unchanged.

The EFI reference must be the same currently working **Golden Gate ZBook
EFI** used in the previous preparation. It must contain `OC/config.plist`,
or supply the enclosing ESP root containing `EFI/OC/config.plist`. Retain
its matching `ocvalidate`; do not repeat EFI renames or configuration edits.
Use a new review path for this X299-origin derivative, leaving the earlier
custom ZBook preparation untouched:

```sh
BASE_ASSEMBLY="$HAO_SOURCE/pipeline/assemblies/x299-26B131-local.json"
EFI_REFERENCE="/absolute/path/to/working-Golden-Gate-EFI/EFI"
OCVALIDATE="/absolute/path/to/matching/ocvalidate"
ASSEMBLY_REVIEW="$REVIEW/zbook-x299-origin-review"

"$PY" -I -B "$ZBOOK_TOOLS/prepare_assembly.py" \
  --hao "$HAO_SOURCE" \
  --base-assembly "$BASE_ASSEMBLY" \
  --gpu-role "$COMPLETED/roles/kaby" \
  --efi "$EFI_REFERENCE" \
  --ocvalidate "$OCVALIDATE" \
  --out "$ASSEMBLY_REVIEW"
```

The output must be separate from all inputs. An identical existing
preparation is reused; a different existing result is preserved and needs a
new output path. This helper checks the
HAO pin, OS/donor builds, existing target/set files, exact role hash and
validator result. It records inherited target labels, an older target model
and the original EFI-generator type as **review notes**, without rejecting
preparation solely for those metadata differences. It does not generate a
target, alter the model or claim another board's recipe is portable.

Only `inputs.extensions` and the isolated image-repository path change in
the derivative. The result is `x299-uhd630-26B131.json`, with
`inputs.extensions = zbook_uhd630_extensions` and
`repo = store/images/x299-uhd630-26B131`. The original X299 assembly, target,
patch set and complete working ZBook EFI remain unchanged. X299 target/model
metadata is retained for this image-building path; it does not select an EFI
or SMBIOS for the physical ZBook. The output includes the derived JSON, locked role row,
`review.json` and a private hash-only `efi-inventory.json`. Keep the review
notes for the actual image/KC compatibility review; they are not an approval
requirement for preparing or registering the files.

## 3. Register or reuse the verified role and prepared assembly

The registration helper checks **all existing destinations before writing**.
An identical role, semantically identical row or assembly is reused without
rewriting it. Different content is preserved and reported as a conflict.
This supports repeating the step or continuing after a partially completed
registration, without deleting a previous artifact.

```sh
"$PY" -I -B "$ZBOOK_TOOLS/register_assembly.py" \
  --hao "$HAO_SOURCE" \
  --gpu-role "$COMPLETED/roles/kaby" \
  --review "$ASSEMBLY_REVIEW"
```

The command performs the actual HAO row check. Require its final `PASS` and
retain the printed assembly path:

```sh
DERIVED_ASSEMBLY="$HAO_SOURCE/pipeline/assemblies/x299-uhd630-26B131.json"
```

Optional `--dry-run` inspects registration without writing; it is not an
additional mandatory step. Reuse the already completed role when identical;
registration is not another GPU build.

The new assembly selects `inputs.extensions = zbook_uhd630_extensions`.
This is the **image assembly JSON**, distinct from the offline component
builder's input JSON. The new GPU input must be selected before the final
KDK merge and collection link, so its kernel members can enter the image.
The original `0f41bd68…` role hash is unchanged, and the row's
`# hash: without build.json` declaration remains part of its HAO hash scope.
Keep the staged role modes intact; its manifest declares installed modes.

Check the actual working EFI before and after the image build and transfer:

```sh
"$PY" -I -B "$ZBOOK_TOOLS/check_efi_unchanged.py" \
  --review "$ASSEMBLY_REVIEW" --efi "$EFI_REFERENCE"
```

Use the mounted **working EFI**, rather than a backup copy, for the later
transfer check. The checker only reads and reports differences in contents,
modes and symlink targets; it never restores or edits an EFI.

## 4. Stage and assemble using the original Intel Recovery workflow

The supplied history identifies the existing experimental.3 X299 workflow:
`golden-run --stage-kit --link-on-target --no-cryptex-cache`, followed by
image assembly in Intel Tahoe **`25G342` Recovery**. Continue that workflow
with the registered derivative above. The unchanged historical
`stage-and-boot.sh` hardcodes `x299-26B131-local.json`; running it unchanged
would select the old Extensions input. Select `DERIVED_ASSEMBLY` explicitly.

Before staging a **future image**, install/check the current source correction:

```sh
"$PY" -I -B "$ZBOOK_TOOLS/fix_kdk_gpu_order.py" --hao "$HAO_SOURCE" --apply
```

This changes only the pristine source script. It runs after the KDK merge,
restores the complete declared Kaby GPU bundles, finalizes the Intel compiler
and explicit LLVM provider, and checks them **before KernelCollections are
linked**. An identical hook is reused. The current X299 source patch already
includes it. Existing source roles, locks, Runtime and working EFI are retained.
This command does not change Mike's completed image or request a new build.

Use the existing dedicated **file-backed** kit/work media from that build
setup, as described in the [X299 Recovery image guide](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/BUILD.md#assemble-and-verify).
The following host command uses separate staging and record directories.
It retains the original staging script's kit-volume UUID check, against
`vm/intel-assembly-media/media.json`. Mount the matching virtual kit volume
before running it; no physical ZBook destination is selected:

```sh
(
  set -eu
  actual_kit_uuid=$(diskutil info -plist /Volumes/HAOX299KIT | \
    plutil -extract VolumeUUID raw -o - -)
  expected_kit_uuid=$("$PY" -I -B -c \
    'import json,sys; print(json.load(open(sys.argv[1]))["kit"]["uuid"])' \
    "$X299/vm/intel-assembly-media/media.json")
  test "$actual_kit_uuid" = "$expected_kit_uuid"

  "$PY" -I -B "$ZBOOK_TOOLS/fix_kdk_gpu_order.py" --hao "$HAO_SOURCE"

  "$PY" -B "$HAO_SOURCE/pipeline/golden-run" \
    "$DERIVED_ASSEMBLY" \
    --stage-kit --link-on-target --no-cryptex-cache \
    --work /Volumes/HAOX299KIT/zbook-uhd630-stage \
    --record "$REVIEW/zbook-x299-origin-stage-record"
  cmp "$HAO_SOURCE/pipeline/stages/golden-pristine.sh" \
    /Volumes/HAOX299KIT/zbook-uhd630-stage/share/assembly-source/golden-pristine.sh
)
```

After successful staging, detach the virtual media from the host and use the
same Recovery VM/frontend as before, with the kit read-only or snapshot-backed
and the work image writable. In that **Recovery guest**, use a new image
output directory:

```sh
(
  set -eu
  test "$(uname -m)" = x86_64
  test "$(sw_vers -buildVersion)" = 25G342
  test "$(id -u)" = 0
  test -d /Volumes/HAOX299WORK
  test ! -e /Volumes/HAOX299WORK/zbook-uhd630-assembly

  umask 077
  /bin/sh \
    /Volumes/HAOX299KIT/zbook-uhd630-stage/share/assembly-source/golden-assemble.sh \
    /Volumes/HAOX299KIT/zbook-uhd630-stage/share \
    /Volumes/HAOX299WORK/zbook-uhd630-assembly \
    --no-cryptex-cache
)
```

The existing Recovery ownership and security prerequisites remain those of
the original build. The output is the virtual work disk's
`zbook-uhd630-assembly/target.img`. These commands were reviewed against the
pinned source. **Mike has now completed this image build successfully;
keep that output and do not rerun this block for his completed candidate.**
The first physical boot of the earlier image has since been reported as
failed before Welcome; the later repaired desktop boot and remaining graphics
problems are recorded in the current qualification at the start of this guide.
A failed stage retains its records;
preserve them rather than reusing another assembly's kit or replacing the
completed GPU output.

**The running ZBook EFI remains unchanged.** The pipeline can generate and
bind an X299 EFI inside the candidate image; keep it as a build artifact.
Do not copy it over the working ZBook EFI or transfer a whole-disk image over
its ESP. The old Terminal-history disk numbers and partition-prefix checksum
refer to a historical transfer and are not commands or expected hashes for
this new image.

After the final KDK merge, inspect the installed Intel kernel programs,
bundle IDs, dependencies and the `0x9BC48086` KBL/CFL PCI bindings. Inspect
the actual BootKC/SystemKC and compare its required kernel repairs and
Commpage binding with the **unchanged working EFI**. That comparison remains
open at the final-image level. The supplied working Kernel/Booter exports
and recorded collection/helper hashes now support this review, including
identical `HaoExec`/`IntelCommpage` files. Retain the already generated binding
records and generated-image Kernel section as described below; hashes alone
do not replace the full patch comparison. Physical transfer follows only
a matching collection/EFI review and uses a separately identified test APFS
destination while preserving the working ESP. No disk-writer command, EFI
rebind or security-setting change is prescribed here.

### Mandatory GPU audit before transferring a fresh image

After shutting down the Recovery VM, run this on Tahoe. `WORK_IMAGE` must
identify the actual completed **file-backed** work disk from this build; the
standard X299-media path is shown below. This block mounts that work disk
read-only, audits its nested `target.img`, then detaches the work disk:

```sh
WORK_IMAGE="$X299/vm/intel-assembly-media/work.img"
GPU_IMAGE_REPORT="$ASSEMBLY_REVIEW/zbook-gpu-image-audit.json"

(
  set -eu
  test -f "$WORK_IMAGE"
  audit_mount=$(mktemp -d "$HOME/hao-zbook-gpu-ro.XXXXXX")
  cleanup() {
    /usr/bin/hdiutil detach "$audit_mount" >/dev/null 2>&1 || true
    /bin/rmdir "$audit_mount" 2>/dev/null || true
  }
  trap cleanup EXIT
  /usr/bin/hdiutil attach -readonly -nobrowse \
    -mountpoint "$audit_mount" "$WORK_IMAGE"
  sudo "$PY" -I -B "$ZBOOK_TOOLS/check_image_gpu.py" \
    --image "$audit_mount/zbook-uhd630-assembly/target.img" \
    --role "$COMPLETED/roles/kaby" --report "$GPU_IMAGE_REPORT"
)
```

Require `PASS`, 132 GPU entries, 13 verified Mach-O signatures, eight complete
code objects and `post-KDK compiler/LLVM variant`. The tool attaches only this
regular file read-only, checks the **selected boot snapshot**, records the
actual collection hashes and hashes the completed image. It never mounts or
writes EFI, changes snapshots, writes a physical disk or rebuilds anything.
The report must accompany the existing final EFI/KC binding review **before
any new transfer**. Later image changes require a new report for that image.

This is the equivalent of the pre-transfer image check already present in the
X299/Z790 routes. It replaces the former wait-until-after-boot inventory check
as the first mandatory GPU validation. The post-boot check below remains a
second confirmation. Mike's already transferred image is not rebuilt or
transferred again; use its separate repair continuation.

### What remains before the physical boot

The commands above end at the candidate **image build**. To reach the physical
ZBook desktop, the remaining sequence is:

1. Pass the GPU/compiler audit of the selected image snapshot above, then
   verify the new image's collections against the unchanged working ZBook EFI.
2. Transfer the reviewed **APFS partition only** to the separately identified
   test destination, preserving the working EFI partition and fallback.
3. Verify the written System/Data group, Preboot and boot snapshot, then
   select the new test system through the existing OpenCore.

The final write/transfer commands depend on the completed image and the
**current** source/destination partition identities. They are not yet qualified
by the supplied reports. The historical `disk9s2` / `disk0s4` assignments must
not be reused. For a future image, the sequence is corrected source, assembly, selected-snapshot
GPU audit and EFI/KC binding review, then transfer. Mike's completed image does
not require another assembly. A repaired desktop boot is now user-reported;
the remaining graphics qualification is described at the start of this guide.

### Collect the review files on Tahoe after the image build

Shut down the Recovery VM normally **before opening its work image on the
host**. Run the following commands in Tahoe, not inside the Recovery guest.

**For Mike's completed review, the working-EFI inventory, Kernel/Booter
exports and disk layouts have already been supplied. Skip their collection
blocks and run only [the read-only work-image/ZIP block below](#read-only-work-image-collection-and-zip).**
It needs no mounted working EFI, helper checkout, sudo, restaging or rebuild.
Keep the completed `target.img`, verified graphics outputs and functioning
ZBook EFI unchanged.

For an initial review that does not yet include those files, mount the
working Golden Gate EFI at `EFI_REFERENCE` and reuse the host variables
from sections 1–3. First compare it with the preparation's retained inventory:

```sh
"$PY" -I -B "$ZBOOK_TOOLS/check_efi_unchanged.py" \
  --review "$ASSEMBLY_REVIEW" \
  --efi "$EFI_REFERENCE"
```

Export the **Kernel** and **Booter** sections needed for the collection/EFI
binding review, preserving their patch data:

```sh
/usr/bin/plutil -extract Kernel xml1 \
  -o "$ASSEMBLY_REVIEW/working-efi-kernel.plist" \
  "$EFI_REFERENCE/OC/config.plist"

/usr/bin/plutil -extract Booter xml1 \
  -o "$ASSEMBLY_REVIEW/working-efi-booter.plist" \
  "$EFI_REFERENCE/OC/config.plist"
```

These commands read `config.plist` and write separate files under
`ASSEMBLY_REVIEW`; they do not edit the EFI. The exports omit the separate
`PlatformInfo` section containing the SMBIOS identity fields. They are still
private diagnostic files, not material to publish in a public issue.

#### Read-only work-image collection and ZIP

Collect the **already generated** image-EFI sections and original binder/AMFI
records from the preserved assembly work disk. Set `work_image` to the actual
preserved `work.img` identified as **Source** in the existing assembly audit. This is
the enclosing work disk, not its completed `target.img`.

**Keep the Recovery VM fully shut down.** The block expects the work image
to be detached, as at the end of Mike's audit. If it has since been attached
again, detach that attachment normally first. Do not start the VM or rebuild
anything to collect these files.

The block attaches the work disk **read-only** at a new temporary mount
point, creates a new report directory and ZIP on the Desktop, and attempts
to detach the read-only attachment on exit. Only newly created report files
are written. It never mounts or edits the working ZBook EFI, modifies the
source image or transfers anything to a physical test partition.

```sh
(
  set -eu

  work_image="/absolute/path/to/your-preserved/work.img"
  if ! test -f "$work_image"; then
    printf 'Work image not found: %s\nUse the actual preserved work.img path; do not rebuild.\n' "$work_image" >&2
    exit 1
  fi

  mount_root=$(mktemp -d "$HOME/hao-zbook-work-ro.XXXXXX")
  output=$(mktemp -d "$HOME/Desktop/KGP-ZBook-final-binding.XXXXXX")

  cleanup() {
    /usr/bin/hdiutil detach "$mount_root" >/dev/null 2>&1 || true
    /bin/rmdir "$mount_root" 2>/dev/null || true
  }
  trap cleanup EXIT

  /usr/bin/hdiutil attach -readonly -nobrowse \
    -mountpoint "$mount_root" "$work_image"

  assembly_root="$mount_root/zbook-uhd630-assembly"
  generated_config="$assembly_root/work/boot-efi/payload/EFI/OC/config.plist"
  post_records="$assembly_root/work/post/hao-opencore"

  /usr/bin/plutil -extract Kernel xml1 \
    -o "$output/generated-efi-kernel.plist" "$generated_config"
  /usr/bin/plutil -extract Booter xml1 \
    -o "$output/generated-efi-booter.plist" "$generated_config"

  /bin/cp "$post_records/kc-binder.json" "$output/"
  /bin/cp "$post_records/amfi-dyld.json" "$output/"
  if test -f "$post_records/kernel-repair-binding.json"; then
    /bin/cp "$post_records/kernel-repair-binding.json" "$output/"
  fi
  /bin/cp "$assembly_root/work/boot-efi/manifest.json" \
    "$output/generated-efi-manifest.json"

  (
    cd "$output"
    /usr/bin/shasum -a 256 \
      generated-efi-kernel.plist generated-efi-booter.plist \
      ./*.json > SHA256SUMS.txt
  )

  /usr/bin/ditto -c -k --keepParent "$output" "$output.zip"
  printf '\nBinding reports: %s\nZIP to send: %s.zip\n' "$output" "$output"
)
```

Send the ZIP printed on the final line **privately**. It contains the
image-generated Kernel and Booter sections, `kc-binder.json`, `amfi-dyld.json`,
the generated EFI manifest and SHA-256 checksums. `kernel-repair-binding.json`
is also included when present; `kc-binder.json` records the actual selected
binding mode in either case. Previous reports are preserved.

If a file is missing, retain the successful image and send the exact error;
**do not rebuild to regenerate it**. No Apple binaries or complete private
EFI are requested. **Stop after collecting the ZIP, before physical transfer
or boot.** The later RenderBox/Full-Sync deployment still follows the first
verified accelerated base-image boot.

For an initial review only, record the current disk and APFS layout for transfer planning:

```sh
diskutil list > "$ASSEMBLY_REVIEW/current-disk-layout.txt"

diskutil apfs list > "$ASSEMBLY_REVIEW/current-apfs-layout.txt"
```

These are read-only layout queries. A saved layout is a review record, not
a permanent disk assignment for a later write command.

Keep the following together for **private** review:

- `$ASSEMBLY_REVIEW` (`$REVIEW/zbook-x299-origin-review`), including
  `review.json`, `efi-inventory.json`, the derived assembly, exported
  `working-efi-kernel.plist` / `working-efi-booter.plist`, and the two layout
  text files.
- `$REVIEW/zbook-x299-origin-stage-record`, including its `assembly.json`
  and generated staging records.
- The complete image-build Terminal output and generated image/collection/
  binding reports, including the new Desktop `KGP-ZBook-final-binding.*.zip`.
  Save the original output if a command fails. If the original review package
  is already supplied, send only this new ZIP; do not repeat or resend it.

The image and Apple binaries are not needed for this first report review;
keep them locally. No complete private EFI upload is requested.

**Stop after the image build and collection of these reports, before any
physical transfer or boot.** The new collection's compatibility with the
unchanged working EFI and the actual transfer destination still need review.
Do not deploy the later RenderBox/Full-Sync overlay at this point; that stage
follows the first verified accelerated base-image boot.

### Before the first physical setup boot: language and drive isolation

Check the **EFI actually used to boot** for the known Language Chooser fix,
under Apple's GUID `7C436110-AB2A-4BBB-A880-FE41995C9F82`:

- `NVRAM/Add`: **no** `prev-lang:kbd` entry.
- `NVRAM/Delete`: `prev-lang:kbd` present **exactly once**.

The [original first-boot record](https://github.com/kgp-macPro/HAO-X299/blob/main/docs/FIRST-BOOT.md)
explains the observed language fix. This is a check of the existing working
ZBook configuration; this GPU continuation does not edit its EFI or reset
NVRAM. Mike's supplied working configuration is now reported to omit the
entry from **both** Add and Delete. This does not invalidate his completed
assembly and is not a reason to rebuild it or replace his working EFI.
Review any retained language value separately before first setup; do not
remove the documented X299 workaround to satisfy a missing JSON reason, and
do not substitute the generated X299 EFI for the working ZBook EFI.

**Before the first setup boot, disconnect all additional drives containing
FAT16, FAT32 or exFAT data volumes, and all additional Windows and Linux
drives.** Keep the Golden Gate test drive and the EFI partition actually
needed to boot it connected, including that required FAT EFI partition.
If a laptop drive cannot be physically disconnected, disable it temporarily
through an existing firmware option where available. Do not erase, repartition
or delete anything. Reconnect those additional drives after Setup Assistant
has completed and the desktop is working. This follows the documented X299
first-setup isolation result; it is not a claim that every such filesystem
causes a setup failure on every machine.

## 5. Verify the fresh accelerated installation

These commands are for a **fresh image produced by the corrected build**.
Mike's already transferred four-file repair has its own retained candidate
and verifier; continue using the repair PM's `repair.py verify` command for
that existing variant instead of requiring a new build record here. No
repeat GPU build, image build or working-EFI change is required for him.

After the reviewed new image boots, use paths accessible from the booted
Golden Gate system. The Tahoe host's `/Users/…` paths can have different
mount locations. Keep the source, built overlays and state accessible across
reboots.

```sh
REVIEW="/absolute/mounted/path/to/recovery-directory"
COMPLETED="$REVIEW/completed"
GFX="/absolute/mounted/path/to/current-HAO-Graphics-Stacks"
ZBOOK_TOOLS="$GFX/tools/zbook"
HAO_SOURCE="/absolute/mounted/path/to/pinned-hao-patcher"
PY=/usr/local/lib/hao/python/bin/python3.12

sw_vers -buildVersion
"$PY" -I -B "$ZBOOK_TOOLS/check_installed_gpu.py" \
  --role "$COMPLETED/roles/kaby" --system / --require-compiler-fix
kmutil showloaded --list-only > "$REVIEW/zbook-loaded-kexts.txt"
system_profiler SPDisplaysDataType > "$REVIEW/zbook-displays.txt"
```

`PY` must identify a working Python 3.12+ on Golden Gate. Require `26B131`,
matching installed GPU bytes/modes/links and strict signatures, the explicit
compiler/LLVM variant (checked against the unchanged original role), the
active KBL accelerator/CFL framebuffer and the intended Intel device.
Repeat the existing Metal render and compute readbacks on the internal
panel. The file checker is read-only and does not establish which kernel
collection is active; a successful physical display/readback is separate.

For the first comparison, leave the two additional optional QuartzCore
corrections unapplied. If they were included in the original recipe, record
their paths/hashes for recipe review rather than silently calling the
baseline unmodified. Keep the previous working installation as a fallback.

## 6. Install corrected scoped RenderBox and final Full-Sync together

For a fresh base without the standalone scoped framework, select the final
**five-file first-install overlay**. First-install refers to this framework,
not to reinstalling the OS. The four-file base scoped overlay is an offline
intermediate and the final four-file update is for an already matching
installed base. Do not install an earlier scoped/ring-only overlay on top
of the final output.

```sh
OVERLAY="$COMPLETED/full-sync/first-install-overlay"
FRAMEWORK=/System/Library/PrivateFrameworks/RenderBox.framework
SNAPSHOT="$GFX/tools/snapshots/snapshot.py"
STATE="$HOME/zbook-full-sync-native-state-1"

"$PY" -I -B "$GFX/tools/check_metal_sync_upgrade.py" \
  --record "$COMPLETED/full-sync/source-record.json" \
  --container "$COMPLETED/full-sync/complete-framework/System/Library/PrivateFrameworks/RenderBox.framework" \
  --which output
diskutil info /
diskutil apfs listSnapshots /
```

Select the successfully booted and verified GPU baseline on this installation
as the fixed fallback. Record its **actual Snapshot UUID** and XID, not the
UUID-shaped suffix in its `com.apple.bless.…` name. Do not use another
machine's numbers. Keep the real backup and maintenance/recovery boot.

Replace the placeholders before running the first check. `STATE` must be new:

```sh
FALLBACK_UUID="REPLACE_WITH_YOUR_ACTUAL_STABLE_SNAPSHOT_UUID"
FALLBACK_XID=REPLACE_WITH_YOUR_STABLE_XID

sudo "$PY" -I -B "$SNAPSHOT" --check \
  --hao "$HAO_SOURCE" --overlay "$OVERLAY" --state "$STATE" \
  --fallback-uuid "$FALLBACK_UUID" --fallback-xid "$FALLBACK_XID" \
  --expected-build 26B131 \
  --preserve-dir System/Library/Frameworks/OpenCL.framework \
  --preserve-dir System/Library/Frameworks/OpenGL.framework \
  --preserve-dir System/Library/Frameworks/QuartzCore.framework \
  --preserve-dir System/Library/LaunchAgents \
  --preserve-dir usr/lib/windowserver_filter.dylib \
  --preserve-dir System/Library/LaunchDaemons/com.apple.WindowServer.plist
```

If the selected stable baseline came from an earlier native deployment,
retain its state and add `--inherit-state /absolute/path/to/previous-state`
**at this first check**. Its recorded candidate must be the new fallback.
The [native guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/SNAPSHOT-ROLLBACK.md)
explains inheritance. Do not activate a second queue engine if an older
separate WindowServer hook exists; first review its existing configuration.

For a repeat check of the **same recorded transaction**, omit the initial
setup arguments and retain the same state:

```sh
sudo "$PY" -I -B "$SNAPSHOT" --check --state "$STATE"
```

Do not delete the state or repeat the initial setup block to recheck it.
Another overlay/fallback combination is a new transaction with a new state.

The plan must account for exactly these five paths under
`System/Library/PrivateFrameworks/RenderBox.framework/` as writes, attribute
updates or already current:

```text
Versions/A/RenderBox
Versions/A/rbfix.dylib
Versions/A/libHAORingSync.dylib
Versions/A/Resources/default.metallib
Versions/A/_CodeSignature/CodeResources
```

The helper protects the recorded GPU/KC scope; this userspace overlay cannot
install a kext, replace a collection or deploy EFI. Existing HAO prerequisites
must already permit the operation. A failed baseline, identity, signature or
scope check is investigated rather than bypassed.

After the check succeeds:

```sh
sudo "$PY" -I -B "$SNAPSHOT" --deploy --state "$STATE"
diskutil apfs listSnapshots /
```

Retain the reported candidate UUID/XID, fixed fallback and transaction state.
Require successful candidate verification and backing-volume restoration.
Save open work and finish all assistant/tool activity before restarting
normally. The helper does not reboot automatically.

## 7. Verify after reboot and test the actual Intel GPU

Re-establish the path variables from sections 5–6, including the same state
directory. Do not repeat its initial setup or create a new state for this
verification:

```sh
"$PY" -I -B "$SNAPSHOT" --verify --state "$STATE"
"$PY" -I -B "$GFX/tools/check_metal_sync_upgrade.py" \
  --record "$COMPLETED/full-sync/source-record.json" \
  --container "$FRAMEWORK" --which output
/usr/bin/codesign --verify --deep --strict --verbose=2 "$FRAMEWORK"
/usr/bin/log show --last 20m --style compact \
  --predicate 'process == "WindowServer" AND eventMessage CONTAINS "hao-v20-metal"'
```

Require exact final framework inventory/signatures and Intel synchronization
activation. With Reduce Transparency and Increase Contrast both off, test
Spotlight, Apps, Control Center, Finder, Dock, widgets, live Clock/Calendar
icons and System Settings. Record working behavior as well as artifacts.
Repeat render/compute readbacks, restart, sleep/wake and sustained use;
test the internal panel and external connectors separately. Keep this
snapshot's uptime/result distinct from any earlier installation.

For optional read-only capability probes, compile on the Intel build host
while its SDK is available, retain the output and run on the target Intel GPU:

```sh
BUILD_PY=python3.14
TOOLCHAIN="$COMPLETED/toolchain.json"
SDK="$("$BUILD_PY" -I -B -c \
  'import json,sys; print(json.load(open(sys.argv[1]))["sdk"])' "$TOOLCHAIN")"
PROBE_DEVELOPER="$("$BUILD_PY" -I -B -c \
  'import json,sys; print(json.load(open(sys.argv[1]))["developer_dir"])' "$TOOLCHAIN")"
DEVELOPER_DIR="$PROBE_DEVELOPER" \
  "$BUILD_PY" -I -B "$GFX/tools/stage_intel_renderbox_probes.py" \
  --sdk "$SDK" --output "$REVIEW/intel-probes-1"
```

This reuses the successful build's SDK/Xcode selection for that process only.
Build the probes once and reuse their binaries for repeat measurements.

On the ZBook, the compute probe with no argument lists device names and
prints usage; that listing invocation intentionally exits with a usage code.
Use the exact Intel Metal name it reports:

```sh
"$REVIEW/intel-probes-1/intel-metal-compute-probe"
```

```sh
METAL_DEVICE="REPLACE_WITH_THE_EXACT_INTEL_METAL_DEVICE_NAME"
"$REVIEW/intel-probes-1/intel-metal-compute-probe" "$METAL_DEVICE"
"$REVIEW/intel-probes-1/intel-renderbox-probe" "$METAL_DEVICE"
```

Retain capability/readback failures as well as passes; compiling a probe
on the Radeon VII host is not an Intel GPU result.

## 8. Roll back to the fixed baseline

For a regression, select the original stable snapshot with the retained state:

```sh
sudo "$PY" -I -B "$SNAPSHOT" --rollback --state "$STATE"
diskutil apfs listSnapshots /
```

Require selection of the recorded original fallback UUID/XID. Finish ongoing
assistant/tool work and restart normally. Then re-establish the path variables:

```sh
"$PY" -I -B "$SNAPSHOT" --verify --which fallback --state "$STATE"
```

This selects the existing stable snapshot. It does not create a replacement,
restore EFI or change Data settings. Keep the state, overlays and build
records available; use the native `--check`/`--deploy`/`--verify`/`--rollback`
workflow throughout this trial.

## Sources, validation and reporting

The original configuration and workflow reconstruction have now been reviewed;
no repeat configuration request or GPU rebuild is needed for this continuation.
Retain the new staging/preparation records, final image/collection records and,
after the physical trial, installed GPU/framework checks, loaded-kext/display/
readback results, native receipts, snapshot identities and observed UI behavior.
No generated Apple files, personal EFI identities or private diagnostics are
published by these helpers.

[Public helper validation](../evidence/zbook-public-handoff-validation.json)
records controlled offline fixtures. The
[tester completion/configuration review](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/zbook-tahoe-host-completion-20261227.json)
confirms the reported Tahoe-host build separately from the still-open new
image, collection/EFI compatibility and physical ZBook trial. Both repositories
carry identical helper and guide copies. The [earlier continuation audit](../evidence/zbook-assembly-continuation-audit.json)
retains its historical metadata/reuse checks; it is not a new hardware result.
The native snapshot helper and existing GPU/RenderBox/reference-lock files
remain unchanged.

Credits: [mnfesq](https://www.insanelymac.com/forum/profile/270804-mnfesq/)
for the ZBook reports and reproducibility diagnosis; lythka and HAO
contributors for the assembly/runtime foundation; NullMoth/Liberator for
the RenderBox source foundation; proshkin2019 for the v20 synchronization
mechanisms; KGP and Codex for the HAO adaptations, diagnostics and public
handoff. Upstream license terms and source pins are detailed in the
[graphics credits](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/CREDITS.md).
