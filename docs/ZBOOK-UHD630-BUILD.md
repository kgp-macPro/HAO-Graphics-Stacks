# HP ZBook Fury 17 G7: GPU role, scoped RenderBox and final Full-Sync

This is the public continuation of mnfesq's Kaby/UHD 630 build handoff.
It targets Golden Gate `26B131`, the verified Tahoe `25G342` donor/KDK and
HAO Patcher `b3367205d7244fb4289a186cb487fea3f3a40235` on an Intel build host.
The reported machine is an i9-10885H ZBook with effective Intel PCI ID
`8086:9bc4`, platform ID `0x3EA50009`, an FHD internal panel and a Quadro
RTX 3000. The Quadro is not part of this Intel graphics package.

**Retain the complete working ZBook EFI unchanged**, including its current
SMBIOS, device properties, platform ID and existing Quadro handling. The
reported current SMBIOS is `iMac20,2`; the earlier installation used
`MacBookPro16,4`. Preparation records this historical model difference and
retains both the original target and working EFI. It is not a reason to
change the EFI or block preparation of the GPU-only derivative.

**Current status:** the 18-path signature-reservation variant was reproduced
exactly and recovered locally to the original GPU/scoped RenderBox hashes.
Fresh and resumed Kaby role/final Full-Sync builds passed. The tester's
`7851ead` retry selected the exact compiler/SDK/allocator but retained the
original 18 signing differences. The explicit **8-byte allocation fix** and
[one-command recovery/completion](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/INTEL-BUILD-REPRODUCIBILITY.md#finish-the-preserved-kaby-build-in-one-command)
now cover recovery through final Full-Sync; the actual Tahoe-host rerun is
still open. Actual ZBook assembly/
target/patch-set review, image/KC integration and physical testing remain pending.
The original ZBook recipe files and image/transfer commands have not been
supplied. No image-build, disk-writer or EFI-deployment command is inferred
from the X299 or Z790 recipe.

## 1. Complete or recover the offline graphics build

Follow the [Intel build recovery guide](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/docs/INTEL-BUILD-REPRODUCIBILITY.md#finish-the-preserved-kaby-build-in-one-command).
Its completion helper creates a separate corrected candidate and resumes
stages 06–09 without extracting the donor again. Keep its original
inputs, reports, generated overlays and transaction records locally.

The following paths refer to that successful build. Replace the examples
with the actual paths printed by the recovery procedure:

```sh
PY=python3.14
REVIEW="/absolute/path/to/zbook-signature-recovery-directory"
COMPLETED="$REVIEW/completed"
HAO_SOURCE="/absolute/path/to/hao-patcher-at-b3367205"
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

## 2. Prepare a derivative of the original ZBook assembly

Supply the original ZBook assembly and its existing target and patch set in
the pinned HAO checkout. The EFI reference can be a retained copy; it must
contain `OC/config.plist`, or supply the enclosing ESP root containing
`EFI/OC/config.plist`. Use `ocvalidate` matching that working OpenCore. Use
the current public helpers for this stage; the completed GPU build does not
need repeating when the helper checkout is updated.

```sh
BASE_ASSEMBLY="/absolute/path/to/original-ZBook-assembly.json"
EFI_REFERENCE="/absolute/path/to/working-EFI/EFI"
OCVALIDATE="/absolute/path/to/matching/ocvalidate"
ASSEMBLY_REVIEW="$REVIEW/zbook-assembly-review"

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
the derivative. The original assembly, target, patch set and complete working
EFI remain unchanged. The output includes the derived JSON, locked role row,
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
retain the printed assembly path. Optional `--dry-run` inspects registration
without writing; it is not an additional mandatory step.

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

## 4. Board-specific image assembly and transfer

The private original image-build/transfer commands have not been supplied,
so an exact replacement command cannot be inferred. **Preparation and role
registration above can proceed without waiting for that information.** To
review the actual image entry point, retain/provide the original assembly,
its target/set, the derived `review.json` and the previously used image-build
and transfer commands. No complete private EFI or Apple binaries are needed.

Select the printed derived assembly using that existing ZBook workflow and
a dedicated test installation. The
[Z790 build](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/ports/z790-navi21/BUILD.md)
is a workflow reference; its board-bound builder and ADATA writer are not
ZBook commands.

**The running EFI remains external to this graphics change.** An upstream
image recipe may generate an EFI copy, replace OpenCore binaries or bind
its new BootKC; none of those generated EFI files should replace Mike's
working EFI. A whole-disk image transfer that overwrites its ESP would
violate this route. Review a System/APFS-only transfer that preserves the
working ESP, then run `check_efi_unchanged.py` against that ESP again.

After the final KDK merge, inspect the installed Intel kernel programs,
bundle IDs, dependencies and the `0x9BC48086` KBL/CFL PCI bindings. Link and
inspect the actual BootKC/SystemKC and check compatibility with the
**unchanged existing EFI**, including its image-bound repairs/Commpage
configuration. If compatibility is not established, retain the EFI and
report the exact failure before proceeding. No EFI rebind or security-setting
change is prescribed by this guide.

For fresh Setup Assistant, temporarily isolate other Windows/Linux drives
and extra FAT16/FAT32/exFAT data volumes where possible. Keep the Golden Gate
target and its FAT EFI partition available. This ZBook route does not edit
the working EFI's language/NVRAM configuration.

## 5. Verify the fresh accelerated installation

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
  --role "$COMPLETED/roles/kaby" --system /
kmutil showloaded --list-only > "$REVIEW/zbook-loaded-kexts.txt"
system_profiler SPDisplaysDataType > "$REVIEW/zbook-displays.txt"
```

`PY` must identify a working Python 3.12+ on Golden Gate. Require `26B131`,
matching installed GPU bytes/modes/links and strict bundle signatures, the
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

Send the preparation review and original recipe files before the board/image
stage. After the trial, retain the actual installed GPU and framework checks,
loaded-kext/display/readback results, native receipts and snapshot identities,
activation log and observed UI behavior. No generated Apple files, personal
EFI identities or private diagnostics are published by these helpers.

[Public helper validation](../evidence/zbook-public-handoff-validation.json)
distinguishes controlled offline fixtures from Mike's pending real recipe,
Tahoe-host rerun, BootKC/image work and physical ZBook test. Both repositories
carry identical helper and guide copies. The [continuation audit](../evidence/zbook-assembly-continuation-audit.json)
records metadata-note handling, registration reuse and read-only EFI checks. The native snapshot helper and
existing GPU/RenderBox/reference-lock files remain unchanged.

Credits: [mnfesq](https://www.insanelymac.com/forum/profile/270804-mnfesq/)
for the ZBook reports and reproducibility diagnosis; lythka and HAO
contributors for the assembly/runtime foundation; NullMoth/Liberator for
the RenderBox source foundation; proshkin2019 for the v20 synchronization
mechanisms; KGP and Codex for the HAO adaptations, diagnostics and public
handoff. Upstream license terms and source pins are detailed in the
[graphics credits](https://github.com/kgp-macPro/HAO-Graphics-Stacks/blob/main/CREDITS.md).
