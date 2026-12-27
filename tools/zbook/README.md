# ZBook UHD 630 handoff helpers

Use the [complete ZBook guide](../../docs/ZBOOK-UHD630-BUILD.md).
The same scripts and guide are mirrored in HAO-X299 and HAO Graphics Stacks.

- `prepare_assembly.py` reads the pinned HAO source, exact Kaby extensions
  role, original ZBook assembly/target/set, working EFI reference and matching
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
  strict signatures. It changes no file and makes no loaded-KC/GPU claim.

Preparation and the installed checker originate in the earlier private
handoff. Registration/reuse and the EFI comparison are public continuation
tools. Existing role/manifest reference hashes are unchanged. Use the current
public versions; no private ZIP or repeated GPU build is needed. Mike's actual
recipe files and working EFI have not been supplied for a real board/BootKC review.

The [current continuation audit](../../evidence/zbook-assembly-continuation-audit.json)
records reuse, metadata notes, conflict protection and EFI checks. The
[earlier validation](../../evidence/zbook-public-handoff-validation.json)
retains the historical stricter preparation tests for its original source
version. No Apple binaries or private EFI are included here.
