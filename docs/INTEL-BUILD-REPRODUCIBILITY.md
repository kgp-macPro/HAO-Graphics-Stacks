# Intel build reproducibility and recovery

**Scope of the completion records:** these are offline build/signing results.
For Mike's later repaired desktop boot and the still unresolved UHD 630
sampling/artifact investigation, use the [current ZBook status](ZBOOK-UHD630-BUILD.md).
Other existing Intel installations begin with the
[existing-HAO guide](INTEL-EXISTING-HAO.md); the ZBook's recovery variant is not
a generic Broadwell or cross-generation repair.

This procedure prepares **offline files only** on an Intel host. It does not
change the running System, EFI, BootKC, security settings or snapshot selection.
The existing GPU, role and RenderBox reference hashes remain unchanged.
The reported ZBook/UHD 630 signing variant has now been **exactly reproduced
and recovered locally**, including the scoped RenderBox. The tester's
`25G5511c` retry with `7851ead` selected the exact compiler, SDK and allocator
but retained all 18 original signing differences. The fix is an explicit
nonzero **8-byte CMS allocation estimate**, also used by the role merge and
Full-Sync stages. Recovery and continuation reproduce the original hashes
locally under a controlled older signing default. **Mike has now confirmed
success on his Tahoe `25G5511c` host:** his completion report records all four
stages passing, with the final Extensions-role and both Full-Sync manifest
hashes matching the unchanged references. The
[reviewed completion record](../evidence/zbook-tahoe-host-completion-20261227.json)
is tester-supplied offline evidence. The new image, final working-EFI/KC
compatibility and physical ZBook GPU/full-sync test remain **open**; this is
not a ZBook boot result.

The [explicit-allocation evidence](../evidence/intel-signing-explicit-8-26b131.json)
records the unchanged tester output, exact local recovery, resumed and fresh
builds, single-command completion, negative checks and Radeon VII regression.

After the GPU/role/final Full-Sync hashes pass, use the
[public ZBook continuation](ZBOOK-UHD630-BUILD.md). Both HAO repositories
now include the preparation and installed-GPU checker sources, so no private
ZIP is required. The guide registers a new GPU-role input while retaining
the working EFI and uses the reviewed original X299 assembly as the image
baseline. The unused custom ZBook target's `provided` EFI base is unsupported.
The guide gives the existing Intel Recovery staging/image commands, first-boot
language/drive-isolation notes and the later five-file scoped RenderBox/Full-Sync
native snapshot sequence. Image/EFI binding and physical testing remain open.

## Explicit Xcode, SDK and staging modes

Both the six-family [controller](../tools/rebuild_intel_families.py) and the
focused [Kaby/Coffee/Comet builder](../tools/build_kaby_full_sync.py) require
an explicit `clang` path in their input JSON. They check Apple clang
`21.0.0 (clang-2100.1.1.101)` and SDK `26.5`, select its Xcode through a
child-process `DEVELOPER_DIR`, and write `toolchain.json` with the actual
compiler/SDK paths, hashes and host build. They do **not** run
`xcode-select --switch`. Both scoped RenderBox stages and the final full-sync
stage use this selected Xcode. Build subprocesses use umask `0022`.
The selected Xcode's `codesign_allocate` is passed to build subprocesses;
its hash and the host `/usr/bin/codesign` hash are recorded. The Intel signing
stages, the Intel shared-bundle role merge and final synchronization signing
explicitly use `--signature-size 8` with `--sign -`. Unlike zero, this is a
nonzero allocation estimate rather than relying on a host default. The
eight-byte estimate is not the size of the complete signature: CodeDirectory,
requirements, resource seals and strict verification remain in place. The
previous `--signature-size 0` instructions were insufficient on the tester's
Tahoe host and are superseded by this correction.

The all-family controller additionally needs PSP/OCLP and the Metal tool
environment in the [family input guide](INTEL-FAMILY-BUILD.md). The Kaby-only
route can reuse the previously built, checksum-verified 11-library artifact.
A newer Tahoe host does not change the pinned `25G342` donor or matching KDK.

The stock HAO role's **3,699 regular payload files are staged as `0600`**.
Its unchanged manifest declares their eventual installed modes, usually
`0644` or `0755`. These are different properties. The complete stock HAO hash
excluding `build.json` is:

```text
7fa5a0773fc460dafa50a4720cd2670c19a9691e883b3d84427f186db99df786
```

The final GPU candidate has mixed modes. Never apply `chmod -R 600` to it
or to an installed System. A correct signature alone does not establish an
exact reference match. Nor does an internally consistent manifest.

## Finish the preserved Kaby build in one command

For Mike's already verified stock role and exactly known original candidate,
use the [completion helper](../tools/finish_kaby_recovery.py) from a current
checkout. It creates a new input-JSON copy with the current `gfx` path, checks
the stock role, recovers the original candidate, checks all 151 reference
entries and runs the existing role/final Full-Sync builder through stage 09.
It does not re-extract the donor. No private attachment is needed.

```sh
PY=python3.14
GFX=/absolute/path/to/current/HAO-Graphics-Stacks
INPUTS=/absolute/path/to/your/existing/kaby-inputs.json
CANDIDATE=/absolute/path/to/preserved-build/candidates/kaby
OUT="$HOME/zbook-kaby-completed-8byte"

"$PY" -I -B "$GFX/tools/finish_kaby_recovery.py" \
  --inputs "$INPUTS" --candidate "$CANDIDATE" --out "$OUT"
```

`OUT` must be new. The helper does not change the original JSON/candidate,
global Xcode selection, EFI, installed System or boot state. After `PASS`,
the finished role is `$OUT/completed/roles/kaby` and the final five-file
overlay is `$OUT/completed/full-sync/first-install-overlay`. The original
reference hashes below still apply. Use `$OUT` as `REVIEW` and
`$OUT/completed` as `COMPLETED` in the [ZBook continuation](ZBOOK-UHD630-BUILD.md).

If an unexpected error occurs, keep `finish-result.json`, the top-level
comparison/recovery JSON files, `logs/` and `completed/logs/` where present.
These are diagnostics; do not send the whole directory containing Apple
payloads. For another attempt use a new `OUT` directory.

## Check or correct a stock role

Run from this repository. Set the paths to existing local inputs. Reports
and corrected outputs must be new and outside the input directory. No sudo
is needed.

If the bundled Python is not installed on the Tahoe host, set `PY=python3.14`
or another local Python 3.12+ executable. If a preflight guard stops before
writing a report, keep its exact error output and do not continue that stage.

```sh
PY=/usr/local/lib/hao/python/bin/python3.12
HAO_SOURCE=/path/to/hao-patcher-at-b3367205
STOCK_ROLE=/path/to/25G342-assembly-inputs/extensions
REVIEW="$(mktemp -d "$HOME/hao-intel-review.XXXXXX")"
printf 'Review directory: %s\n' "$REVIEW"

"$PY" -I -B tools/reconcile_stock_extensions.py \
  --stock-role "$STOCK_ROLE" --hao "$HAO_SOURCE" \
  --report "$REVIEW/stock-comparison.json"
```

Exit `1` means a mismatch was found; inspect the report. Only when
`Mode-only reconciliation allowed: yes` is printed, create a **separate copy**:

```sh
"$PY" -I -B tools/reconcile_stock_extensions.py \
  --stock-role "$STOCK_ROLE" --hao "$HAO_SOURCE" \
  --out "$REVIEW/stock-corrected" \
  --report "$REVIEW/stock-reconciliation.json"
```

It accepts the pinned stock manifest, exact payload bytes and links, and
unchanged directory/auxiliary modes. It changes only regular payload modes
in the new copy, calls the existing `verify_stock()` and requires the exact
HAO hash above. It leaves the source role and installation manifest unchanged.
Use the corrected path as `stock_role` in a **copy** of your input JSON.
If the role already matches, keep using it without normalization.

## Diagnose the Kaby GPU and scoped RenderBox candidate

```sh
CANDIDATE=/path/to/existing-build/candidates/kaby

"$PY" -I -B tools/reconcile_kaby_staging.py \
  --candidate "$CANDIDATE" --report "$REVIEW/kaby-comparison.json"
```

This reads the actual payload and both generated manifests and compares
them per path against the published [GPU manifest](../tools/intel-reference/kaby-gpu-manifest.json)
and [base scoped RenderBox manifest](../tools/intel-reference/kaby-scoped-renderbox-manifest.json).
The JSON report distinguishes modes, file contents, links and other metadata.
The helper checks the reference JSON hashes before using them.

If any RenderBox or other content differs, **stop the mode-correction stage**. Keep the
original manifests and send the report, `candidates/kaby/manifest.json`,
`candidates/kaby/renderbox-overlay/manifest.json` and
`components/kaby-renderbox-helper/manifest.json`. Include `sw_vers`,
`xcode-select -p`, `xcrun --find clang`, `xcrun clang --version`, and the
configured clang/SDK paths. No Apple binary or private EFI is needed.
Do not overwrite your generated manifests or accept new reference hashes.
The exactly reproduced signature-reservation variant described below has its
own guarded recovery route. Other content differences still require diagnosis.

If it prints `Mode-only reconciliation allowed: yes`, a new corrected copy
can be made:

```sh
"$PY" -I -B tools/reconcile_kaby_staging.py \
  --candidate "$CANDIDATE" --hao "$HAO_SOURCE" \
  --out "$REVIEW/corrected/kaby" \
  --report "$REVIEW/kaby-reconciliation.json"
```

It accepts exact published file contents only, preserves code-signing
extended attributes with native `ditto`, corrects only reference modes,
recomputes the actual HAO row and verifies all 16 Mach-O files and nine
complete code containers. It does not re-sign a different binary. The
original candidate remains unchanged. This per-file correction is currently
implemented for **Kaby/Coffee/Comet**, not unprovided reference inventories
of other families.

## Recover the reproduced signature-reservation variant

The supplied ZBook comparison contained 18 content differences and no mode
differences. An offline build using the original scripts with an explicit
18,000-byte CMS reservation reproduced **all 151 inventory entries and both
original manifests exactly**, including all reported differing hashes.
This establishes the signing-allocation cause for that exact output, rather
than inferring it from file sizes alone. Apple's published
[signer implementation](https://github.com/apple-oss-distributions/Security/blob/main/OSX/libsecurity_codesigning/lib/CodeSigner.cpp)
contains the 18,000-byte default; its
[Mach-O signing path](https://github.com/apple-oss-distributions/Security/blob/main/OSX/libsecurity_codesigning/lib/signer.cpp)
uses that value in the allocation estimate.

The known source inventory is
`b513fd0c01aae178e873edd0ea31a7ad6989741f8b09f49d87418af130cd6f25`;
its base RenderBox manifest is
`2d7ffd11a0868112cb3591835841c994e878cabc30df461b5576e97b4d3bf4f0`.
These are **diagnostic input identities**, not new accepted build references.
The shader resource already matches. Do not edit or truncate signature bytes.

Update this checkout normally, preserving any local changes, then use the
same `PY`, `CANDIDATE`, `HAO_SOURCE` and new `REVIEW` directory defined above.
Set `INPUTS` to the existing Kaby input JSON used for your original build;
its `clang` and `sdk` fields select the same checked Xcode 26.5 toolchain:

```sh
INPUTS=/path/to/your/existing/kaby-inputs.json
"$PY" -I -B tools/reconcile_kaby_signatures.py \
  --candidate "$CANDIDATE" --inputs "$INPUTS" \
  --report "$REVIEW/signature-preflight.json"
```

Continue only if this reports `PASS: known signature-reservation variant`.
The recovery tool accepts only that exactly reproduced input, its consistent
manifests, expected modes/links and original four-file overlay. Create a new
offline copy; no sudo is needed:

```sh
"$PY" -I -B tools/reconcile_kaby_signatures.py \
  --candidate "$CANDIDATE" --inputs "$INPUTS" --hao "$HAO_SOURCE" \
  --out "$REVIEW/signature-corrected/kaby" \
  --report "$REVIEW/signature-recovery.json"
```

Run the next comparison only after recovery reports `PASS` and creates the
corrected candidate:

```sh
"$PY" -I -B tools/reconcile_kaby_staging.py \
  --candidate "$REVIEW/signature-corrected/kaby" \
  --report "$REVIEW/corrected-comparison.json"
```

Recovery copies with native `ditto`, uses standard ad-hoc signing with
`--signature-size 8`, and requires **151/151 exact entries, all 16 Mach-O
signatures, nine complete code objects, the original HAO row and both original
manifest byte hashes** before publishing the new local output directory.
It regenerates derived metadata from the checked files; it never replaces
the public references with the tester's hashes. An unexpected input or final
mismatch stops the operation. The original candidate and installed system
remain unchanged.

**Signing-tool selection and a failed recovery:** `--inputs` selects
`DEVELOPER_DIR`, `SDKROOT` and the selected Xcode's `codesign_allocate` only
inside the recovery process. The global Xcode selection remains unchanged.
`/usr/bin/codesign` is supplied by the running OS; its hash, the selected
allocator's path/hash and the effective SDK are recorded. The recovery
does not assume that a matching Xcode version makes two OS signers identical.

If the exact known input is accepted but signing or a subsequent reference
check fails, the tool now writes `signature-recovery.json` **before removing
the temporary copy**. It records the failed stage, resulting inventory,
every differing path/field, file sizes and standard `codesign --display`
details for differing Mach-O files. No rejected candidate is promoted to the
output path. Send this JSON and the console log; use a new `REVIEW` directory
for a retry. The original candidate, stock role, EFI and all reference hashes
stay unchanged. The earlier one-line STOP log alone cannot identify which
post-sign files differ. The later `7851ead` report did identify them: signing
left the exact original 18-path variant unchanged, despite matching compiler,
SDK and allocator hashes. That rules out a different Xcode selection in that
attempt. The 8-byte fix addresses allocation in recovery, fresh builds, the
Intel role merge, the intermediate RenderBox carrier and final Full-Sync.

To finish the offline role/full-sync stages with your existing input JSON:

```sh
"$PY" -I -B tools/build_kaby_full_sync.py \
  --inputs "$INPUTS" --candidate "$REVIEW/signature-corrected/kaby" \
  --out "$REVIEW/signature-resumed-build"
```

This route does not re-extract the donor. Keep the previously verified stock
role, original `26B131` resources/cache, `25G342` donor/KDK and Xcode inputs.
All six reference hashes in the table below remain unchanged. The
[signing follow-up evidence](../evidence/intel-signing-reservation-26b131.json)
retains the earlier local reproduction/recovery. The
[later tester completion](../evidence/zbook-tahoe-host-completion-20261227.json)
confirms the Tahoe-host recovery/role/full-sync build; physical ZBook testing
remains open.

## Build or resume the Kaby role and final full-sync

Use the following JSON for the focused builder. All inputs are local and
remain pinned to Golden Gate `26B131`, Tahoe `25G342` and HAO Patcher
`b3367205d7244fb4289a186cb487fea3f3a40235`.

```json
{
  "hao": "/path/to/hao-patcher-at-b3367205",
  "x299": "/path/to/HAO-X299",
  "clang": "/Applications/Xcode.app/Contents/Developer/Toolchains/XcodeDefault.xctoolchain/usr/bin/clang",
  "sdk": "/Applications/Xcode.app/Contents/Developer/Platforms/MacOSX.platform/Developer/SDKs/MacOSX26.5.sdk",
  "system": "/path/to/original-26B131-System-root",
  "native_cache": "/path/to/26B131-native-cache-directory",
  "stock_role": "/path/to/verified-25G342-stock-extensions-role",
  "kdk": "/path/to/KDK_26.7.3_25G342.kdk",
  "donor_cache": "/path/to/25G342-os-cache/dyld_shared_cache_x86_64h",
  "libraries": "/path/to/verified-26B131-metal-fixes-metallibs",
  "base_kit": "/path/to/Golden-Gate-27.3-Community-Kit-26C62",
  "kit": "/path/to/Golden-Gate-RX6000-Graphics-Installer"
}
```

`system` supplies the original, build-matched RenderBox resources, not a
framework previously overwritten by another overlay. On a Tahoe build host,
`native_cache` must explicitly identify the Golden Gate cache. The
[upstream kit/source pins](CHRISTMAS-METAL-SYNC.md) are verified by the
existing builders. The two kit directories serve different offline stages.
The earlier ring-only result is built internally and **never installed**.

For a complete new offline build, without re-extracting the installer:

```sh
INPUTS=/path/to/kaby-inputs.json
"$PY" -I -B tools/build_kaby_full_sync.py \
  --inputs "$INPUTS" --out "$REVIEW/new-kaby-build"
```

To continue from the exact candidate produced above instead:

```sh
"$PY" -I -B tools/build_kaby_full_sync.py \
  --inputs "$INPUTS" --candidate "$REVIEW/corrected/kaby" \
  --out "$REVIEW/resumed-kaby-build"
```

The candidate directory must be named `kaby`. The resume route repeats GPU
verification, enforces the published reference locks, then builds/checks the
HAO role and final full-sync output. It does not repeat cache extraction or
replace the original candidate. Both routes require a new output directory.

| Output | Unchanged expected hash |
| --- | --- |
| GPU payload inventory | `4aa518a3f626cd2dedbf85a25b319cd5ed8fcf11bcda4443f51639fa10d44b06` |
| GPU HAO payload row | `a1ca7eacc3b2fbc5e0ea29478d374c28b7980bf7b45fe5ba4e297c609e3a2cf4` |
| Base four-file scoped RenderBox manifest | `9d550ab09ef5ca8c5435dd0a8a7b7331a90277f521d87b664e1621e31aa489da` |
| `roles/kaby`, HAO hash excluding `build.json` | `0f41bd68ebbf32ac89a40d60f7a4bfc5df7f23141d2ef5c1c3a7a35922251653` |
| `full-sync/first-install-overlay/manifest.json`, five paths | `1349957ed1164d747e28392571a87eb0ab419d40b2f9c5217305d201e3aebca9` |
| `full-sync/post-install-overlay/manifest.json`, four paths | `b8c8e0f44f0f57eae50dab2088c03ee27b851a39ec965e77f8ffe7a2b4245eb6` |

Keep `result.json`, `toolchain.json`, the stage logs and comparison reports.
The [verification record](../evidence/intel-build-reproducibility-26b131.json)
separates the real offline builds, controlled permission/content tests and
the still-missing target hardware result.

## Installation remains a separate step

A role is not a BootKC or a bootable image. Follow the [fresh-build route](FRESH-BUILD-AND-SNAPSHOT-ROUTES.md)
with the target board's already validated EFI and HAO recipe. Existing
accelerated systems use the [full-sync native snapshot procedure](CHRISTMAS-METAL-SYNC.md)
only after exact GPU/scoped RenderBox input checks, with `--check`,
`--deploy`, `--verify` and `--rollback`. None of the recovery commands above
deploys an overlay. Offline Kaby reproduction does not establish a physical
UHD 630 boot or display/Metal result. The tester-host rerun is now confirmed;
hardware verification remains a separate, still-open step.
