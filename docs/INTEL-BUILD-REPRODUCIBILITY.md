# Intel build reproducibility and recovery

This procedure prepares **offline files only** on an Intel host. It does not
change the running System, EFI, BootKC, security settings or snapshot selection.
The existing GPU, role and RenderBox reference hashes remain unchanged.
The reported ZBook/UHD 630 RenderBox mismatch is **still open** pending the
tester's original manifests; these local build checks are not a ZBook boot result.

## Explicit Xcode, SDK and staging modes

Both the six-family [controller](../tools/rebuild_intel_families.py) and the
focused [Kaby/Coffee/Comet builder](../tools/build_kaby_full_sync.py) require
an explicit `clang` path in their input JSON. They check Apple clang
`21.0.0 (clang-2100.1.1.101)` and SDK `26.5`, select its Xcode through a
child-process `DEVELOPER_DIR`, and write `toolchain.json` with the actual
compiler/SDK paths, hashes and host build. They do **not** run
`xcode-select --switch`. Both scoped RenderBox stages and the final full-sync
stage use this selected Xcode. Build subprocesses use umask `0022`.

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

If any RenderBox or other content differs, **stop this stage**. Keep the
original manifests and send the report, `candidates/kaby/manifest.json`,
`candidates/kaby/renderbox-overlay/manifest.json` and
`components/kaby-renderbox-helper/manifest.json`. Include `sw_vers`,
`xcode-select -p`, `xcrun --find clang`, `xcrun clang --version`, and the
configured clang/SDK paths. No Apple binary or private EFI is needed.
Do not overwrite your generated manifests or accept new reference hashes.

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
UHD 630 boot, display/Metal result or a solution to the reported ZBook mismatch.
