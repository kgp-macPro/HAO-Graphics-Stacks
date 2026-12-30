# Offline HAO extensions roles for eight GPU targets

**Already running HAO with an Intel GPU?** Use the
[existing-installation entry](INTEL-EXISTING-HAO.md) before treating a new
role as an installation step. Reuse a matching accelerated base. If kernel
members need replacement, the actual assembly/KDK/collection path must be
reviewed; the RenderBox/Full-Sync snapshot helper cannot install a kext.

**Navi 10 `1002:731f`:** use the separate [complete RX 5700/5700 XT build](NAVI10-731F-BUILD.md)
for the two-run role, scoped RenderBox and final Full-Sync package. It adds
its own references; the eight historical roles below retain their identities.

For the separate **Tiger Lake Iris Xe 8086:9a49** kernel/GPU test candidate,
use the [dedicated source/role/assembly guide](IRIS-XE-9A49-BUILD.md).
Its TGL kernel role and Data GPUBundles have an offline link proof; they do
not use the six-family donor-copy builder or establish a physical Xe result.


**Scope:** these are local, Apple-derived `extensions` roles for HAO Golden Gate
`26B131`, built on the Intel X299 from the pinned Tahoe `25G342` donor. They
are neither bootable images nor GPU test results. No Apple program or generated
Apple binary is committed to this repository. The
[hash-only comparison](../evidence/offline-extensions-roles-26b131.json) covers
every file, directory mode and symlink in the HAO hash scope. It publishes the
changed-entry delta with hashes and modes, component IDs and dependencies,
and the stock-role hash needed to reconstruct the complete local manifest.

## Pinned inputs and output format

- HAO source commit `b3367205d7244fb4289a186cb487fea3f3a40235`, including
  `pipeline/lock.py` and the cache extractor/checker.
- Original `25G342` HAO `extensions` role, whose HAO SHA-256 without
  `build.json` is
  `7fa5a0773fc460dafa50a4720cd2670c19a9691e883b3d84427f186db99df786`.
  Its `manifest.json` identifies the `25G342` installer source.
- Six complete Intel source candidates built by
  [`rebuild_intel_families.py`](../tools/rebuild_intel_families.py) and locked by
  [`intel_build_reference.json`](../tools/intel_build_reference.json). Each
  candidate has its own `manifest.json`, GPU payload and **separate**
  `renderbox-overlay`.
- AMD inputs: the owner's matching `25G342` extensions donor, x86_64h dyld
  cache and `SystemVersion.plist`, plus
  `KDK_26.7.3_25G342.kdk`. The
  [X6000 overlay source](../tools/navi21_overlay.py) pins the HAO extractor
  and checker hashes. The local checker wrapper changes only subprocess
  decoding to preserve non-UTF-8 `dyld_info` output on this X299; it keeps
  the pinned structural checks and records its own hash in the input manifest.

The role builder copies the original HAO role, merges the selected Intel GPU
extensions or five X6000 userspace bundles, and records the exact component
Bundle IDs, kext dependencies, payload entries, SHA-256, modes and symlinks in
`manifest.json`. The four Intel source families that merge a partial
`AppleIntelGraphicsShared.bundle` re-sign and verify the completed local
bundle; the Kaby and Ice Lake source shells have no bundle `Info.plist` and
record a null Bundle ID for that merge root. Ice Lake has its own ICL userspace and
accelerator/framebuffer pair. For the X6000 roles it also adds the three kernel programs
from the pinned KDK, records their hashes, checks the selected PCI
personalities and signs and verifies the assembled local kexts. `build.json`
contains the final HAO role hash and is excluded from that hash, matching the
pinned HAO procedure. The pinned stock role stores all **3,699 regular payload files** as mode `600`
although its manifest declares their eventual modes as `644` or `755`; the
builder preserves the stock staging bytes/modes and the manifest's installation
metadata. Changed files carry their actual source modes. The verifier checks
the staged modes and declared modes separately.

If the stock hash differs after a fresh extraction, use the
[read-only comparison and guarded correction into a new copy](INTEL-BUILD-REPRODUCIBILITY.md#check-or-correct-a-stock-role).
It requires the pinned manifest and exact contents before changing only
payload staging modes. Never blanket-chmod a final GPU candidate. For a
Kaby candidate-reference failure, the [per-file GPU/RenderBox comparison and
resume route](INTEL-BUILD-REPRODUCIBILITY.md#diagnose-the-kaby-gpu-and-scoped-renderbox-candidate)
retains the existing locks and stops on content differences.

## Rebuild and compare

Set these paths to the owner's **local** inputs; choose new local output
directories outside the Git checkout. `INTEL_A` and `INTEL_B` must be
independent Intel source builds, each with a `candidates/` directory.

```sh
PY=/usr/local/lib/hao/python/bin/python3.12
HAO_SOURCE=/path/to/hao-patcher-at-b3367205
STOCK_ROLE=/path/to/25G342-assembly-inputs/extensions
DONOR_EXT="$STOCK_ROLE/payload/extensions/System/Library/Extensions"
CACHE=/path/to/25G342/os-cache
KDK=/path/to/KDK_26.7.3_25G342.kdk
INTEL_A=/path/to/first-intel-source-build
INTEL_B=/path/to/second-intel-source-build
ROLE_ROOT=/path/to/new-local-roles

for family in ivybridge haswell broadwell skylake kaby ice; do
  "$PY" tools/build_offline_extensions_role.py --family "$family" \
    --stock-role "$STOCK_ROLE" --hao "$HAO_SOURCE" \
    --input "$INTEL_A/candidates/$family" --out "$ROLE_ROOT/run-a/$family"
  "$PY" tools/build_offline_extensions_role.py --family "$family" \
    --stock-role "$STOCK_ROLE" --hao "$HAO_SOURCE" \
    --input "$INTEL_B/candidates/$family" --out "$ROLE_ROOT/run-b/$family"
done

for run in a b; do
  for family in navi21-shared navi23-73ff; do
    if [ "$family" = navi21-shared ]; then gpu=navi21-73bf; else gpu=navi23-73ff; fi
    "$PY" tools/navi21_overlay.py --gpu "$gpu" \
      --donor-extensions "$DONOR_EXT" --cache "$CACHE" \
      --extractor "$HAO_SOURCE/tools/cache-dylib/cache_dylib.py" \
      --python "$PY" --out "$ROLE_ROOT/inputs-$run/$family"
    "$PY" tools/build_offline_extensions_role.py --family "$family" \
      --stock-role "$STOCK_ROLE" --hao "$HAO_SOURCE" --kdk "$KDK" \
      --input "$ROLE_ROOT/inputs-$run/$family" --out "$ROLE_ROOT/run-$run/$family"
  done
done

"$PY" tools/verify_offline_extensions_roles.py --hao "$HAO_SOURCE" \
  --run-a "$ROLE_ROOT/run-a" --run-b "$ROLE_ROOT/run-b"
```

The two role directories are independent, and the verifier reports a per-path difference
if either HAO-scope entry differs. It also recomputes each manifest hash,
payload file hash and role hash. Inspect one role directly with:

```sh
cat "$ROLE_ROOT/run-a/ivybridge/build.json"
cat "$ROLE_ROOT/run-a/ivybridge/manifest.json"
```

| Target role (`$ROLE_ROOT/run-a/…`) | Expected HAO SHA-256, excluding `build.json` | Separate source candidate |
| --- | --- | --- |
| `ivybridge` | `bbf06ed98a0aaefb6d997a192681e6176108cb6f2aca47110d3f7abbc59ecdfd` | [Ivy](intel/IVY-BRIDGE.md) |
| `haswell` | `e187bcaf7b769b7c0aacb50131648928415b631497c25bc6b9305a763c1f9591` | [Haswell](intel/HASWELL.md) |
| `broadwell` | `d3dd4e9945cba88c18207e65b6c602a82ee7f5bf53df56b77e050afd34a43607` | [Broadwell](intel/BROADWELL.md) |
| `skylake` | `68a36fa8dcc6e3f6165f292c07e7c9efb658598a8f9ef2dc584b43db094d8069` | [Skylake](intel/SKYLAKE.md) |
| `kaby` | `0f41bd68ebbf32ac89a40d60f7a4bfc5df7f23141d2ef5c1c3a7a35922251653` | [Kaby/Coffee/Comet](intel/KABY-COFFEE-COMET.md) |
| `ice` | `f1cf443bb09f2ce53bce6a3f9b4cc7d439635625eeed739b3c769b401c71fb43` | [Ice Lake](intel/ICE-LAKE.md) |
| `navi21-shared` | `737bc512d10a10256d1135059b52434d33ec224566cfc61dbe4d1a07174c94ad` | [Navi 21](../stacks/NAVI21.md) |
| `navi23-73ff` | `a817e859bf3c543848adc1e581e3be2a26bcbedfc4c25f0da3ffc9f26327aeea` | [Navi 23](../stacks/NAVI23.md) |

The roles contain GPU extensions only. Intel and AMD RenderBox candidates
remain separate overlays. The shared Navi 21 OpenCL/MPSGraph compute outputs
are also [separate](NAVI21-COMPUTE-TRIAL.md). No role here establishes a
BootKC link, board EFI, image assembly, GPU attach or physical boot.

## PCI and physical evidence boundary

For Navi 21, the pinned `73bf` KDK personalities already match; the shared
role adds the missing `73af` and `73a5` matches to the selected X6000
accelerator, framebuffer and hardware-service personalities. This is an
**offline binding candidate**. HAO's later KDK merge can replace extension
role kexts, so the final BootKC would still need a separate check that these
exact bindings survive the merge. The same driver program may reject an ASIC
even when a personality matches. Dogansan's physical Z790 RX 6800 XT evidence
belongs only to his effective `1002:73bf` configuration; there is no physical
result here for `73af` or `73a5`; he has **not** boot-tested this exact new
offline role. The Navi 23 role uses only the stock `1002:73ff` matches.
[bliss95 now reports an accelerated RX 6600 XT desktop on B360](DECEMBER-27-NAVI23-B360-USER-REPORT.md)
using the `navi23-73ff` role, scoped RenderBox and synchronization/MPSGraph
helpers. Complete installed hashes and exact role/overlay correspondence
have not been established. No other Navi 23 ID is covered.
