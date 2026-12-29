# ZBook UHD 630 handoff helpers

Use the [complete ZBook guide](../../docs/ZBOOK-UHD630-BUILD.md).
The same scripts and guide are mirrored in HAO-X299 and HAO Graphics Stacks.

After the candidate image build, use the guide's
[private review-file collection](../../docs/ZBOOK-UHD630-BUILD.md#collect-the-review-files-on-tahoe-after-the-image-build)
for the read-only EFI inventory check, Kernel/Booter exports and disk/APFS
layout records. Stop before physical transfer or boot; the exports do not
modify the working EFI.

- `fix_kdk_gpu_order.py` installs/checks the self-contained post-KDK/pre-KC
  source hook for future images. `finalize_kaby_gpu.py` restores only declared
  Kaby GPU roots and finalizes the Intel compiler/LLVM variant. Other roles
  are skipped. The source role, Runtime, image and EFI are not edited by the
  source installer; the hook runs inside the normal disposable image build.
- `check_image_gpu.py` reads the selected snapshot in a regular file image,
  compares the complete GPU inventory and corrected compiler bytes/signatures,
  and records image/KC hashes **before physical transfer or first boot**.
  It performs no EFI write, collection rebuild or snapshot selection.
- `fix_language_reason.py` adds the missing `prev-lang:kbd` Delete reason to
  an earlier X299 source JSON ledger before a future staging run. Default
  mode is read-only; `--apply` changes only that reason. It never edits an EFI
  or config.plist. A completed image requires no rebuild for this correction.
- `prepare_assembly.py` reads the pinned HAO source, exact Kaby extensions
  role, the actual original X299 assembly/target/set, working ZBook EFI reference and matching
  `ocvalidate`. It emits a new review directory only. It refuses overlapping
  outputs, reuses an identical preparation and records the whole EFI inventory
  before/after. Inherited target names, the existing generator and historical SMBIOS differences are review
  notes, not automatic preparation failures. The original recipe is retained.
  It does not register a role, build an image/KC or modify EFI.
- `register_assembly.py` checks the complete registration first, adds missing
  role/row/assembly entries and reuses identical existing entries without
  rewriting them. Different content is preserved and reported. The actual
  HAO row hash is checked, and no image, disk or EFI is written.
- `check_efi_unchanged.py` compares the actual EFI contents, modes and links
  with the preparation's retained inventory. It is read-only and can be run
  again after image assembly or an ESP-preserving transfer.
- `check_installed_gpu.py` reads a `26B131` System root and compares the
  selected GPU extensions with the exact installed-mode role manifest and
  strict signatures, including the separately recorded compiler/LLVM variant.
  Fresh images use `--require-compiler-fix`. It changes no file and makes no loaded-KC/GPU claim.

Preparation and the installed checker originate in the earlier private
handoff. Registration/reuse and the EFI comparison are public continuation
tools. Existing role/manifest reference hashes are unchanged. Use the current
public versions; no private ZIP or repeated GPU build is needed. Mike's
Tahoe `25G5511c` completion report now confirms all four stages, including
final Full-Sync. Review of his supplied configurations/history identifies the
working image's X299 experimental.3 origin. Use that original X299 assembly,
not the unused custom target with unsupported `efi_build.base = provided`.
The [completion/configuration record](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/evidence/zbook-tahoe-host-completion-20261227.json)
separates the offline graphics result from physical ZBook testing. Mike's
December 28 X299-origin image assembly has now completed with rc=0; keep
that image. The first transfer completed but boot failed before Welcome. The current
fresh-build procedure corrects post-KDK ordering and compiler/LLVM before KCs
and requires the completed-image audit before transfer. Mike's already
transferred image uses its separate narrow repair, without rebuilding or EFI
changes. A successful repaired ZBook hardware boot remains open. The collection block now includes the already generated image-EFI
sections and original binder/AMFI records, without rebuilding anything. Keep the existing EFI unchanged and
follow the guide's language-policy and drive-isolation notes before first setup.

The [current continuation audit](../../evidence/zbook-assembly-continuation-audit.json)
records reuse, metadata notes, conflict protection and EFI checks. The
[earlier validation](../../evidence/zbook-public-handoff-validation.json)
retains the historical stricter preparation tests for its original source
version. No Apple binaries or private EFI are included here.

The [KDK/compiler order and X299/Z790 comparison](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/GPU-ASSEMBLY-ORDER.md)
explains the normal prevention path and its local validation boundaries.
Run `python3 -I -B tools/zbook/test_build_order.py` for the portable source,
compiler-header and image-discovery regression checks.
